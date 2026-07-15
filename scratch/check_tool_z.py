import mujoco
m = mujoco.MjModel.from_xml_path("src/one_hand_interface/config/kitchen_scene.xml")
d = mujoco.MjData(m)
for _ in range(500):
    mujoco.mj_step(m, d)
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "tool_physical_franka_hand")
print("Tool Z position:", d.xpos[body_id][2])
