import os
import xml.etree.ElementTree as ET

input_dir = 'src/one_hand_interface/config/tools/active_tools'
output_dir = 'src/one_hand_interface/config/tools/active_tools'

attr_to_prefix = ['name', 'joint', 'body1', 'body2', 'tendon', 'actuator', 'objname']

for filename in os.listdir(input_dir):
    if not filename.endswith('.xml'): continue
    tree = ET.parse(os.path.join(input_dir, filename))
    root = tree.getroot()
    
    for elem in root.iter():
        for attr in attr_to_prefix:
            if attr in elem.attrib:
                val = elem.attrib[attr]
                if val and not val.startswith('active_'):
                    elem.attrib[attr] = f"active_{val}"
                    
    for body in root.iter('body'):
        if body.attrib.get('name', '').startswith('active_tool_physical_'):
            body.attrib['pos'] = '0 0 -5.0'
            body.attrib['quat'] = '1 0 0 0'
            break
            
    tree.write(os.path.join(output_dir, filename))
