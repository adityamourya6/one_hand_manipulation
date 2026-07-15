import glob
import xml.etree.ElementTree as ET

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    if 'franka_hand' in filepath: continue
    tree = ET.parse(filepath)
    changed = False
    for body in tree.getroot().iter('body'):
        if 'tool_physical' in body.get('name', ''):
            body.set('quat', '0.001 0 0.707107 0.707107')
            changed = True
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)
