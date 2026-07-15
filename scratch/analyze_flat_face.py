import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# Find all vertices on the bottom flat face
flat_verts = mesh.vertices[mesh.vertices[:, 2] < -0.0945]

# Group by X coordinate to see the shape
x_coords = flat_verts[:, 0]
y_coords = flat_verts[:, 1]

print("X stats:")
print(f"Min: {np.min(x_coords):.5f}, Max: {np.max(x_coords):.5f}, Mean: {np.mean(x_coords):.5f}, Median: {np.median(x_coords):.5f}")

print("Y stats:")
print(f"Min: {np.min(y_coords):.5f}, Max: {np.max(y_coords):.5f}, Mean: {np.mean(y_coords):.5f}, Median: {np.median(y_coords):.5f}")

# Let's see if the vertices form a perfect rectangle by checking the corners
min_x, max_x = np.min(x_coords), np.max(x_coords)
min_y, max_y = np.min(y_coords), np.max(y_coords)

# Are there vertices at the corners?
print(f"Number of vertices near min_x ({min_x}): {np.sum(x_coords < min_x + 0.001)}")
print(f"Number of vertices near max_x ({max_x}): {np.sum(x_coords > max_x - 0.001)}")
