import mujoco
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

body_name = "fer_link8"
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
    dot = np.abs(np.sum(quat * target_quat_xyzw))
    if dot > 1.0: dot = 1.0
    rot_err = 2 * np.arccos(dot)
    return pos_err * 10.0 + rot_err

# The tool is at pos="0 0.4 0.15" quat="0 0 0.707107 0.707107" (wxyz) -> xyzw = [0, 0.707, 0.707, 0]
# The relpose in the weld is "0 0 0.107 0 0.707107 -0.707107 0" (wxyz) -> xyzw = [0.707, -0.707, 0, 0]
# So wrist target pose = Tool_Pose * inverse(Rel_Pose)
tool_pos = np.array([0.0, 0.4, 0.15])
tool_quat = Rotation.from_quat([0, 0.707107, 0.707107, 0]) # xyzw

rel_pos = np.array([0, 0, 0.107])
rel_quat = Rotation.from_quat([0.707107, -0.707107, 0, 0]) # xyzw

# Compute target wrist pose
# Wrist * Rel = Tool => Wrist = Tool * Rel^-1
wrist_quat = tool_quat * rel_quat.inv()
wrist_pos = tool_pos - wrist_quat.apply(rel_pos)

print(f"Target Wrist Pos: {wrist_pos}")
print(f"Target Wrist Quat (xyzw): {wrist_quat.as_quat()}")

found = False
for _ in range(100):
    q0 = np.random.uniform(-3.14, 3.14, 7)
    # Give a bias towards pointing forward (joint 1 ~ 1.57)
    q0[0] = np.random.uniform(0, 3.14) 
    res = minimize(ik_cost, q0, args=(wrist_pos, wrist_quat.as_quat()), method='BFGS', options={'disp': False})
    if res.fun < 0.05:
        print(f"Found Joint Angles: {list(res.x)}")
        found = True
        break

if not found:
    print(f"IK FAILED after 100 restarts.")
