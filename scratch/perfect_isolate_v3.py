import os, re
import xml.etree.ElementTree as ET

input_dir = 'src/one_hand_interface/config/tools/clean_tools'
output_dir = 'src/one_hand_interface/config/tools/active_tools'

attr_to_prefix = ['name', 'joint', 'body1', 'body2', 'tendon', 'actuator', 'objname', 'class', 'childclass']
# Removed 'material' and 'mesh' from being prefixed in attributes that USE them

for filename in os.listdir(input_dir):
    if not filename.endswith('.xml'): continue
    if filename == 'adapter_assets.xml':
        continue # We skip entirely
        
    prefix = f"act_{filename.split('.')[0]}_"
    
    tree = ET.parse(os.path.join(input_dir, filename))
    root = tree.getroot()
    
    # 1. Strip all <asset> tags completely
    for asset in root.findall('asset'):
        root.remove(asset)
        
    # 2. Prefix attributes
    for elem in root.iter():
        for attr in attr_to_prefix:
            if attr in elem.attrib:
                val = elem.attrib[attr]
                if val:
                    elem.attrib[attr] = f"{prefix}{val}"
                    
    # 3. Hide root body
    for body in root.iter('body'):
        name = body.attrib.get('name', '')
        if 'tool_physical_' in name:
            body.attrib['pos'] = '0 0 -5.0'
            body.attrib['quat'] = '1 0 0 0'
            break
            
    out_path = os.path.join(output_dir, filename)
    tree.write(out_path)
    
    with open(out_path, 'r') as f:
        content = f.read()
    content = re.sub(r'<include file="adapter_assets\.xml"\s*/>', '', content)
    with open(out_path, 'w') as f:
        f.write(content)

