import mujoco
import numpy as np
from scipy.spatial.transform import Rotation as R

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
data = mujoco.MjData(model)

# Set joints for franka_dock
joint_names = [f'fer_joint{i}' for i in range(1, 8)]
target_joints = [2.310, 1.688, -0.013, -1.100, 0.037, 2.788, 1.491]

for name, val in zip(joint_names, target_joints):
    data.joint(name).qpos[0] = val
    
mujoco.mj_kinematics(model, data)

# Get link7 orientation
link7_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, 'link7')
quat = data.xquat[link7_id] # mujoco uses w x y z

print(f"franka_dock link7 quat (wxyz): {quat}")

# Same for drill_dock
target_joints_drill = [0.642, -1.584, 2.803, -1.679, 1.905, 2.782, 1.077]
for name, val in zip(joint_names, target_joints_drill):
    data.joint(name).qpos[0] = val
    
mujoco.mj_kinematics(model, data)
quat_drill = data.xquat[link7_id]
print(f"drill_dock link7 quat (wxyz): {quat_drill}")

# Also print the Z vector
r_franka = R.from_quat([quat[1], quat[2], quat[3], quat[0]])
print(f"franka_dock link7 Z axis: {r_franka.apply([0, 0, 1])}")

r_drill = R.from_quat([quat_drill[1], quat_drill[2], quat_drill[3], quat_drill[0]])
print(f"drill_dock link7 Z axis: {r_drill.apply([0, 0, 1])}")
