import mujoco
import numpy as np

model_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml"
m = mujoco.MjModel.from_xml_path(model_path)
d = mujoco.MjData(m)

body_name = "link8"
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, body_name)
link7_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")

joint_names = [f"fer_joint{i}" for i in range(1, 8)]
qpos_indices = [m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, j)] for j in joint_names]

franka_dock = [2.310, 1.688, -0.013, -1.100, 0.037, 2.788, 1.491]
d.qpos[qpos_indices] = franka_dock
mujoco.mj_kinematics(m, d)

print(f"link8 pos: {d.xpos[body_id]}")
print(f"link7 pos: {d.xpos[link7_id]}")

tool_body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "tool_physical_franka_hand")
print(f"franka hand tool pos: {d.xpos[tool_body_id]}")
