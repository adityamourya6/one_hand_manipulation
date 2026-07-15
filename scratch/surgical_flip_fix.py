import glob
import re

files = glob.glob('src/one_hand_interface/config/tools/*.xml') + glob.glob('src/one_hand_interface/config/tools/*/*.xml')

for file_path in files:
    if "franka_hand.xml" in file_path or "adapter_assets.xml" in file_path:
        continue
    with open(file_path, 'r') as f:
        content = f.read()
        
    # We want to remove quat="0 1 0 0" or quat="0 0 1 0" from lines defining the adapter or connector/palm/forearm
    # Example: <body name="act_robotiq_2f85_custom_adapter" pos="0 0 0" quat="0 1 0 0">
    # We can just look for those bodies and replace their quat with nothing.
    
    def remove_quat(match):
        line = match.group(0)
        # Only remove if it's 0 1 0 0 or 0 0 1 0
        if 'quat="0 1 0 0"' in line or 'quat="0 0 1 0"' in line:
            print(f"Modifying line in {file_path}:\n  {line.strip()}")
            line = line.replace(' quat="0 1 0 0"', '')
            line = line.replace(' quat="0 0 1 0"', '')
            print(f"To:\n  {line.strip()}")
        return line
        
    # Find all body tags
    new_content = re.sub(r'<body[^>]+(?:adapter|connector|palm|forearm)[^>]+>', remove_quat, content)
    
    if new_content != content:
        with open(file_path, 'w') as f:
            f.write(new_content)
