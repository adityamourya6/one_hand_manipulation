#!/usr/bin/env python3
"""
Fix ALL active tool XMLs so they mate correctly like the Franka hand.

Root cause analysis:
- The Franka hand adapter in active_tools has NO rotation (identity quat)
  on its adapter body, and the weld relpose="0 0 0.107 0.9238795 0 0 -0.3826834"
  handles the -45deg Z rotation + 0.107m offset.
- All other tools have quat="0 1 0 0" (180deg Y-flip) on their adapter bodies,
  which flips the adapter upside down when mated.

Fix: Remove the 180deg Y-flip from all non-franka adapter bodies in active_tools.
Also fix tool spacing on the table so they don't stack on each other.
Also restore the correct weld relpose for all tools in kitchen_scene.xml.
"""
import re, os

active_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools'
kitchen = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'

# Tools to fix (not franka_hand - that one already works)
tools_to_fix = [
    'robotiq_2f85.xml',
    'cobot_pump.xml',
    'power_drill.xml',
    'shadow_dexee.xml',
    'allegro_hand.xml',
    'shadow_dex_ee.xml',
]

# Table positions for tools - spread evenly along the table Y axis
# Table is at pos="3.0 3.0 -0.375" with size="0.2 0.8 0.475"
# So table top Z = -0.375 + 0.475 = 0.1, table Y range = 3.0 ± 0.8 = [2.2, 3.8]
# Tool Z on table = 0.1 + 0.05 = 0.15 (slightly above table surface)
# Spread 7 tools across Y=[2.3, 3.7] => step = 1.4/6 ≈ 0.233
table_x = 3.0
table_z = 0.15
all_tools_y = {
    'franka_hand.xml': 2.3,
    'robotiq_2f85.xml': 2.53,
    'cobot_pump.xml': 2.77,
    'power_drill.xml': 3.0,
    'shadow_dexee.xml': 3.23,
    'allegro_hand.xml': 3.47,
    'shadow_dex_ee.xml': 3.7,
}

# Step 1: Fix adapter quats in all active tool files AND set tool positions on table
for filename in os.listdir(active_dir):
    if not filename.endswith('.xml'):
        continue
    
    filepath = os.path.join(active_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Fix adapter quat: change quat="0 1 0 0" to identity (no quat) on adapter bodies
    # The adapter bodies have names like "act_xxx_custom_adapter" or "act_xxx_xxx_custom_adapter"
    if filename in tools_to_fix:
        # Remove the quat="0 1 0 0" from adapter bodies
        content = re.sub(
            r'(<body name="[^"]*custom_adapter[^"]*" pos="0 0 0") quat="0 1 0 0"',
            r'\1',
            content
        )
        print(f"  Fixed adapter quat in {filename}")
    
    # Fix tool position on table
    if filename in all_tools_y:
        y = all_tools_y[filename]
        # Match the root body with tool_physical_ in its name
        content = re.sub(
            r'(<body name="[^"]*tool_physical_[^"]*") pos="[^"]*" quat="[^"]*"',
            rf'\1 pos="{table_x} {y} {table_z}" quat="0.7071068 0.7071068 0 0"',
            content
        )
        print(f"  Set {filename} table position to ({table_x}, {y}, {table_z})")
    
    with open(filepath, 'w') as f:
        f.write(content)

# Step 2: Fix weld relpose in kitchen_scene.xml
# ALL tools should use the same relpose as franka_hand since they now have 
# the same adapter orientation (identity)
with open(kitchen, 'r') as f:
    content = f.read()

# Set all robot_to_tool welds to use the same relpose as franka_hand
content = re.sub(
    r'(robot_to_tool_clean_(?:robotiq_2f85|cobot_pump|power_drill|shadow_dexee|allegro_hand|shadow_dex_ee)"[^>]*relpose=")[^"]*"',
    r'\g<1>0 0 0.107 0.9238795 0 0 -0.3826834"',
    content
)

# Also update the tools table position to match where we placed the tools
content = re.sub(
    r'(<body name="clean_tools_table" pos=")[^"]*"',
    r'\g<1>3.0 3.0 -0.375"',
    content
)

with open(kitchen, 'w') as f:
    f.write(content)

print("\nDone! All tools now have:")
print("  - Identity adapter orientation (matching franka_hand)")
print("  - Same weld relpose as franka_hand")
print("  - Evenly spaced positions on the table")
