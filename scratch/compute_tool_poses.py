import mujoco
import numpy as np
import os

xml = """
<mujoco>
    <include file="panda.xml"/>
    <include file="tools/adapter_assets.xml"/>
    <include file="tools/active_tools/franka_hand.xml"/>
    <include file="tools/active_tools/robotiq_2f85.xml"/>
    <include file="tools/active_tools/cobot_pump.xml"/>
    <include file="tools/active_tools/power_drill.xml"/>
    <include file="tools/active_tools/shadow_dexee.xml"/>
    <include file="tools/active_tools/allegro_hand.xml"/>
    <include file="tools/active_tools/shadow_dex_ee.xml"/>
</mujoco>
"""

with open('src/one_hand_interface/config/temp_scene.xml', 'w') as f:
    f.write(xml)

m = mujoco.MjModel.from_xml_path('src/one_hand_interface/config/temp_scene.xml')
d = mujoco.MjData(m)

# Apply the rotation to the root bodies
tools = [
    "act_franka_hand_tool_physical_franka_hand",
    "act_robotiq_2f85_tool_physical_robotiq_2f85",
    "act_cobot_pump_tool_physical_cobot_pump",
    "act_power_drill_tool_physical_power_drill",
    "act_shadow_dexee_tool_physical_shadow_dexee",
    "act_allegro_hand_tool_physical_allegro_hand",
    "act_shadow_dex_ee_tool_physical_shadow_dex_ee"
]

for tool in tools:
    body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, tool)
    m.body_quat[body_id] = [0.7071068, 0.7071068, 0, 0]
    m.body_pos[body_id] = [0, 0, 0]

mujoco.mj_forward(m, d)

for tool in tools:
    body_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, tool)
    min_z = float('inf')
    max_z = float('-inf')
    for i in range(m.ngeom):
        if m.geom_bodyid[i] == body_id or m.body_rootid[m.geom_bodyid[i]] == body_id:
            # Get geom position in global frame
            geom_pos = d.geom_xpos[i]
            # Simple approximation using geom's center Z
            if geom_pos[2] < min_z:
                min_z = geom_pos[2]
            if geom_pos[2] > max_z:
                max_z = geom_pos[2]
            
    print(f"Tool: {tool}, Min Z relative to root: {min_z:.4f}, Max Z: {max_z:.4f}")

os.remove('src/one_hand_interface/config/temp_scene.xml')
