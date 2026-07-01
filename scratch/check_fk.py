import mujoco
import numpy as np

m = mujoco.MjModel.from_xml_path("/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml")
d = mujoco.MjData(m)

q = [2.310, 1.688, -0.013, -1.100, 0.037, 2.788, 1.491]
joint_names = [f"fer_joint{i}" for i in range(1, 8)]
for i, name in enumerate(joint_names):
    idx = m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, name)]
    d.qpos[idx] = q[i]

mujoco.mj_kinematics(m, d)
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")
print("link7 xpos:", d.xpos[body_id])
