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

# Franka hand is at X=3.0, Y=2.3, Z=0.15
# But the robot can't reach X=3.0!
# WAIT! Where is the robot docking in test_all_mating.py?
# In check_fk.py, the robot docked at X=-0.7, Y=-0.4!
print("The robot cannot reach X=3.0. We will dock at X=-0.7, Y=-0.4.")
