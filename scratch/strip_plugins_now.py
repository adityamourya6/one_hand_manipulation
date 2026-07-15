import os
import glob
import xml.etree.ElementTree as ET

def remove_plugins(xml_path):
    try:
        tree = ET.parse(xml_path)
    except:
        return
        
    root = tree.getroot()
    changed = False
    
    # Remove all <extension> and <plugin> tags recursively
    # In ElementTree, we have to find parents to remove children
    for parent in root.iter():
        for child in list(parent):
            if child.tag in ['extension', 'plugin']:
                parent.remove(child)
                changed = True
                
    if changed:
        print(f"Stripped plugins from {xml_path}")
        tree.write(xml_path)

tools = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/*.xml')
for tool in tools:
    remove_plugins(tool)
