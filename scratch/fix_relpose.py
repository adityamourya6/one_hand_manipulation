#!/usr/bin/env python3
import re

kitchen = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'

with open(kitchen, 'r') as f:
    content = f.read()

# Replace any existing relpose or add it if missing
# First, remove any existing relpose just in case
content = re.sub(r' relpose="[^"]+"', '', content)

# Now add the correct relpose to all robot_to_tool welds
relpose_str = ' relpose="0 0 0.107 0 1 0 0"'
content = re.sub(r'(<weld name="robot_to_tool_[^"]+" body1="link7" body2="[^"]+") (active="false" />)', r'\1' + relpose_str + r' \2', content)

with open(kitchen, 'w') as f:
    f.write(content)

print("Updated kitchen_scene.xml with correct relpose!")
