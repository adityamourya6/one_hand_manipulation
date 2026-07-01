import mujoco
m = mujoco.MjModel.from_xml_path("src/one_hand_interface/config/kitchen_scene.xml")
d = mujoco.MjData(m)
eq_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_EQUALITY, "robot_to_tool_franka_hand")
print(f"Eq relpose: {m.eq_data[eq_id]}")
