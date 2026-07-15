import mujoco, numpy as np
m = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
d = mujoco.MjData(m)
bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "fer_link8")
d.qpos[0] = 0.0
mujoco.mj_kinematics(m, d)
print("pos 0:", d.xpos[bid])
d.qpos[0] = 1.0
mujoco.mj_kinematics(m, d)
print("pos 1:", d.xpos[bid])
