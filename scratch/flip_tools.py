import os
import glob
import re

tools_dir = "/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools"
xml_files = glob.glob(os.path.join(tools_dir, "*.xml"))

for f in xml_files:
    with open(f, 'r') as file:
        content = file.read()
    
    # replace quat="0.7071068 0.7071068 0 0" with quat="0 0 -0.7071068 0.7071068"
    new_content = content.replace('quat="0.7071068 0.7071068 0 0"', 'quat="0 0 -0.7071068 0.7071068"')
    
    # some files might have slightly different spacing or rounding, check regex if replace didn't work
    if new_content == content:
        # try regex for similar ones
        new_content = re.sub(r'quat\s*=\s*"0\.7071068\s+0\.7071068\s+0\s+0"', 'quat="0 0 -0.7071068 0.7071068"', content)

    if new_content != content:
        with open(f, 'w') as file:
            file.write(new_content)
        print(f"Updated {os.path.basename(f)}")
    else:
        print(f"No match found in {os.path.basename(f)}")
