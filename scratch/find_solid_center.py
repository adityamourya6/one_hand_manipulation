import trimesh
import numpy as np

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
# Take a slice of the mesh at Z = -0.07 to see the solid part, ignoring the top overhang
slice_verts = mesh.vertices[(mesh.vertices[:, 2] > -0.075) & (mesh.vertices[:, 2] < -0.065)]

if len(slice_verts) > 0:
    min_x = np.min(slice_verts[:, 0])
    max_x = np.max(slice_verts[:, 0])
    min_y = np.min(slice_verts[:, 1])
    max_y = np.max(slice_verts[:, 1])
    
    print(f"Solid block X bounds: {min_x} to {max_x}")
    print(f"Solid block X center: {(min_x + max_x) / 2}")
    print(f"Solid block Y bounds: {min_y} to {max_y}")
    print(f"Solid block Y center: {(min_y + max_y) / 2}")
else:
    print("No vertices found in this slice!")
