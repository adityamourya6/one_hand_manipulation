import glob
import re

files = glob.glob('src/one_hand_interface/config/tools/**/robotiq_2f85.xml', recursive=True)

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    new_content = re.sub(r'name="fingers_actuator"', 'name="right_driver_joint"', content)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

