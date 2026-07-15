import glob
import xml.etree.ElementTree as ET

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    tree = ET.parse(filepath)
    changed = False
    for geom in tree.iter('geom'):
        name = geom.get('name', '')
        if name == '_solidified_adapter' or name.endswith('_solidified_adapter'):
            geom.attrib.pop('name', None)
            changed = True
            
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)
        print(f"Fixed {filepath}")
