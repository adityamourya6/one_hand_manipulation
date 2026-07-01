import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# We want to find the X-bounds of the visual rectangle at the top of the hand
# Let's get vertices near the top
top_verts = mesh.vertices[mesh.vertices[:, 2] < -0.08]

x_coords = top_verts[:, 0]
# Use percentiles to ignore outliers (the pointy protrusion)
min_x_dense = np.percentile(x_coords, 5)  # 5th percentile
max_x_dense = np.percentile(x_coords, 95) # 95th percentile

print(f"Visual Rectangle X bounds (dense): {min_x_dense} to {max_x_dense}")
print(f"Visual Rectangle X center: {(min_x_dense + max_x_dense) / 2}")

# Let's also do it for Y just in case
y_coords = top_verts[:, 1]
min_y_dense = np.percentile(y_coords, 5)
max_y_dense = np.percentile(y_coords, 95)

print(f"Visual Rectangle Y bounds (dense): {min_y_dense} to {max_y_dense}")
print(f"Visual Rectangle Y center: {(min_y_dense + max_y_dense) / 2}")
