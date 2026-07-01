import os, re
import xml.etree.ElementTree as ET

input_dir = 'src/one_hand_interface/config/tools/clean_tools'
output_dir = 'src/one_hand_interface/config/tools/active_tools'

attr_to_prefix = ['name', 'joint', 'body1', 'body2', 'tendon', 'actuator', 'objname', 'class', 'childclass', 'material', 'mesh', 'instance', 'site']

for filename in os.listdir(input_dir):
    if not filename.endswith('.xml'): continue
    if filename == 'adapter_assets.xml': continue
        
    prefix = f"act_{filename.split('.')[0]}_"
    tree = ET.parse(os.path.join(input_dir, filename))
    root = tree.getroot()
    
    # 1. Fix meshes with no name ONLY INSIDE <asset>
    for asset in root.findall('asset'):
        # also remove franka_adapter_male definition
        for mesh in list(asset.findall('mesh')):
            if mesh.attrib.get('name') == 'franka_adapter_male':
                asset.remove(mesh)
                continue
                
            if 'name' not in mesh.attrib:
                file_attr = mesh.attrib.get('file', 'unknown')
                base_name = os.path.splitext(os.path.basename(file_attr))[0]
                mesh.attrib['name'] = base_name
            
    # 2. Prefix everything
    for elem in root.iter():
        for attr in attr_to_prefix:
            if attr in elem.attrib:
                val = elem.attrib[attr]
                if val == 'franka_adapter_male': continue
                if val:
                    elem.attrib[attr] = f"{prefix}{val}"
                    
    # --- STRIP PLUGINS FOR SHADOW HANDS ---
    if 'shadow' in filename.lower():
        # Remove extension
        for ext in root.findall('.//extension'):
            root.remove(ext)
        # Remove plugins
        for plugin in root.findall('.//plugin'):
            parent_map = {c: p for p in root.iter() for c in p}
            if plugin in parent_map:
                parent_map[plugin].remove(plugin)
    # ------------------------------------------------
    
    # --- STRIP ALL ACTUATORS, TENDONS, AND CONTACTS ---
    # Since these tools are spawned dynamically, ros2_control doesn't know about them
    for tag in ['actuator', 'tendon', 'contact', 'light', 'headlight']:
        for elem in root.findall(f".//{tag}"):
            parent_map = {c: p for p in root.iter() for c in p}
            if elem in parent_map:
                parent_map[elem].remove(elem)
                
    # --- FIX WHITE MATERIAL ON SHADOW DEXEE ---
    if 'shadow' in filename.lower():
        for geom in root.findall('.//geom'):
            if geom.attrib.get('material') == f"{prefix}white_aluminium":
                geom.attrib['material'] = f"{prefix}metallic"
            elif geom.attrib.get('material') == "white_aluminium":
                geom.attrib['material'] = f"{prefix}metallic"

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
    
    # ADD DUMMY MASS
    dummy_mass_injection = r'\1\n        <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0"/>'
    content = re.sub(r'(<body[^>]*>)', dummy_mass_injection, content)

    with open(out_path, 'w') as f:
        f.write(content)

