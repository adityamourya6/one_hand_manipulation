#!/usr/bin/env python3
import os

tools_dir = "/home/mourya/one_hand_ws/src/one_hand_interface/config/tools"

tools_data = [
    ("franka_hand.xml", -0.6, None),
    ("robotiq_2f85.xml", -0.4, "0 0.7071068 -0.7071068 0"),
    ("cobot_pump.xml", -0.2, "0 0.7071068 -0.7071068 0"),
    ("power_drill.xml", 0.0, "0 0.7071068 -0.7071068 0"),
    ("shadow_dexee.xml", 0.2, "0 0.7071068 -0.7071068 0"),
    ("allegro_hand.xml", 0.4, "0 0.7071068 -0.7071068 0"),
    ("shadow_dex_ee.xml", 0.6, "0 0.7071068 -0.7071068 0")
]

for filename, y_pos, adapter_quat in tools_data:
    filepath = os.path.join(tools_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()

    # Fix root body pos
    import re
    # Match <body name="tool_physical_..." pos="..." quat="...">
    content = re.sub(
        r'(<body name="tool_physical_[^"]+" pos=")[^"]+(" quat="[^"]+">)',
        rf'\g<1>-0.5 {y_pos} 0.533\g<2>',
        content
    )

    # Fix adapter quat for non-franka tools
    if adapter_quat:
        # Match <body name="..._custom_adapter" pos="0 0 0" quat="0 1 0 0">
        content = re.sub(
            r'(<body name="[^"]+_custom_adapter" pos="0 0 0" quat=")0 1 0 0(">)',
            rf'\g<1>{adapter_quat}\g<2>',
            content
        )

    with open(filepath, 'w') as f:
        f.write(content)

print("Tool files updated successfully.")
