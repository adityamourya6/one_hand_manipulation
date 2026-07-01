import mujoco
import numpy as np
import math

m = mujoco.MjModel.from_xml_path("/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml")
d = mujoco.MjData(m)

body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "hand")
joint_names = [f"fer_joint{i}" for i in range(1, 8)]
qpos_indices = [m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in joint_names]
dof_indices = [m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in joint_names]

def solve_ik(name, target_pos, target_quat_xyzw, q_init):
    # MuJoCo uses wxyz for quaternions
    target_quat = np.array([target_quat_xyzw[3], target_quat_xyzw[0], target_quat_xyzw[1], target_quat_xyzw[2]], dtype=np.float64)
    q = np.array(q_init, dtype=np.float64)
    
    alpha = 0.5
    for step in range(1000):
        d.qpos[qpos_indices] = q
        mujoco.mj_kinematics(m, d)
        mujoco.mj_comPos(m, d)
        
        current_pos = d.xpos[body_id]
        current_quat = np.zeros(4)
        mujoco.mju_mat2Quat(current_quat, d.xmat[body_id])
        
        err = np.zeros(6, dtype=np.float64)
        err[:3] = target_pos - current_pos
        mujoco.mju_subQuat(err[3:], target_quat, current_quat)
        
        if np.linalg.norm(err) < 1e-4:
            print(f"    '{name}': {q.tolist()},")
            return q
            
        jacp = np.zeros((3, m.nv))
        jacr = np.zeros((3, m.nv))
        mujoco.mj_jacBody(m, d, jacp, jacr, body_id)
        
        J = np.vstack([jacp[:, dof_indices], jacr[:, dof_indices]])
        J_pinv = J.T @ np.linalg.inv(J @ J.T + np.eye(6)*1e-3)
        dq = J_pinv @ err
        q += alpha * dq
        qmin = np.array([-2.8973, -1.7628, -2.8973, -3.0718, -2.8973, -0.0175, -2.8973])
        qmax = np.array([ 2.8973,  1.7628,  2.8973, -0.0698,  2.8973,  3.7525,  2.8973])
        q = np.clip(q, qmin, qmax)
        
    print(f"FAILED {name}: err {np.linalg.norm(err)}")
    print(f"  Target Pos: {target_pos}, Current Pos: {current_pos}")
    print(f"  Target Quat: {target_quat}, Current Quat: {current_quat}")
    print(f"  Best Joint state: {q.tolist()},")
    return q

target_map = {
    "safe": (np.array([0.0, 0.0, 0.9]), np.array([0.0, 1.0, 0.0, 0.0])),
    
    # Franka Hand is at slot y=0.325.
    # The Spooled tool base is at Z=0.503. Adapter top is Z=0.107 relative to that, so Z=0.610.
    # Wait, the rack slot is at Z=0.48 (box). The cylinder is at Z=0.5.
    # We want the robot wrist (fer_link8) to go to Z=0.610 to perfectly align with the adapter!
    "franka_pre": (np.array([-0.675, 0.325, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "franka_dock": (np.array([-0.675, 0.325, 0.610]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "franka_ext": (np.array([-0.675, 0.325, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    
    # Mock task position
    "mock": (np.array([-0.4, 0.0, 0.6]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    
    # Robotiq 2F-85 is at slot y=-0.247.
    "robotiq_pre": (np.array([-0.675, -0.247, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "robotiq_dock": (np.array([-0.675, -0.247, 0.610]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
    "robotiq_ext": (np.array([-0.675, -0.247, 0.75]), np.array([-0.92387953, -0.38268343, 0.0, 0.0])),
}

# Good initial guess (from standard upright position)
q0 = np.array([0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785])

print("Computing IK solutions...")
for name, (tpos, tquat) in target_map.items():
    q0 = solve_ik(name, tpos, tquat, q0)
