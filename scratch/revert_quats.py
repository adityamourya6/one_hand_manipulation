import glob
import xml.etree.ElementTree as ET

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    tree = ET.parse(filepath)
    changed = False
    for body in tree.getroot().iter('body'):
        if 'tool_physical' in body.get('name', ''):
            body.set('quat', '0.7071068 0.7071068 0 0')
            changed = True
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)
