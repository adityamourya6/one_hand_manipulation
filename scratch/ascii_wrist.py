import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# Find all vertices on the bottom flat face
flat_verts = mesh.vertices[mesh.vertices[:, 2] < -0.0945]

# Create a 2D histogram (image) of the vertices to see the shape
x = flat_verts[:, 0]
y = flat_verts[:, 1]

# Create a 40x40 grid
bins = 40
hist, xedges, yedges = np.histogram2d(x, y, bins=bins)

# Print as ASCII art
print("X direction ->")
print("Y")
print("|")
print("v")
for j in range(bins):
    row = ""
    for i in range(bins):
        if hist[i, j] > 0:
            row += "#"
        else:
            row += "."
    print(row)

# Let's find the dense block by finding the min/max X of the dense area
x_hist, _ = np.histogram(x, bins=40)
if len(x_dense_indices) > 0:
    dense_min_x = xedges[x_dense_indices[0]]
    dense_max_x = xedges[x_dense_indices[-1] + 1]
    print(f"Dense X bounds: {dense_min_x} to {dense_max_x}")
    print(f"Midpoint of dense X bounds: {(dense_min_x + dense_max_x) / 2}")
else:
    print("No dense region found!")
