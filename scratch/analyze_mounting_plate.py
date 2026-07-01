import trimesh
import numpy as np

# Load the mesh (in meters, since we apply scale="0.001" in MuJoCo, we'll scale it here too)
mesh = trimesh.load('src/mujoco_menagerie/shadow_hand/assets/mounting_plate.obj')
mesh.apply_scale(0.001)

print(f"Bounds (meters): {mesh.bounds}")

# The user is looking at the bottom of the plate.
# Let's find all unique Z heights in the vertices to identify the flat faces.
z_vals = np.round(mesh.vertices[:, 2], decimals=5)
unique_z, counts = np.unique(z_vals, return_counts=True)

print("\nSignificant Z-planes (flat faces):")
for z, count in zip(unique_z, counts):
    if count > 10:  # Only care about planes with many vertices
        print(f"Z = {z:8.5f} m | {count} vertices")

# For the lowest Z planes, find their max radius from origin (X=0, Y=0)
print("\nRadius of lowest Z-planes:")
for z in unique_z[:5]:
    if counts[np.where(unique_z == z)[0][0]] > 10:
        verts = mesh.vertices[z_vals == z]
        radii = np.linalg.norm(verts[:, :2], axis=1)
        print(f"Z = {z:8.5f} m | Max radius = {np.max(radii):8.5f} m")
