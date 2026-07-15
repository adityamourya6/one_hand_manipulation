import re

# Spacer block (cylinder radius 0.04, length 0.01 at pos 0 0 -0.024)
spacer_xml = """
  <!-- Spacer block to fill the 1cm gap -->
  <link name="act_robotiq_2f85_spacer">
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0" />
      <geometry>
        <cylinder radius="0.04" length="0.01" />
      </geometry>
      <material name="spacer_gray">
        <color rgba="0.5 0.5 0.5 1"/>
      </material>
    </visual>
  </link>
  <joint name="act_robotiq_2f85_base_to_spacer" type="fixed">
    <parent link="robotiq_base_link"/>
    <child link="act_robotiq_2f85_spacer"/>
    <origin xyz="0 0 -0.024" rpy="0 0 0" />
  </joint>
"""

# Now we need to inject the cylinder and boxes into the adapter link
adapter_base_xml = """
    <visual>
      <origin xyz="0 0 0.019" rpy="0 0 0" />
      <geometry>
        <cylinder radius="0.038" length="0.002" />
      </geometry>
      <material name="adapter_black">
        <color rgba="0.1 0.1 0.1 1"/>
      </material>
    </visual>
    <visual>
      <origin xyz="0 -0.0415 0.01" rpy="0 0 0" />
      <geometry>
        <box size="0.06 0.02 0.002" />
      </geometry>
      <material name="adapter_black"/>
    </visual>
    <visual>
      <origin xyz="0 0.0415 0.01" rpy="0 0 0" />
      <geometry>
        <box size="0.06 0.02 0.002" />
      </geometry>
      <material name="adapter_black"/>
    </visual>
"""

urdf_file = "/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/standalone_robotiq_2f85.urdf.xacro"
with open(urdf_file, "r") as f:
    content = f.read()

# Add spacer xml before </robot>
if 'act_robotiq_2f85_spacer' not in content:
    content = content.replace('</robot>', spacer_xml + '\n</robot>')

# Add adapter base to adapter link
# Find <link name="act_robotiq_2f85_robotiq_2f85_custom_adapter"> and inject before </link>
link_pattern = r'(<link name="act_robotiq_2f85_robotiq_2f85_custom_adapter">.*?</visual>)'
if 'radius="0.038"' not in content:
    content = re.sub(link_pattern, rf'\1\n{adapter_base_xml}', content, flags=re.DOTALL)

with open(urdf_file, "w") as f:
    f.write(content)

print("URDF Geometry fixed.")
