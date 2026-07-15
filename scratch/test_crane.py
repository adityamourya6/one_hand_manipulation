import mujoco, numpy as np
m = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
d = mujoco.MjData(m)
bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")
q = [1.57079, 0.0, 0.0, -1.57079, 0.0, 1.57079, -0.7853]
d.qpos[0:7] = q
mujoco.mj_kinematics(m, d)
mujoco.mj_comPos(m, d)
print("Crane Pos:", d.xpos[bid])
print("Crane Mat:\n", d.xmat[bid].reshape(3,3))
