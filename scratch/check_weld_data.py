import mujoco
m = mujoco.MjModel.from_xml_path("/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml")
print("Total number of equality constraints:", m.neq)
print("eq_data total length:", len(m.eq_data))
for i in range(m.neq):
    name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_EQUALITY, i)
    print(f"Eq {i} ({name}):", m.eq_data[i * mujoco.mjNEQDATA : (i + 1) * mujoco.mjNEQDATA])
