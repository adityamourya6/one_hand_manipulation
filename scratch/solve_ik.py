import mujoco
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

# Find the end effector site/body
body_name = "link7"
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, body_name)
joint_names = [f"fer_joint{i}" for i in range(1, 8)]
joint_ids = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, name) for name in joint_names]
qpos_indices = [m.jnt_qposadr[jid] for jid in joint_ids]

def get_pose(q):
    d.qpos[qpos_indices] = q
    mujoco.mj_kinematics(m, d)
    pos = d.xpos[body_id]
    mat = d.xmat[body_id].reshape(3, 3)
    quat = Rotation.from_matrix(mat).as_quat() # x, y, z, w
    return pos, quat

def ik_cost(q, target_pos, target_quat_xyzw):
    pos, quat = get_pose(q)
    pos_err = np.linalg.norm(pos - target_pos)
    
    # Quaternion error
    # Dot product of quaternions
    dot = np.abs(np.sum(quat * target_quat_xyzw))
    if dot > 1.0: dot = 1.0
    rot_err = 2 * np.arccos(dot)
    
    return pos_err * 10.0 + rot_err

# Target
tool_pos = np.array([0.0, 0.4, 0.15])
tool_quat = Rotation.from_quat([0, 0.707107, 0.707107, 0]) # xyzw
rel_pos = np.array([0, 0, 0.107])
rel_quat = Rotation.from_quat([0.707107, -0.707107, 0, 0]) # xyzw
wrist_quat = tool_quat * rel_quat.inv()
wrist_pos = tool_pos - wrist_quat.apply(rel_pos)

print(f"Target Wrist Pos: {wrist_pos}")
print(f"Target Wrist Quat (xyzw): {wrist_quat.as_quat()}")

best_res = None
best_cost = 1e9

# Base guess from old Dock pose
base_q = np.array([2.434, 1.532, 0.011, -1.573, -0.305, 3.104, 1.954])

bounds = [
    (-2.8973, 2.8973),
    (-1.7628, 1.7628),
    (-2.8973, 2.8973),
    (-3.0718, -0.0698),
    (-2.8973, 2.8973),
    (-0.0175, 3.7525),
    (-2.8973, 2.8973)
]

for dx in np.linspace(-0.5, 0.5, 5):
    for dy in np.linspace(-0.5, 0.5, 5):
        q0 = base_q.copy()
        q0[1] += dx  # shoulder
        q0[3] += dy  # elbow
        
        # clamp to bounds
        for i in range(7):
            q0[i] = max(bounds[i][0], min(bounds[i][1], q0[i]))
        
import time
print("Sampling 10,000 random poses...")
start = time.time()
best_q = None
best_sample_cost = 1e9

for i in range(10000):
    q_rand = np.array([np.random.uniform(b[0], b[1]) for b in bounds])
    cost = ik_cost(q_rand, wrist_pos, wrist_quat.as_quat())
    if cost < best_sample_cost:
        best_sample_cost = cost
        best_q = q_rand

print(f"Best sample cost: {best_sample_cost}")
res = minimize(ik_cost, best_q, args=(wrist_pos, wrist_quat.as_quat()), method='SLSQP', bounds=bounds, options={'disp': False})

if res.fun < 0.05:
    print(f"FOUND! Cost: {res.fun}")
    print(f"Joint Angles: {list(res.x)}")
else:
    print(f"FAILED. Best Cost: {res.fun}")
