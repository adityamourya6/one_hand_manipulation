import glob
import xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R
import numpy as np

# 180 degree rotation around X axis (w, x, y, z)
# flip_q = [0, 1, 0, 0]
# 180 degree rotation around Y axis
flip_q_scipy = [0, 1, 0, 0] # scipy is [x, y, z, w]

rot_flip = R.from_quat(flip_q_scipy)

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    if 'franka_hand' in filepath:
        continue
        
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False
    
    for body in root.iter('body'):
        name = body.get('name', '')
        if 'tool_physical' in name:
            quat_str = body.get('quat', '1 0 0 0')
            q = np.array(list(map(float, quat_str.split())))
            
            # scipy expects [x, y, z, w]
            q_scipy = [q[1], q[2], q[3], q[0]]
            
            rot_orig = R.from_quat(q_scipy)
            # Apply flip (local rotation)
            rot_new = rot_orig * rot_flip
            
            new_q_scipy = rot_new.as_quat()
            new_q = [new_q_scipy[3], new_q_scipy[0], new_q_scipy[1], new_q_scipy[2]]
            
            body.set('quat', ' '.join(f"{x:.6g}" for x in new_q))
            changed = True
            print(f"Flipped root body of {filepath}")
            
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)

