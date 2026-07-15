import os
import re

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools'
for file in os.listdir(tools_dir):
    if not file.endswith('.xml'): continue
    filepath = os.path.join(tools_dir, file)
    with open(filepath, 'r') as f:
        content = f.read()
    if 'adapter_assets.xml' in content:
        content = re.sub(r'<include file="adapter_assets\.xml"\s*/>', '', content)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Stripped from {file}")
