import xml.etree.ElementTree as ET
import os

# 1. Update panda.xml
panda_file = 'src/one_hand_interface/config/panda.xml'
tree = ET.parse(panda_file)
root = tree.getroot()
for body in root.iter('body'):
    if body.get('name') == 'link0':
        body.set('quat', '0.7071068 0 0 -0.7071068')
        print("Updated panda.xml link0")
tree.write(panda_file)

# 2. Update kitchen_scene.xml
scene_file = 'src/one_hand_interface/config/kitchen_scene.xml'
tree = ET.parse(scene_file)
root = tree.getroot()
for body in root.iter('body'):
    if body.get('name') == 'clean_tools_table':
        body.set('pos', '-0.25 0.4 -0.375')
        body.set('quat', '0.7071068 0 0 -0.7071068')
        print("Updated kitchen_scene.xml clean_tools_table")
tree.write(scene_file)

# 3. Update tools
tools_dir = 'src/one_hand_interface/config/tools/active_tools'
for file in os.listdir(tools_dir):
    if file.endswith('.xml'):
        filepath = os.path.join(tools_dir, file)
        tree = ET.parse(filepath)
        root = tree.getroot()
        for body in root.iter('body'):
            name = body.get('name', '')
            if 'tool_physical' in name:
                # Extract Y_orig
                pos_str = body.get('pos')
                parts = pos_str.split()
                y_orig = float(parts[1])
                
                new_x = -0.25 + y_orig
                new_pos = f"{new_x} 0.4 0.15"
                new_quat = "0.5 0.5 -0.5 -0.5"
                
                body.set('pos', new_pos)
                body.set('quat', new_quat)
                print(f"Updated tool {file}: pos={new_pos}, quat={new_quat}")
        tree.write(filepath)

print("All modifications applied.")
