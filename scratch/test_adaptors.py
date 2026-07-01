import os
import subprocess
import xml.etree.ElementTree as ET

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
tools = [
    'franka_hand.xml',
    'allegro_hand.xml',
    'shadow_dex_ee.xml',
    'shadow_dexee.xml',
    'power_drill.xml',
    'cobot_pump.xml',
    'robotiq_2f85.xml'
]

template = """<mujoco>
  <!-- Include the tool first so its <default> blocks precede our <asset> block -->
  <include file="{tool_path}"/>

  <compiler angle="radian" meshdir="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets"/>
  <visual>
    <global azimuth="130" elevation="-45"/>
  </visual>
  <asset>
    <material name="off_white" rgba="0.9 0.9 0.9 1"/>
    <material name="black" rgba="0.2 0.2 0.2 1"/>
    <material name="white" rgba="1 1 1 1"/>
    <mesh name="franka_adapter_female" file="/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_female_final.obj"/>
  </asset>

  <worldbody>
    <light pos="0 0 1" dir="0 0 -1" directional="true"/>
    
    <!-- The Robot Wrist (Female Adapter) perfectly at the origin -->
    <body name="robot_wrist" pos="0 0 0">
      <geom type="mesh" mesh="franka_adapter_female" material="white" rgba="0.8 0.8 0.8 0.5"/>
    </body>
  </worldbody>
</mujoco>
"""

# Let's generate a test file for the first tool to show the user
tool_to_test = 'franka_hand.xml'
tool_path = os.path.join(tools_dir, tool_to_test)

with open('/home/mourya/one_hand_ws/scratch/test_mate.xml', 'w') as f:
    f.write(template.replace('{tool_path}', tool_path))

print(f"Generated test_mate.xml for {tool_to_test}. Run: python3 -m mujoco.viewer --mjcf /home/mourya/one_hand_ws/scratch/test_mate.xml")
