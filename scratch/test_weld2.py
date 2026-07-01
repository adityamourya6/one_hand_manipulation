import mujoco
m = mujoco.MjModel.from_xml_path("scratch/temp_scene.xml")
eq_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_EQUALITY, "robot_to_tool_franka_hand")
print(f"Eq relpose for weld: {m.eq_data[eq_id]}")
