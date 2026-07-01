import mujoco
model = mujoco.MjModel.from_xml_path('src/one_hand_interface/config/tools/shadow_dex_ee.xml')
data = mujoco.MjData(model)
mujoco.mj_kinematics(model, data)
for name in ['shadow_dex_ee_adapter_top', 'adapter_male_base', 'shadow_dex_ee_tool_connector', 'rh_forearm']:
    id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, name)
    print(f"{name}:")
    print(f"  Pos: {data.xpos[id]}")
    print(f"  Mat Z: {data.xmat[id*9 + 2]}, {data.xmat[id*9 + 5]}, {data.xmat[id*9 + 8]}")
