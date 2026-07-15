import xml.etree.ElementTree as ET
import os

base_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config'
kitchen_path = os.path.join(base_dir, 'kitchen_scene.xml')

def get_includes(xml_path):
    tree = ET.parse(xml_path)
    includes = []
    for inc in tree.getroot().findall('include'):
        includes.append(os.path.join(os.path.dirname(xml_path), inc.get('file')))
    return includes

all_files = [kitchen_path] + get_includes(kitchen_path)

seen_classes = set()
repeated = set()

for file_path in all_files:
    if not os.path.exists(file_path): continue
    try:
        tree = ET.parse(file_path)
    except:
        continue
    for d in tree.iter('default'):
        cls = d.get('class')
        if cls:
            if cls in seen_classes:
                repeated.add(cls)
                print(f"Repeated class found: {cls} in {file_path}")
            else:
                seen_classes.add(cls)

if not repeated:
    print("No repeated classes found!")
