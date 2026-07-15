import os
import xml.etree.ElementTree as ET
import glob

def namespace_tool(filepath, prefix):
    # Parse the XML to find all classes defined
    try:
        tree = ET.parse(filepath)
    except:
        return
    root = tree.getroot()
    
    classes_to_rename = set()
    for d in root.iter('default'):
        c = d.get('class')
        if c:
            # Don't rename if already prefixed
            if not c.startswith(prefix):
                classes_to_rename.add(c)
                
    if not classes_to_rename:
        return
        
    print(f"Namespacing {filepath} with prefix {prefix}_")
    
    # Read raw text to replace
    with open(filepath, 'r') as f:
        content = f.read()
        
    for c in classes_to_rename:
        # replace class definitions and usages
        content = content.replace(f'class="{c}"', f'class="{prefix}_{c}"')
        content = content.replace(f'childclass="{c}"', f'childclass="{prefix}_{c}"')
        
    with open(filepath, 'w') as f:
        f.write(content)

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
namespace_tool(os.path.join(tools_dir, 'allegro_hand.xml'), 'al')
namespace_tool(os.path.join(tools_dir, 'shadow_dex_ee.xml'), 'sh')
namespace_tool(os.path.join(tools_dir, 'shadow_dexee.xml'), 'shee')
namespace_tool(os.path.join(tools_dir, 'power_drill.xml'), 'pd')
namespace_tool(os.path.join(tools_dir, 'cobot_pump.xml'), 'cp')
namespace_tool(os.path.join(tools_dir, 'robotiq_2f85.xml'), 'rq')

# Note: We intentionally skip franka_hand.xml since it must share the franka classes with the main arm!
print("Namespacing complete!")
