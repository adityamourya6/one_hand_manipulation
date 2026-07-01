import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# We want to see the Y-Z profile to understand which side has a cutout
# We will project the vertices onto the Y-Z plane

# Discretize Y into 20 bins, Z into 20 bins
y_bins = np.linspace(-0.045, 0.045, 40)
z_bins = np.linspace(-0.095, -0.04, 20)

grid = np.zeros((len(z_bins)-1, len(y_bins)-1))

for i in range(len(z_bins)-1):
    for j in range(len(y_bins)-1):
        # Count vertices in this bin
        mask = (mesh.vertices[:, 1] >= y_bins[j]) & (mesh.vertices[:, 1] < y_bins[j+1]) & \
               (mesh.vertices[:, 2] >= z_bins[i]) & (mesh.vertices[:, 2] < z_bins[i+1])
        if np.sum(mask) > 0:
            grid[i, j] = 1

# Print ASCII
print("Y ->")
for i in range(len(z_bins)-1):
    row = ""
    for j in range(len(y_bins)-1):
        row += "#" if grid[len(z_bins)-2-i, j] else "."
    print(row)
