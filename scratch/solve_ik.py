import mujoco
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

# Find the end effector site/body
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
    
    # Quaternion error
    # Dot product of quaternions
    dot = np.abs(np.sum(quat * target_quat_xyzw))
    if dot > 1.0: dot = 1.0
    rot_err = 2 * np.arccos(dot)
    
    return pos_err * 10.0 + rot_err

targets = [
    ("safe", [0.0, 0.0, 0.9], [0, 0, 0, 1]), # Note: scipy quat is x,y,z,w. our qx_u is 0,1,0,0
    ("turn", None, None), 
    ("franka_pre", [-0.675, 0.325, 0.65], [0, 0, 0, 1]),
    ("franka_pre_rot", [-0.675, 0.325, 0.65], [-0.92387953, -0.38268343, 0.0, 0.0]),
    ("franka_dock", [-0.675, 0.325, 0.473], [-0.92387953, -0.38268343, 0.0, 0.0]),
    ("franka_ext", [-0.675, 0.325, 0.75], [-0.92387953, -0.38268343, 0.0, 0.0]),
    ("mock", [0.4, 0.1, 0.9], [0, 0, 0, 1]),
    ("robotiq_pre", [-0.675, -0.247, 0.65], [0, 0, 0, 1]),
    ("robotiq_pre_rot", [-0.675, -0.247, 0.65], [-0.92387953, -0.38268343, 0.0, 0.0]),
    ("robotiq_dock", [-0.675, -0.247, 0.473], [-0.92387953, -0.38268343, 0.0, 0.0])
]

# We need to map our qx,qy,qz,qw (which is x,y,z,w) directly.
# Wait, my qw_u is 0.0, qx_u=0, qy=1.0, qz=0. So that is (0, 1, 0, 0) in xyzw.
target_map = {
    "safe": (np.array([0.0, 0.0, 0.9]), np.array([0.0, 1.0, 0.0, 0.0])),
    "mock": (np.array([0.4, 0.1, 0.9]), np.array([0.0, 1.0, 0.0, 0.0])),
    "franka_pre": (np.array([-0.675, 0.325, 0.65]), np.array([0.0, 1.0, 0.0, 0.0])),
    "franka_pre_rot": (np.array([-0.675, 0.325, 0.65]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "franka_dock": (np.array([-0.675, 0.325, 0.473]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "franka_ext": (np.array([-0.675, 0.325, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "robotiq_pre": (np.array([-0.675, -0.247, 0.65]), np.array([0.0, 1.0, 0.0, 0.0])),
    "robotiq_pre_rot": (np.array([-0.675, -0.247, 0.65]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "robotiq_dock": (np.array([-0.675, -0.247, 0.473]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "robotiq_ext": (np.array([-0.675, -0.247, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
}

q0 = np.array([1.447, 0.727, 0.977, -1.907, -0.758, 2.211, 2.798])
results = {}

for name, (tpos, tquat) in target_map.items():
    res = minimize(ik_cost, q0, args=(tpos, tquat), method='BFGS', options={'disp': False})
    if res.fun < 0.1:
        print(f"'{name}': {list(res.x)},")
        q0 = res.x
    else:
        print(f"FAILED {name}: cost {res.fun}")
