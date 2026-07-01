import trimesh
import numpy as np

mesh1 = trimesh.load('src/mujoco_menagerie/shadow_dexee/assets/Asm-MRH-HB1-Visual,00-Plastic.stl')
mesh2 = trimesh.load('src/mujoco_menagerie/shadow_dexee/assets/Asm-MRH-HB1-Visual,00-Puck.stl')

def print_profile(name, mesh):
    verts = mesh.vertices
    radii = np.linalg.norm(verts[:, :2], axis=1)
    z_vals = verts[:, 2]
    unique_z = np.unique(np.round(z_vals, 4))
    print(f"\nZ profile of {name} (bottom to top, first 10 planes):")
    for z in unique_z[:10]:
        mask = np.abs(z_vals - z) < 1e-4
        if np.sum(mask) > 0:
            r_min = np.min(radii[mask])
            r_max = np.max(radii[mask])
            print(f"Z = {z*1000:6.2f} mm | R_min = {r_min*1000:6.2f} mm | R_max = {r_max*1000:6.2f} mm | count = {np.sum(mask)}")

print_profile('Base', mesh1)
print_profile('Puck', mesh2)
