import glob
import os

for filepath in glob.glob('src/one_hand_interface/config/tools/*.xml'):
    with open(filepath, 'r') as f:
        content = f.read()
    
    if 'adapter_assets.xml' in content:
        content = content.replace('<include file="adapter_assets.xml"/>\n', '')
        content = content.replace('<include file="adapter_assets.xml"/>', '')
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Removed from {filepath}")

# Now add it to kitchen_scene.xml if not present
kitchen = 'src/one_hand_interface/config/kitchen_scene.xml'
with open(kitchen, 'r') as f:
    kitchen_content = f.read()

if 'adapter_assets.xml' not in kitchen_content:
    # Insert right after <mujoco> or <compiler>
    insert_pos = kitchen_content.find('<compiler')
    if insert_pos == -1:
        insert_pos = kitchen_content.find('<mujoco>') + len('<mujoco>')
        
    kitchen_content = kitchen_content[:insert_pos] + '\n  <include file="tools/adapter_assets.xml"/>\n  ' + kitchen_content[insert_pos:]
    with open(kitchen, 'w') as f:
        f.write(kitchen_content)
    print("Added to kitchen_scene.xml")
