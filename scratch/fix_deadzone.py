import math
import xml.etree.ElementTree as ET

# 1. Revert run_full_sequence.py back to original
script_file = 'scratch/run_full_sequence.py'
with open(script_file, 'r') as f:
    lines = f.readlines()

in_poses = False
for i, line in enumerate(lines):
    if 'poses = {' in line:
        in_poses = True
        continue
    if in_poses and '}' in line:
        in_poses = False
        continue
    
    if in_poses and ':' in line:
        parts = line.split('[')
        head = parts[0]
        array_str = parts[1].split(']')[0]
        tail = parts[1].split(']')[1]
        
        values = [float(v.strip()) for v in array_str.split(',')]
        
        # Revert the +90 degree rotation (subtract pi)
        values[0] -= math.pi
        
        # Wrap to [-pi, pi]
        values[0] = (values[0] + math.pi) % (2 * math.pi) - math.pi
        
        new_array_str = ', '.join([f"{v:.3f}" for v in values])
        lines[i] = f"{head}[{new_array_str}]{tail}"

with open(script_file, 'w') as f:
    f.writelines(lines)
print("Reverted run_full_sequence.py to original joint angles.")

# 2. Rotate robot base by +90 degrees in panda.xml
panda_file = 'src/one_hand_interface/config/panda.xml'
tree = ET.parse(panda_file)
root = tree.getroot()
for body in root.iter('body'):
    if body.get('name') == 'link0':
        body.set('quat', '0.7071068 0 0 0.7071068') # +90 degrees around Z
        print("Updated panda.xml link0 with +90 quat")
tree.write(panda_file)
