import os
import re

with open("scratch/robotiq_generated.urdf", "r") as f:
    content = f.read()

# The script generated two identical visuals for every link because of visual/collision geoms in Mujoco.
# Let's replace the second <visual> with <collision> using regex
def replace_second_visual(match):
    text = match.group(0)
    parts = text.split('<visual>')
    if len(parts) == 3:
        return parts[0] + '<visual>' + parts[1] + '<collision>' + parts[2].replace('</visual>', '</collision>')
    return text

content = re.sub(r'(<visual>.*?</visual>)\s*(<visual>.*?</visual>)', replace_second_visual, content, flags=re.DOTALL)

# Let's fix the root link. 
# The script generated: <parent link="tool_physical_robotiq_2f85"/>
# We want it to attach to robotiq_base_link
content = content.replace('tool_physical_robotiq_2f85', 'robotiq_base_link')

# Remove the old robotiq_tool_connector to base link offset, let's keep it as is from the MJCF.
# We will wrap this in the xacro tags.
xacro_content = """<?xml version="1.0" encoding="utf-8"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="standalone_robotiq_2f85">

  <xacro:include filename="$(find one_hand_interface)/urdf/schunk_tool_plate.xacro"/>

  <!-- Mount point for the Schunk adapter plate -->
  <link name="schunk_mount"/>

  <joint name="mount_to_plate" type="fixed">
    <parent link="schunk_mount"/>
    <child link="robotiq_base_link_schunk_plate"/>
    <origin xyz="0 0 -0.02" rpy="0 0 0"/>
  </joint>

  <!-- The base link of the Robotiq Gripper -->
  <link name="robotiq_base_link"/>
  
  <!-- Generate the standard Schunk Adapter Plate connected to our base link -->
  <xacro:schunk_tool_plate tool_base_link="robotiq_base_link"/>
  
"""

xacro_content += content
xacro_content += "\n</robot>\n"

with open("src/one_hand_interface/urdf/external_tools/standalone_robotiq_2f85.urdf.xacro", "w") as f:
    f.write(xacro_content)

print("URDF updated.")
