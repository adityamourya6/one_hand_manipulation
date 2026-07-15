import math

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
        
        # Add 180 degrees (3.14159265 rad) to shift from -90 to +90 total rotation
        values[0] += math.pi
        
        # Wrap to [-pi, pi]
        values[0] = (values[0] + math.pi) % (2 * math.pi) - math.pi
        
        new_array_str = ', '.join([f"{v:.3f}" for v in values])
        lines[i] = f"{head}[{new_array_str}]{tail}"

with open(script_file, 'w') as f:
    f.writelines(lines)
print("Updated run_full_sequence.py to +90 degree rotation with wrapping.")
