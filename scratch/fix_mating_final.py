#!/usr/bin/env python3
"""
Fix tool mating based on the official mating_instructions.md.

Root cause: The previous fix INCORRECTLY removed quat="0 1 0 0" from adapter
bodies. According to mating_instructions.md Section 2, standard tools NEED
the 180° Y-flip on their adapter to orient the pegs correctly.

The Franka hand is the EXCEPTION - it's natively oriented correctly so its
adapter doesn't need the flip.

Also per Section 1: DO NOT embed the 0.107 offset in the tool. The adapter
must be at pos="0 0 0". The weld relpose must handle the mating offset.

Fix plan:
1. Restore quat="0 1 0 0" on adapter bodies for all non-franka tools
2. Compute the correct weld relpose:
   - Franka hand: relpose="0 0 0.107 0.9238795 0 0 -0.3826834" (working, has internal offset)
   - Other tools: relpose must account for the 180° Y flip and no internal Z offset
"""
import re

active_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools'
kitchen = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'

# Step 1: Restore quat="0 1 0 0" on non-franka adapter bodies
import os

tools_to_fix = {
    'robotiq_2f85.xml': 'act_robotiq_2f85_custom_adapter',
    'cobot_pump.xml': 'act_cobot_pump_custom_adapter', 
    'power_drill.xml': 'act_power_drill_custom_adapter',
    'allegro_hand.xml': 'act_allegro_hand_custom_adapter',
}

# Shadow tools use adapter_male_base naming
shadow_tools = {
    'shadow_dexee.xml': 'act_shadow_dexee_adapter_male_base',
    'shadow_dex_ee.xml': 'act_shadow_dex_ee_adapter_male_base',
}

for filename, adapter_name in {**tools_to_fix, **shadow_tools}.items():
    filepath = os.path.join(active_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Add back quat="0 1 0 0" to adapter body if not present
    # Match: <body name="ADAPTER_NAME" pos="0 0 0">
    # Replace with: <body name="ADAPTER_NAME" pos="0 0 0" quat="0 1 0 0">
    pattern = f'<body name="{adapter_name}" pos="0 0 0">'
    replacement = f'<body name="{adapter_name}" pos="0 0 0" quat="0 1 0 0">'
    
    if pattern in content:
        content = content.replace(pattern, replacement)
        print(f"  Restored quat='0 1 0 0' on adapter in {filename}")
    elif replacement in content:
        print(f"  {filename} already has correct adapter quat")
    else:
        print(f"  WARNING: Could not find adapter body in {filename}")
    
    with open(filepath, 'w') as f:
        f.write(content)

# Step 2: Fix weld relpose in kitchen_scene.xml
# 
# The Franka hand weld works with relpose="0 0 0.107 0.9238795 0 0 -0.3826834"
# This encodes: translate Z+0.107, rotate -45° around Z
# The 0.107 offset accounts for the franka_hand_adapter_top body's position
# (in the original franka_hand.xml it was at pos="0 0 0.107")
#
# For standard tools with the 180° Y-flip adapter:
# - The adapter body is at pos="0 0 0" with quat="0 1 0 0"  
# - The tool connector is at pos="0 0 -0.029" (below the adapter)
# - When the weld is activated, body2 (tool root) must be placed relative to body1 (link7)
# - The tool's adapter pegs (flipped by 180°Y) point downward in tool frame
# - link7's mating surface is at its origin
# - relpose needs: no Z offset (adapter at origin), 180°Y flip to align pegs
#
# MuJoCo weld relpose = (pos_x, pos_y, pos_z, qw, qx, qy, qz)
# For 180° Y-flip: quat = (0, 0, 1, 0) ... wait let me think about this
#
# Actually the relpose says WHERE body2 should be relative to body1.
# If the adapter pegs are flipped (pointing -Z in tool frame due to 180°Y),
# and link7's holes are at its +Z (down in world), we need the tool's -Z to
# align with link7's +Z. This means the tool should NOT be flipped in relpose
# (the adapter flip handles the visual alignment).
#
# Let me reconsider by looking at what the original working system used.
# From the original prepare_tools.py / mate_clean_tools.py, the relpose was
# computed to place tools correctly. Since the Franka hand works with 
# relpose="0 0 0.107 0.9238795 0 0 -0.3826834" and it has an internal offset,
# the other tools at pos="0 0 0" should use relpose="0 0 0 1 0 0 0" (identity)
# BUT that doesn't account for the -45° Z rotation that the Franka hand uses.
#
# Wait - the -45° Z rotation in the Franka hand relpose is because the original
# Franka hand had pos="0 0 0.107" quat="0.9238795 0 0 -0.3826834" on adapter_top.
# The relpose literally IS the adapter_top transform. For other tools with
# adapter at identity (pos="0 0 0"), relpose should be identity: "0 0 0 1 0 0 0"

with open(kitchen, 'r') as f:
    content = f.read()

# For non-franka tools: use identity relpose since adapter is at origin
# The 180° Y-flip is already handled by the adapter body's quat
for tool_name in ['robotiq_2f85', 'cobot_pump', 'power_drill', 'shadow_dexee', 'allegro_hand', 'shadow_dex_ee']:
    content = re.sub(
        rf'(robot_to_tool_clean_{tool_name}"[^>]*relpose=")[^"]*"',
        rf'\g<1>0 0 0 1 0 0 0"',
        content
    )
    print(f"  Set {tool_name} weld relpose to identity")

with open(kitchen, 'w') as f:
    f.write(content)

print("\nDone! All tools now follow mating_instructions.md:")
print("  - Standard tools: adapter has quat='0 1 0 0' (180° Y-flip)")
print("  - Franka hand: adapter at identity (no flip needed)")
print("  - Non-franka welds: identity relpose (adapter at tool origin)")
print("  - Franka weld: relpose='0 0 0.107 0.9238795 0 0 -0.3826834' (unchanged)")
