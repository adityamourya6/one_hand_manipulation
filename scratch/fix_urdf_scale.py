import re
import os

urdf_file = "/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/standalone_robotiq_2f85.urdf.xacro"

with open(urdf_file, "r") as f:
    content = f.read()

# Fix adapter path
content = content.replace('robotiq_2f85/assets/franka_adapter_male.stl', 'franka_adapter_male_final.obj')

# Add scale="0.001 0.001 0.001" to all meshes except the adapter (the adapter is already in meters)
def replacer(match):
    mesh_tag = match.group(0)
    if 'franka_adapter_male_final.obj' in mesh_tag:
        return mesh_tag  # Do not scale adapter
    if 'scale=' in mesh_tag:
        return mesh_tag  # Already scaled
    return mesh_tag.replace('/>', ' scale="0.001 0.001 0.001"/>')

content = re.sub(r'<mesh filename=".*?"/>', replacer, content)

with open(urdf_file, "w") as f:
    f.write(content)

print("URDF fixed.")
