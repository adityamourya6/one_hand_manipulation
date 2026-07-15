import glob
import re
import os

files = glob.glob('src/one_hand_interface/config/tools/*.xml')

for filepath in files:
    filename = os.path.basename(filepath).split('.')[0]
    with open(filepath, 'r') as f:
        content = f.read()

    new_content = content
    # Replace duplicate bodies we copy-pasted
    new_content = re.sub(r'name="custom_adapter"', f'name="{filename}_custom_adapter"', new_content)
    new_content = re.sub(r'name="adapter_male_base"', f'name="{filename}_adapter_male_base"', new_content)
    new_content = re.sub(r'name="franka_adapter_male_base"', f'name="{filename}_adapter_male_base"', new_content)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

