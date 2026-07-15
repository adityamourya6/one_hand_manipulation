import re

urdf_file = '/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/standalone_robotiq_2f85.urdf.xacro'

with open(urdf_file, 'r') as f:
    content = f.read()

# Define the names that need prefixing (from the gripper's internal components)
names_to_prefix = [
    'robotiq_2f85_custom_adapter',
    'robotiq_tool_connector',
    'base', # wait, I renamed it to robotiq_inner_base
    'robotiq_inner_base',
    'right_driver', 'right_driver_joint',
    'right_coupler', 'right_coupler_joint',
    'right_spring_link', 'right_spring_link_joint',
    'right_follower', 'right_follower_joint',
    'right_pad', 'right_follower_to_right_pad',
    'right_silicone_pad', 'right_pad_to_right_silicone_pad',
    'left_driver', 'left_driver_joint',
    'left_coupler', 'left_coupler_joint',
    'left_spring_link', 'left_spring_link_joint',
    'left_follower', 'left_follower_joint',
    'left_pad', 'left_follower_to_left_pad',
    'left_silicone_pad', 'left_pad_to_left_silicone_pad',
    'robotiq_base_link_to_robotiq_2f85_custom_adapter',
    'robotiq_base_link_to_robotiq_tool_connector',
    'robotiq_tool_connector_to_base'
]

prefix = "act_robotiq_2f85_"

for name in names_to_prefix:
    # Rename in name="..."
    content = re.sub(rf'name="{name}"', f'name="{prefix}{name}"', content)
    # Rename in link="..."
    content = re.sub(rf'link="{name}"', f'link="{prefix}{name}"', content)
    # Rename in parent="..." and child="..."
    content = re.sub(rf'parent link="{name}"', f'parent link="{prefix}{name}"', content)
    content = re.sub(rf'child link="{name}"', f'child link="{prefix}{name}"', content)
    # Note: wait! What if robotiq_inner_base was actually used in child link="robotiq_inner_base"?
    # Yes, it will be prefixed.

with open(urdf_file, 'w') as f:
    f.write(content)
print("Prefixed URDF links and joints.")
