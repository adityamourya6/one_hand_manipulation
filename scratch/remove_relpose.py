#!/usr/bin/env python3
import re

kitchen = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'

with open(kitchen, 'r') as f:
    content = f.read()

# Remove relpose="..." from all weld tags.
# This forces MuJoCo to calculate relpose dynamically based on the current
# relative poses of the bodies at the exact moment the weld is activated!
# Since test_all_mating.py moves the arm precisely to align with the tool,
# the dynamic relpose will perfectly lock them without any snapping/sliding!

# regex to find relpose="..." and remove it
content = re.sub(r'\s+relpose="[^"]*"', '', content)

with open(kitchen, 'w') as f:
    f.write(content)

print("Removed all relpose attributes from kitchen_scene.xml welds!")
