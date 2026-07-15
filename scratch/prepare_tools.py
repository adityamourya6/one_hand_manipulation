import os
import xml.etree.ElementTree as ET

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
tools = {
    'franka_hand.xml': 'franka_',
    'allegro_hand.xml': 'allegro_',
    'shadow_dex_ee.xml': 'shadow_dex_',
    'shadow_dexee.xml': 'shadow_ee_',
    'power_drill.xml': 'drill_',
    'cobot_pump.xml': 'pump_',
    'robotiq_2f85.xml': 'robotiq_'
}

def prepare_tool(filename, prefix):
    filepath = os.path.join(tools_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()

    # 1. Parse XML to find classes and assets to prefix
    try:
        tree = ET.fromstring(content)
    except Exception as e:
        print(f"Failed to parse {filename}: {e}")
        return

    classes_to_prefix = set()
    for el in tree.iter():
        c = el.get('class')
        if c: classes_to_prefix.add(c)
        if el.tag == 'default':
            c = el.get('class')
            if c: classes_to_prefix.add(c)

    assets_to_prefix = set()
    for asset in tree.findall('asset'):
        for tag in ['material', 'mesh', 'texture']:
            for el in asset.findall(tag):
                name = el.get('name')
                if name: assets_to_prefix.add(name)

    # 2. String replacements to apply prefixes
    new_content = content
    for c in classes_to_prefix:
        if not c.startswith(prefix):
            new_content = new_content.replace(f'class="{c}"', f'class="{prefix}{c}"')
            new_content = new_content.replace(f'childclass="{c}"', f'childclass="{prefix}{c}"')

    for a in assets_to_prefix:
        if not a.startswith(prefix):
            new_content = new_content.replace(f'name="{a}"', f'name="{prefix}{a}"')
            new_content = new_content.replace(f'material="{a}"', f'material="{prefix}{a}"')
            new_content = new_content.replace(f'mesh="{a}"', f'mesh="{prefix}{a}"')
            new_content = new_content.replace(f'texture="{a}"', f'texture="{prefix}{a}"')

    # 3. Strip problematic plugins and duplicate includes
    # We DO NOT strip actuators and sensors. Instead, we prefix their references to joints and tendons.
    # In XML, actuators use tendon="name" or joint="name". We will let the prefix apply to them if they are unique,
    # but the easiest way is to use regex to prefix tendon="..." and joint="..." everywhere in the file!
    # Wait, prepare_tools.py does a naive string replace. We need to be careful.
    
    # 3. Strip problematic plugins and duplicate includes
    import re
    new_content = re.sub(r'<extension>.*?</extension>', '', new_content, flags=re.DOTALL)
    new_content = re.sub(r'<plugin.*?>.*?</plugin>', '', new_content, flags=re.DOTALL)
    new_content = re.sub(r'<plugin.*?/>', '', new_content)
    # DO NOT strip adapter_assets.xml because we need it for the tools if they aren't included globally.
    # Actually, kitchen_scene.xml includes adapter_assets globally, but if we remove the include here, 
    # we don't get the duplicate mesh error. So keeping the include strip is fine.
    new_content = re.sub(r'<include file="adapter_assets.xml"/>', '', new_content)
    
    # Prefix adapter parts so they don't conflict
    new_content = new_content.replace('name="adapter_male_base"', f'name="{prefix}adapter_male_base"')
    new_content = new_content.replace('name="custom_adapter"', f'name="{prefix}custom_adapter"')
    
    # Prefix joints and tendons that are referenced in actuators/sensors
    # Since we are renaming the joints/tendons globally in generate_active_tools, we don't need to do it here?
    # Wait! prepare_tools.py DOES NOT prefix joint names! The active tool wrapper script does!
    # Ah! The script `prepare_tools.py` DOES NOT PREFIX JOINTS. 
    # It only prefixes classes and assets!


    with open(filepath, 'w') as f:
        f.write(new_content)
    print(f"Prepared {filename} with prefix {prefix}")

for filename, prefix in tools.items():
    prepare_tool(filename, prefix)
