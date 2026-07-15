import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
vertices = mesh.vertices

# Find the vertices at the bottom of the wrist (min Z)
min_z = np.min(vertices[:, 2])
# Allow a small tolerance
wrist_verts = vertices[vertices[:, 2] < min_z + 0.005]

min_x = np.min(wrist_verts[:, 0])
max_x = np.max(wrist_verts[:, 0])
min_y = np.min(wrist_verts[:, 1])
max_y = np.max(wrist_verts[:, 1])

print(f"Wrist bottom Z: {min_z}")
print(f"Wrist X range: {min_x} to {max_x}, Center: {(min_x + max_x) / 2}")
print(f"Wrist Y range: {min_y} to {max_y}, Center: {(min_y + max_y) / 2}")
