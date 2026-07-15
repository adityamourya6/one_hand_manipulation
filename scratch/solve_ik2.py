import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

body_name = "link7"
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, body_name)
joint_names = [f"fer_joint{i}" for i in range(1, 8)]
joint_ids = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, name) for name in joint_names]
qpos_indices = [m.jnt_qposadr[jid] for jid in joint_ids]

# The tool is at pos="0 0.4 0.15" quat="0 0 0.707107 0.707107" (wxyz) -> xyzw = [0, 0.707, 0.707, 0]
# The relpose in the weld is "0 0 0.107 0 0.707107 -0.707107 0" (wxyz) -> xyzw = [0.707, -0.707, 0, 0]
tool_pos = np.array([0.0, 0.4, 0.15])
tool_quat = Rotation.from_quat([0, 0.707107, 0.707107, 0]) # xyzw

rel_pos = np.array([0, 0, 0.107])
rel_quat = Rotation.from_quat([0.707107, -0.707107, 0, 0]) # xyzw

wrist_quat = tool_quat * rel_quat.inv()
wrist_pos = tool_pos - wrist_quat.apply(rel_pos)

target_pos = wrist_pos
target_quat = wrist_quat.as_quat() # xyzw
target_mat = wrist_quat.as_matrix()

print(f"Target Pos: {target_pos}")
print(f"Target Mat:\n{target_mat}")

# Let's try starting from the exact robotiq_dock pose we know worked for X=3, Y=2.5!
q = np.array([2.434, 1.532, 0.011, -1.573, -0.305, 3.104, 1.954])

alpha = 0.1
jacp = np.zeros((3, m.nv))
jacr = np.zeros((3, m.nv))

for step in range(5000):
    d.qpos[qpos_indices] = q
    mujoco.mj_kinematics(m, d)
    mujoco.mj_comPos(m, d)
    
    pos = d.xpos[body_id]
    mat = d.xmat[body_id].reshape(3, 3)
    
    if step == 0:
        print(f"Initial Pos: {pos}")
        print(f"Initial Mat:\n{mat}")
    
    err_pos = target_pos - pos
    
    rel_mat = target_mat @ mat.T
    angle = np.arccos(np.clip((np.trace(rel_mat) - 1) / 2.0, -1, 1))
    if angle < 1e-6:
        err_rot = np.zeros(3)
    else:
        err_rot = (angle / (2 * np.sin(angle))) * np.array([
            rel_mat[2, 1] - rel_mat[1, 2],
            rel_mat[0, 2] - rel_mat[2, 0],
            rel_mat[1, 0] - rel_mat[0, 1]
        ])
    
    err = np.hstack([err_pos, err_rot])
    if np.linalg.norm(err) < 1e-3:
        print(f"Converged at step {step}!")
        break
        
    mujoco.mj_jacBody(m, d, jacp, jacr, body_id)
    J = np.vstack([jacp[:, qpos_indices], jacr[:, qpos_indices]])
    
    lambda_ = 0.01
    J_pinv = J.T @ np.linalg.inv(J @ J.T + lambda_**2 * np.eye(6))
    
    dq = J_pinv @ err
    q += alpha * dq

print(f"Final Error: {np.linalg.norm(err)}")
print(f"Joint Angles: {list(q)}")
