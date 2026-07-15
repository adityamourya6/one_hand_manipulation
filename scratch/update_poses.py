import re

with open('/home/mourya/one_hand_ws/scratch/test_all_mating.py', 'r') as f:
    content = f.read()

def shift_pose(match):
    pose_name = match.group(1)
    nums_str = match.group(2)
    nums = [float(x.strip()) for x in nums_str.split(',')]
    
    # Apply offset to Base Pan (Joint 0) by -3.14 radians (180 degrees) 
    # to point the robot to the exact opposite "other side"
    nums[0] -= 3.14
    
    new_nums_str = ', '.join(f"{x:.3f}" for x in nums)
    return f'"{pose_name}": [{new_nums_str}]'

new_content = re.sub(r'"([a-zA-Z0-9_]+)":\s*\[(.*?)\]', shift_pose, content)

with open('/home/mourya/one_hand_ws/scratch/test_all_mating.py', 'w') as f:
    f.write(new_content)

print("Poses updated to the other side (-3.14 rad).")
