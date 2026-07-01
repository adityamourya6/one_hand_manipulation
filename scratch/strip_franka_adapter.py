import os, re
path = 'src/one_hand_interface/config/tools/active_tools/franka_hand.xml'
with open(path, 'r') as f:
    content = f.read()
content = re.sub(r'<mesh[^>]*name="franka_adapter_male"[^>]*/>', '', content)
with open(path, 'w') as f:
    f.write(content)
