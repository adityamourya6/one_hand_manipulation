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
    import re
    new_content = re.sub(r'<extension>.*?</extension>', '', new_content, flags=re.DOTALL)
    new_content = re.sub(r'<plugin.*?>.*?</plugin>', '', new_content, flags=re.DOTALL)
    new_content = re.sub(r'<plugin.*?/>', '', new_content)
    new_content = re.sub(r'<include file="adapter_assets.xml"/>', '', new_content)
    new_content = new_content.replace('name="adapter_male_base"', f'name="{prefix}adapter_male_base"')
    new_content = new_content.replace('name="custom_adapter"', f'name="{prefix}custom_adapter"')
    new_content = re.sub(r'<actuator>.*?</actuator>', '', new_content, flags=re.DOTALL)
    new_content = re.sub(r'<sensor>.*?</sensor>', '', new_content, flags=re.DOTALL)

    with open(filepath, 'w') as f:
        f.write(new_content)
    print(f"Prepared {filename} with prefix {prefix}")

for filename, prefix in tools.items():
    prepare_tool(filename, prefix)
