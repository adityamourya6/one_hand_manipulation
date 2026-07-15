import os
import xml.etree.ElementTree as ET

def isolate_assets(filepath, prefix):
    try:
        tree = ET.parse(filepath)
    except:
        return
    root = tree.getroot()
    
    names_to_rename = set()
    
    # Find all generic materials, meshes, textures
    for asset in root.findall('asset'):
        for tag in ['material', 'mesh', 'texture']:
            for el in asset.findall(tag):
                name = el.get('name')
                if name and not name.startswith(prefix) and not name.startswith('franka_'):
                    names_to_rename.add(name)
                    
    if not names_to_rename:
        return
        
    print(f"Isolating assets in {filepath} with prefix {prefix}_")
    
    with open(filepath, 'r') as f:
        content = f.read()
        
    for name in names_to_rename:
        # replace definitions and usages
        content = content.replace(f'name="{name}"', f'name="{prefix}_{name}"')
        content = content.replace(f'material="{name}"', f'material="{prefix}_{name}"')
        content = content.replace(f'mesh="{name}"', f'mesh="{prefix}_{name}"')
        content = content.replace(f'texture="{name}"', f'texture="{prefix}_{name}"')
        
    with open(filepath, 'w') as f:
        f.write(content)

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
isolate_assets(os.path.join(tools_dir, 'allegro_hand.xml'), 'al')
isolate_assets(os.path.join(tools_dir, 'shadow_dex_ee.xml'), 'sh')
isolate_assets(os.path.join(tools_dir, 'shadow_dexee.xml'), 'shee')
isolate_assets(os.path.join(tools_dir, 'power_drill.xml'), 'pd')
isolate_assets(os.path.join(tools_dir, 'cobot_pump.xml'), 'cp')
isolate_assets(os.path.join(tools_dir, 'robotiq_2f85.xml'), 'rq')
