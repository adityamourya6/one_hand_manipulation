import os
import re
tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/final_spooled_tools'
for f in os.listdir(tools_dir):
    if not f.endswith('.xml'): continue
    path = os.path.join(tools_dir, f)
    with open(path, 'r') as file: content = file.read()
    # Add a dummy geom to every body that doesn't have an inertial tag
    # Actually, just add it to EVERY body, it's safer
    new_content = re.sub(r'(<body[^>]*>)', r'\1\n<geom type="sphere" size="0.001" mass="0.01" group="5" contype="0" conaffinity="0"/>', content)
    with open(path, 'w') as file: file.write(new_content)
