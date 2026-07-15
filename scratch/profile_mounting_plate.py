import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/shadow_hand/assets/mounting_plate.obj')
mesh.apply_scale(0.001)

# Sample vertices
verts = mesh.vertices
radii = np.linalg.norm(verts[:, :2], axis=1)
z_vals = verts[:, 2]

# Print unique Z values and their min/max radii
unique_z = np.unique(np.round(z_vals, 5))
print("Z profile of mounting_plate.obj (bottom to top):")
for z in unique_z:
    mask = np.abs(z_vals - z) < 1e-5
    if np.sum(mask) > 0:
        r_min = np.min(radii[mask])
        r_max = np.max(radii[mask])
        print(f"Z = {z*1000:6.2f} mm | R_min = {r_min*1000:6.2f} mm | R_max = {r_max*1000:6.2f} mm | count = {np.sum(mask)}")
