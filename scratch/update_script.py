import math

filepath = '/home/mourya/one_hand_ws/scratch/test_all_mating.py'
with open(filepath, 'r') as f:
    lines = f.readlines()

new_lines = []
in_poses = False
for i, line in enumerate(lines):
    if 'poses = {' in line:
        in_poses = True
        new_lines.append(line)
        continue
    if in_poses and '}' in line:
        in_poses = False
        new_lines.append(line)
        continue

    if in_poses and ':' in line:
        # e.g. "franka_pre": [2.367, 1.135, -0.055, -1.703, 0.166, 2.834, 1.399],
        parts = line.split(':')
        key = parts[0].strip().replace('"', '')
        if key not in ['safe', 'franka_pre', 'franka_dock']:
            arr_str = parts[1].strip()
            if arr_str.endswith(','):
                arr_str = arr_str[:-1]
            arr = eval(arr_str)
            # Subtract pi from joint 7
            arr[6] = round(arr[6] - math.pi, 3)
            new_line = f'        "{key}": {arr},\n'
            new_lines.append(new_line)
        else:
            new_lines.append(line)
    elif "tools_sequence = [" in line:
        new_lines.append(line)
    elif '("drill", poses["drill_pre"], poses["drill_dock"])' in line:
        new_lines.append('        ("power_drill", poses["drill_pre"], poses["drill_dock"]),\n')
    elif '("shadow_hand", poses["shadow_pre"], poses["shadow_dock"])' in line:
        new_lines.append('        ("shadow_dex_ee", poses["shadow_pre"], poses["shadow_dock"]),\n')
    elif '("shadow_hand2", poses["shadow2_pre"], poses["shadow2_dock"])' in line:
        new_lines.append('        ("shadow_dexee", poses["shadow2_pre"], poses["shadow2_dock"])\n')
    else:
        new_lines.append(line)

with open(filepath, 'w') as f:
    f.writelines(new_lines)

print("Updated test_all_mating.py with pi offsets and correct names.")
