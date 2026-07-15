import xml.etree.ElementTree as ET
import glob
from scipy.spatial.transform import Rotation as R
import numpy as np

def apply_transform(geom, body_pos, body_quat):
    # body_quat is [w, x, y, z] for MuJoCo
    geom_pos = geom.get('pos', '0 0 0')
    geom_quat = geom.get('quat', '1 0 0 0')
    
    g_p = np.array(list(map(float, geom_pos.split())))
    b_p = np.array(list(map(float, body_pos.split())))
    
    g_q = np.array(list(map(float, geom_quat.split())))
    b_q = np.array(list(map(float, body_quat.split())))
    
    # scipy expects [x, y, z, w]
    g_q_scipy = [g_q[1], g_q[2], g_q[3], g_q[0]]
    b_q_scipy = [b_q[1], b_q[2], b_q[3], b_q[0]]
    
    rot_b = R.from_quat(b_q_scipy)
    rot_g = R.from_quat(g_q_scipy)
    
    new_p = b_p + rot_b.apply(g_p)
    new_rot = rot_b * rot_g
    new_q_scipy = new_rot.as_quat()
    new_q = [new_q_scipy[3], new_q_scipy[0], new_q_scipy[1], new_q_scipy[2]]
    
    # format floats to avoid long decimals
    geom.set('pos', ' '.join(f"{x:.6g}" for x in new_p))
    geom.set('quat', ' '.join(f"{x:.6g}" for x in new_q))

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    tree = ET.parse(filepath)
    root = tree.getroot()
    
    # Find bodies containing 'adapter' or 'adapter_male_base'
    changed = False
    for parent in root.iter('body'):
        bodies_to_remove = []
        for body in parent.findall('body'):
            name = body.get('name', '')
            if 'adapter' in name and ('male_base' in name or 'custom_adapter' in name):
                print(f"Found adapter {name} in {filepath}")
                body_pos = body.get('pos', '0 0 0')
                body_quat = body.get('quat', '1 0 0 0')
                
                # Extract geoms
                for geom in body.findall('geom'):
                    apply_transform(geom, body_pos, body_quat)
                    # mark it with a comment or name so we know
                    geom.set('name', geom.get('name', '') + '_solidified_adapter')
                    parent.append(geom)
                
                bodies_to_remove.append(body)
                changed = True
        
        for b in bodies_to_remove:
            parent.remove(b)
            
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)
        # we might need to manually insert the declaration if it's missing, but lxml/ElementTree can be tricky
        with open(filepath, 'r') as f:
            content = f.read()
        if not content.startswith('<mujoco'):
            # if it was an include file with no mujoco tag, wait, these tools HAVE mujoco tags.
            pass
        print(f"Solidified {filepath}")

