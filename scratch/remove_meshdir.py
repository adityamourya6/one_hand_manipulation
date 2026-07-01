import glob
import re

files = glob.glob('src/one_hand_interface/config/*.xml')

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    # Remove meshdir="assets" from compiler tag
    new_content = re.sub(r'\bmeshdir="assets"\s*', '', content)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

