import glob
import xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R
import numpy as np

# We want to rotate the tools 180 degrees around the GLOBAL Z axis, 
# so they point the opposite way horizontally, but stay right-side up!

# Original quat was w=0.7071068, x=0.7071068, y=0, z=0
# Scipy format is [x, y, z, w]
q_orig_scipy = [0.7071068, 0, 0, 0.7071068]
rot_orig = R.from_quat(q_orig_scipy)

# 180 around global Z
rot_flip_z = R.from_rotvec([0, 0, np.pi])

# Apply global rotation: R_new = R_flip_z * R_orig
rot_new = rot_flip_z * rot_orig

new_q_scipy = rot_new.as_quat()
# back to mujoco [w, x, y, z]
new_q = [new_q_scipy[3], new_q_scipy[0], new_q_scipy[1], new_q_scipy[2]]
new_quat_str = ' '.join(f"{x:.6g}" for x in new_q)
print("New quat:", new_quat_str)

for filepath in glob.glob('config/tools/active_tools/*.xml'):
    if 'franka_hand' in filepath:
        # Revert franka hand to original just in case
        tree = ET.parse(filepath)
        for body in tree.getroot().iter('body'):
            if 'tool_physical' in body.get('name', ''):
                body.set('quat', '0.7071068 0.7071068 0 0')
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)
        continue
        
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False
    
    for body in root.iter('body'):
        name = body.get('name', '')
        if 'tool_physical' in name:
            body.set('quat', new_quat_str)
            changed = True
            print(f"Flipped Z for {filepath}")
            
    if changed:
        tree.write(filepath, xml_declaration=False, short_empty_elements=True)

