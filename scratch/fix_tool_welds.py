import xml.etree.ElementTree as ET
import os

# 1. Update kitchen_scene.xml welds
scene_file = 'src/one_hand_interface/config/kitchen_scene.xml'
tree = ET.parse(scene_file)
root = tree.getroot()

correct_relpose = "0 0 0.107 0.9238795 0 0 -0.3826834"

for eq in root.iter('equality'):
    for weld in eq.iter('weld'):
        name = weld.get('name', '')
        if name.startswith('robot_to_tool'):
            print(f"Updating weld: {name}")
            weld.set('relpose', correct_relpose)

tree.write(scene_file)
print(f"Updated {scene_file}")

# 2. Fix franka_hand.xml and shadow_dex_ee.xml
tools_to_fix = [
    'src/one_hand_interface/config/tools/active_tools/franka_hand.xml',
    'src/one_hand_interface/config/tools/active_tools/shadow_dex_ee.xml'
]

for tool_file in tools_to_fix:
    if os.path.exists(tool_file):
        tree = ET.parse(tool_file)
        root = tree.getroot()
        for body in root.iter('body'):
            name = body.get('name', '')
            if 'adapter_top' in name:
                print(f"Fixing adapter_top in {tool_file}")
                # Remove the pos and quat to make it 0,0,0
                if 'pos' in body.attrib:
                    del body.attrib['pos']
                if 'quat' in body.attrib:
                    del body.attrib['quat']
        tree.write(tool_file)
        print(f"Updated {tool_file}")

print("Done.")
