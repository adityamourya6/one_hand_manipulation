import glob
import re

files = glob.glob('src/one_hand_interface/config/tools/**/shadow_dex_ee.xml', recursive=True)

replacements = {
    'name="rh_A_FFJ0"': 'name="rh_FFJ2"',
    'name="rh_A_MFJ0"': 'name="rh_MFJ2"',
    'name="rh_A_RFJ0"': 'name="rh_RFJ2"',
    'name="rh_A_LFJ0"': 'name="rh_LFJ2"'
}

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    new_content = content
    for old, new in replacements.items():
        new_content = new_content.replace(old, new)

    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Updated {filepath}")

