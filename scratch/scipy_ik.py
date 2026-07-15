import mujoco
import numpy as np
from scipy.optimize import minimize
import math

m = mujoco.MjModel.from_xml_path("/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml")
d = mujoco.MjData(m)

body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")
joint_names = [f"fer_joint{i}" for i in range(1, 8)]
qpos_indices = [m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in joint_names]

def objective(q, target_pos, target_quat):
    d.qpos[qpos_indices] = q
    mujoco.mj_kinematics(m, d)
    mujoco.mj_comPos(m, d)
    
    current_pos = d.xpos[body_id]
    current_quat = np.zeros(4)
    mujoco.mju_mat2Quat(current_quat, d.xmat[body_id])
    
    pos_err = np.linalg.norm(current_pos - target_pos)
    
    err_rot = np.zeros(3)
    mujoco.mju_subQuat(err_rot, target_quat, current_quat)
    rot_err = np.linalg.norm(err_rot)
    
    return pos_err * 10.0 + rot_err

# Table is at X = 0.75, Z = -0.375
# Tools are placed with relpose="0 Y 0.55 1 0 0 0"
# World Z of tool root = -0.375 + 0.55 = 0.175
# For franka_hand, adapter is at local Z = 0.107, so World Z = 0.282.
# We will use Z=0.282 for the dock, and Z=0.45 for pre-dock (hovering above).
# The robot must point downwards. We use W=0, X=-0.92, Y=-0.38, Z=0 (XYZW) -> W=0, X=-0.92, Y=-0.38, Z=0 (WXYZ)
downward_quat = np.array([0.0, -0.92387953, -0.38268343, 0.0])

# X coordinate for all tools on the table
TABLE_X = -0.65

target_map = {
    "safe": (np.array([0.0, 0.0, 0.9]), np.array([0.0, 1.0, 0.0, 0.0])),
    
    # Franka Hand (Y = 0.45)
    "franka_pre": (np.array([TABLE_X, 0.45, 0.45]), downward_quat),
    "franka_dock": (np.array([TABLE_X, 0.45, 0.282]), downward_quat),
    
    # Robotiq 2F-85 (Y = 0.3)
    "robotiq_pre": (np.array([TABLE_X, 0.3, 0.45]), downward_quat),
    "robotiq_dock": (np.array([TABLE_X, 0.3, 0.282]), downward_quat),

    # Cobot Pump (Y = 0.15)
    "cobot_pre": (np.array([TABLE_X, 0.15, 0.45]), downward_quat),
    "cobot_dock": (np.array([TABLE_X, 0.15, 0.282]), downward_quat),

    # Power Drill (Y = 0.0)
    "drill_pre": (np.array([TABLE_X, 0.0, 0.45]), downward_quat),
    "drill_dock": (np.array([TABLE_X, 0.0, 0.282]), downward_quat),

    # Shadow Dexee (Y = -0.15)
    "shadow_pre": (np.array([TABLE_X, -0.15, 0.45]), downward_quat),
    "shadow_dock": (np.array([TABLE_X, -0.15, 0.282]), downward_quat),
    
    # Allegro Hand (Y = -0.3)
    "allegro_pre": (np.array([TABLE_X, -0.3, 0.45]), downward_quat),
    "allegro_dock": (np.array([TABLE_X, -0.3, 0.282]), downward_quat),
    
    # Shadow Dex EE (Y = -0.45)
    "shadow2_pre": (np.array([TABLE_X, -0.45, 0.45]), downward_quat),
    "shadow2_dock": (np.array([TABLE_X, -0.45, 0.282]), downward_quat),

    # Mock task position
    "mock": (np.array([0.4, -0.1, 0.6]), downward_quat),
}

bounds = [
    (-2.8973, 2.8973),
    (-1.7628, 1.7628),
    (-2.8973, 2.8973),
    (-3.0718, -0.0698),
    (-2.8973, 2.8973),
    (-0.0175, 3.7525),
    (-2.8973, 2.8973)
]

# We start with a joint state that reaches backwards!
# Joint 1 = pi (turn completely around)
q0 = np.array([3.14, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785])

print("Computing IK solutions using scipy SLSQP...")
results = {}
for name, (tpos, tquat) in target_map.items():
    res = minimize(objective, q0, args=(tpos, tquat), bounds=bounds, method='SLSQP', options={'maxiter': 500})
    if res.fun < 1e-2:
        print(f'"{name}": {res.x.tolist()},')
        q0 = res.x
        results[name] = res.x.tolist()
    else:
        # Retry with random seeds
        success = False
        for i in range(20):
            q_rand = np.random.uniform([b[0] for b in bounds], [b[1] for b in bounds])
            # Bias joint 1 towards 3.14 to look backwards
            q_rand[0] = np.random.normal(3.14, 0.5)
            q_rand = np.clip(q_rand, [b[0] for b in bounds], [b[1] for b in bounds])
            
            res_rand = minimize(objective, q_rand, args=(tpos, tquat), bounds=bounds, method='SLSQP')
            if res_rand.fun < 1e-2:
                print(f'"{name}": {res_rand.x.tolist()},')
                q0 = res_rand.x
                results[name] = res_rand.x.tolist()
                success = True
                break
        if not success:
            print(f"FAILED '{name}', closest err={res_rand.fun}")
