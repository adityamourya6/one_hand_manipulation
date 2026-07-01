import xml.etree.ElementTree as ET
import os

# 1. Revert panda.xml
panda_file = 'src/one_hand_interface/config/panda.xml'
tree = ET.parse(panda_file)
root = tree.getroot()
for body in root.iter('body'):
    if body.get('name') == 'link0':
        if 'quat' in body.attrib:
            del body.attrib['quat']
tree.write(panda_file)
print("Reverted panda.xml")

# 2. Hide clean_tools_table in kitchen_scene.xml
scene_file = 'src/one_hand_interface/config/kitchen_scene.xml'
tree = ET.parse(scene_file)
root = tree.getroot()
for body in root.iter('body'):
    if body.get('name') == 'clean_tools_table':
        body.set('pos', '3.0 3.0 -0.375')
        if 'quat' in body.attrib:
            del body.attrib['quat']
tree.write(scene_file)
print("Hid clean_tools_table")

# 3. Move tools to hidden table
tools_dir = 'src/one_hand_interface/config/tools/active_tools'
y_origs = {
    'franka_hand.xml': 0.6,
    'robotiq_2f85.xml': 0.4,
    'cobot_pump.xml': 0.2,
    'power_drill.xml': 0.0,
    'shadow_dexee.xml': -0.2,
    'allegro_hand.xml': -0.4,
    'shadow_dex_ee.xml': -0.6
}

for file in os.listdir(tools_dir):
    if file in y_origs:
        filepath = os.path.join(tools_dir, file)
        tree = ET.parse(filepath)
        root = tree.getroot()
        for body in root.iter('body'):
            name = body.get('name', '')
            if 'tool_physical' in name:
                y = y_origs[file]
                body.set('pos', f"3.0 {3.0 + y} 0.15")
                body.set('quat', '0.7071068 0.7071068 0 0')
        tree.write(filepath)
        print(f"Hid tool {file}")

# 4. Update choreography script
script_file = 'scratch/run_full_sequence.py'
with open(script_file, 'r') as f:
    lines = f.readlines()

in_poses = False
for i, line in enumerate(lines):
    if 'poses = {' in line:
        in_poses = True
        continue
    if in_poses and '}' in line:
        in_poses = False
        continue
    
    if in_poses and ':' in line:
        # e.g., "safe": [1.224, ...],
        parts = line.split('[')
        head = parts[0]
        array_str = parts[1].split(']')[0]
        tail = parts[1].split(']')[1]
        
        values = [float(v.strip()) for v in array_str.split(',')]
        # Subtract 90 degrees (1.570796 rad) from joint1
        values[0] -= 1.570796
        
        new_array_str = ', '.join([f"{v:.3f}" for v in values])
        lines[i] = f"{head}[{new_array_str}]{tail}"

with open(script_file, 'w') as f:
    f.writelines(lines)
print("Updated run_full_sequence.py")

