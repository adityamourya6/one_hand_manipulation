import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# Let's print the bounding box at every Z level from -0.095 to -0.01
z_levels = np.arange(-0.095, -0.01, 0.01)

print(f"{'Z':<10} | {'X_min':<10} {'X_max':<10} {'X_center':<10} | {'Y_min':<10} {'Y_max':<10} {'Y_center':<10}")
print("-" * 80)
for z in z_levels:
    verts = mesh.vertices[(mesh.vertices[:, 2] > z - 0.005) & (mesh.vertices[:, 2] < z + 0.005)]
    if len(verts) > 0:
        min_x, max_x = np.min(verts[:, 0]), np.max(verts[:, 0])
        min_y, max_y = np.min(verts[:, 1]), np.max(verts[:, 1])
        print(f"{z:<10.3f} | {min_x:<10.3f} {max_x:<10.3f} {(min_x+max_x)/2:<10.3f} | {min_y:<10.3f} {max_y:<10.3f} {(min_y+max_y)/2:<10.3f}")
    else:
        print(f"{z:<10.3f} | Empty")
