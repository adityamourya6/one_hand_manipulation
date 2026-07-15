import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# Find all vertices on the bottom flat face
flat_verts = mesh.vertices[mesh.vertices[:, 2] < -0.0945]

# The flat face might not be the full bounding box.
# Let's find the corners of this flat face.
# A flat rectangle will have straight edges. Let's find the min/max X and Y of JUST the flat face vertices.
min_x = np.min(flat_verts[:, 0])
max_x = np.max(flat_verts[:, 0])
min_y = np.min(flat_verts[:, 1])
max_y = np.max(flat_verts[:, 1])

print(f"Flat Face X bounds: {min_x} to {max_x}")
print(f"Flat Face Y bounds: {min_y} to {max_y}")

center_x = (min_x + max_x) / 2.0
center_y = (min_y + max_y) / 2.0
print(f"Flat Face Geometric Center: X={center_x}, Y={center_y}")
