import glob
import re

files = glob.glob('src/one_hand_interface/config/tools/**/franka_hand.xml', recursive=True)

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    new_content = re.sub(r'name="franka_actuator8"', 'name="finger_joint1"', content)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

