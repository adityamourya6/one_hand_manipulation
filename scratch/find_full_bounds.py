import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')

min_x, max_x = np.min(mesh.vertices[:, 0]), np.max(mesh.vertices[:, 0])
min_y, max_y = np.min(mesh.vertices[:, 1]), np.max(mesh.vertices[:, 1])
min_z, max_z = np.min(mesh.vertices[:, 2]), np.max(mesh.vertices[:, 2])

print(f"Full Mesh X bounds: {min_x} to {max_x}, Center: {(min_x + max_x) / 2}")
print(f"Full Mesh Y bounds: {min_y} to {max_y}, Center: {(min_y + max_y) / 2}")
print(f"Full Mesh Z bounds: {min_z} to {max_z}, Center: {(min_z + max_z) / 2}")
