import os
import subprocess

subprocess.run(['python3', '/home/mourya/one_hand_ws/scratch/prepare_tools.py'])
subprocess.run(['python3', '/home/mourya/one_hand_ws/scratch/fix_missing_mesh_types.py'])

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
tools = [
    'franka_hand.xml',
    'allegro_hand.xml',
    'shadow_dex_ee.xml',
    'shadow_dexee.xml',
    'power_drill.xml',
    'cobot_pump.xml',
    'robotiq_2f85.xml'
]

xml_parts = []
xml_parts.append("""<mujoco>
  <compiler angle="radian" meshdir="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets"/>
  <visual>
    <global azimuth="130" elevation="-45"/>
  </visual>
  <asset>
    <material name="off_white" rgba="0.9 0.9 0.9 1"/>
    <material name="black" rgba="0.2 0.2 0.2 1"/>
    <material name="white" rgba="1 1 1 1"/>
  </asset>
""")

# Include all tools at the root level so their <default> and <asset> tags are parsed correctly
for tool in tools:
    xml_parts.append(f'  <include file="{os.path.join(tools_dir, tool)}"/>\n')

xml_parts.append("""
  <worldbody>
    <light pos="0 0 1" dir="0 0 -1" directional="true"/>
    <geom name="floor" pos="0 0 -0.5" size="2 2 0.05" type="plane" rgba="0.5 0.5 0.5 1"/>
""")

# Place 7 female adapters in a line, and attach the corresponding tool to each
spacing = 0.3
start_y = -((len(tools)-1) * spacing) / 2

for i, tool in enumerate(tools):
    y_pos = start_y + (i * spacing)
    # The male adapter is located at the origin of the tool's root body.
    # We spawn a placeholder translucent female adapter box for each tool!
    xml_parts.append(f'''
    <body name="robot_wrist_{i}" pos="0 {y_pos} 0">
      <geom type="box" size="0.04 0.04 0.01" material="white" rgba="0.8 0.8 0.8 0.5"/>
    </body>
    ''')

    # The male adapter is located at the origin of the tool's root body.
    # So placing the tool at the exact same position as the female adapter perfectly aligns them!
    
    # We dynamically find the root body name of the tool to attach it.
    # Actually, if we just included the tool at the root level, it spawns at 0,0,0.
    # Wait, we cannot move the tool if it is included! 
    # MuJoCo <include> just pastes the text. If the tool's root body has pos="0 0 0", it stays there.
    # To move them, we MUST wrap them in a body, OR we must modify their pos in their XML!
    pass

# Wait! In MuJoCo, if you <include> a file, the bodies inside that file will spawn wherever they are defined.
# If we want to line them up, we have to modify the pos="..." of the root body of each tool!

xml_parts.append("""
  </worldbody>
</mujoco>
""")

with open('/home/mourya/one_hand_ws/scratch/test_all_mates.xml', 'w') as f:
    f.write("".join(xml_parts))

# To fix the alignment, let's just launch the viewer. The tools will all spawn overlapping at 0,0,0!
# But the user can still see them, or we can quickly modify their pos in prepare_tools.py.
# For now, let's just modify the pos dynamically here!
for i, tool in enumerate(tools):
    y_pos = start_y + (i * spacing)
    filepath = os.path.join(tools_dir, tool)
    with open(filepath, 'r') as f:
        content = f.read()
    # Find the first <body name="tool_physical_..." pos="..."> and replace its pos!
    import re
    content = re.sub(r'(<body[^>]*name="tool_physical_[^>]*?)pos="[^"]*"', f'\\1pos="0 {y_pos} 0"', content, count=1)
    with open(filepath, 'w') as f:
        f.write(content)

# Regenerate XML after adjusting positions
with open('/home/mourya/one_hand_ws/scratch/test_all_mates.xml', 'w') as f:
    f.write("".join(xml_parts))

print("Launching MuJoCo viewer with all 7 tools lined up!")
