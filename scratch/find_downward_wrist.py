import mujoco
import numpy as np

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/panda.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

poses_to_test = [
    # 0: The previous pose (shoulder straight, elbow back, wrist forward-down)
    [0, 0, 0, -1.5708, 0, 1.5708, -0.7853],
    
    # 1: Shoulder forward 45 deg, elbow back 90, wrist forward to compensate
    [0, 0.785398, 0, -1.57079, 0, 2.356194, -0.7853],
    
    # 2: Shoulder backward 45 deg, elbow back 90, wrist forward
    [0, -0.785398, 0, -1.57079, 0, 0.785398, -0.7853],
    
    # 3: Base rotated 180 degrees, original bend
    [3.14159, 0, 0, -1.57079, 0, 1.57079, -0.7853]
]

link7_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")

for i, q in enumerate(poses_to_test):
    d.qpos[:7] = q
    mujoco.mj_kinematics(m, d)
    
    rot_mat = d.xmat[link7_id].reshape(3, 3)
    z_axis_world = rot_mat[:, 2]
    pos = d.xpos[link7_id]
    
    print(f"Pose {i}: {q}")
    print(f"  Link7 Position: {pos}")
    print(f"  Link7 Z-axis direction: {z_axis_world}")
    print("-" * 40)
