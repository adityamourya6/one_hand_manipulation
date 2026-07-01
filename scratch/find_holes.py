import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# The screw holes are likely circles on the bottom face (Z = -0.095)
# Let's find all edges or internal loops on the bottom face
bottom_verts = mesh.vertices[mesh.vertices[:, 2] < -0.094]
print(f"Bottom face X range: {np.min(bottom_verts[:, 0])} to {np.max(bottom_verts[:, 0])}")
print(f"Bottom face Y range: {np.min(bottom_verts[:, 1])} to {np.max(bottom_verts[:, 1])}")

# Let's try to just render a top-down view of the bottom face using matplotlib to visually see where the holes are,
# or we can compute the center of mass of the bottom face vertices.
# The screw holes will have higher vertex density.
center_x = np.mean(bottom_verts[:, 0])
center_y = np.mean(bottom_verts[:, 1])
print(f"Mean vertex position on bottom face: ({center_x}, {center_y})")
