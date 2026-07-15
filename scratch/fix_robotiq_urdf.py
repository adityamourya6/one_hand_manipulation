import re

input_file = 'scratch/robotiq_generated.urdf'
output_file = 'src/one_hand_interface/urdf/external_tools/standalone_robotiq_2f85.urdf.xacro'

with open(input_file, 'r') as f:
    urdf = f.read()

# Rename root link so TF sync works
urdf = urdf.replace('tool_physical_robotiq_2f85', 'robotiq_base_link')

# Rename joints to match MuJoCo joint states
joints = [
    'right_driver_joint',
    'right_coupler_joint',
    'right_spring_link_joint',
    'right_follower_joint',
    'left_driver_joint',
    'left_coupler_joint',
    'left_spring_link_joint',
    'left_follower_joint'
]

for j in joints:
    urdf = urdf.replace(f'name="{j}"', f'name="act_robotiq_2f85_{j}"')

# Remove the visual block for the missing franka adapter
urdf = re.sub(r'<visual>\s*<origin[^>]*>\s*<geometry><mesh filename="[^"]*franka_adapter_male\.stl"[^>]*></geometry>\s*</visual>', '', urdf)

# Add scale to all STLs so they are 1000x smaller (mm to m)
urdf = urdf.replace('.stl"', '.stl" scale="0.001 0.001 0.001"')


# Add material to all visual tags so they are not white
urdf = urdf.replace('</geometry>', '</geometry>\n    <material name="dark_gray"><color rgba="0.2 0.2 0.2 1.0"/></material>')

# Wrap in robot tag
final_urdf = f'''<?xml version="1.0" encoding="utf-8"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="standalone_robotiq_2f85">
  <link name="robotiq_base_link"/>
  <material name="dark_gray">
    <color rgba="0.2 0.2 0.2 1.0"/>
  </material>
{urdf}
</robot>
'''

with open(output_file, 'w') as f:
    f.write(final_urdf)

print("Successfully generated standalone_robotiq_2f85.urdf.xacro!")
