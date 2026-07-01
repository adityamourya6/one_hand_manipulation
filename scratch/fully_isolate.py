import os
import xml.etree.ElementTree as ET

input_dir = 'src/one_hand_interface/config/tools/clean_tools'
output_dir = 'src/one_hand_interface/config/tools/active_tools'

for filename in os.listdir(input_dir):
    if not filename.endswith('.xml'): continue
    
    with open(os.path.join(input_dir, filename), 'r') as f:
        content = f.read()
        
    # We will just prefix everything that looks like an identifier.
    # But doing raw replace is dangerous.
    tree = ET.parse(os.path.join(input_dir, filename))
    root = tree.getroot()
    
    # Collect all classes, materials, meshes defined in this file
    classes = set()
    materials = set()
    
    for d in root.iter('default'):
        if 'class' in d.attrib: classes.add(d.attrib['class'])
        
    for m in root.iter('material'):
        if 'name' in m.attrib: materials.add(m.attrib['name'])
        
    # Also we already prefixed names via element tree in the previous script?
    # No, let's just do it cleanly via regex on raw content.
    
    for c in classes:
        content = content.replace(f'class="{c}"', f'class="active_{c}"')
        content = content.replace(f'childclass="{c}"', f'childclass="active_{c}"')
        
    for m in materials:
        content = content.replace(f'material="{m}"', f'material="active_{m}"')
        content = content.replace(f'name="{m}"', f'name="active_{m}"')
        
    with open(os.path.join(output_dir, filename), 'w') as f:
        f.write(content)
        
    print(f"Isolated {filename}")
