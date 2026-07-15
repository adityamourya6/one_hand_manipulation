import glob
import re

files = glob.glob('src/one_hand_interface/config/k/assets/*.xml')

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    # Remove the entire <compiler ... /> tag if it exists!
    new_content = re.sub(r'<compiler[^>]*/>', '', content)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

