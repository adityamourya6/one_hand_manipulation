import mujoco, numpy as np
m = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
d = mujoco.MjData(m)
bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "link7")
def print_pos(q):
    d.qpos[0:7] = q
    mujoco.mj_kinematics(m, d)
    print(f"q={q} Pos:", d.xpos[bid])
print_pos([0.0, 0.5, 0.0, -2.0, 0.0, 1.57, -0.785])
print_pos([0.0, 1.0, 0.0, -2.0, 0.0, 1.57, -0.785])
print_pos([0.2, 0.5, 0.0, -2.0, 0.0, 1.57, -0.785])
