import mujoco

m = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)

# Find Franka Hand root
body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "tool_physical_franka_hand")
print("Franka Hand Root Pos:", d.xpos[body_id])

# Find red forks (they are geoms attached to metal_rack_frame)
# Let's find the geoms at Y=0.45
for i in range(m.ngeom):
    name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i)
    # The rack geoms don't have names, but we can check their positions
    pos = d.geom_xpos[i]
    if pos[1] > 0.4 and pos[1] < 0.5 and pos[0] < -0.7:
        print(f"Geom {i} pos: {pos}, size: {m.geom_size[i]}")

