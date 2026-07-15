import os
import xml.etree.ElementTree as ET

tools_dir = 'src/one_hand_interface/config/tools/active_tools'
for file in os.listdir(tools_dir):
    if file.endswith('.xml'):
        tree = ET.parse(os.path.join(tools_dir, file))
        root = tree.getroot()
        for body in root.iter('body'):
            name = body.get('name', '')
            if 'adapter' in name or 'top' in name or 'base' in name:
                print(f"{file} -> {name}: pos={body.get('pos')} quat={body.get('quat')}")
