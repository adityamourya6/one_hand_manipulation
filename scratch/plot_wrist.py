import trimesh
import numpy as np
import matplotlib.pyplot as plt

mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')
bottom_verts = mesh.vertices[mesh.vertices[:, 2] < -0.094]

plt.figure(figsize=(6,6))
plt.scatter(bottom_verts[:, 0], bottom_verts[:, 1], s=1)
plt.title("Bottom Face of Allegro Base Link")
plt.xlabel("X")
plt.ylabel("Y")
plt.axis('equal')
plt.grid(True)

# The user wants the cylinder center where the diagonals of this rectangle meet.
min_x, max_x = np.min(bottom_verts[:, 0]), np.max(bottom_verts[:, 0])
min_y, max_y = np.min(bottom_verts[:, 1]), np.max(bottom_verts[:, 1])
center_x = (min_x + max_x) / 2.0
center_y = (min_y + max_y) / 2.0

plt.plot(center_x, center_y, 'ro', label="Geometric Center (diagonals)")
plt.plot(0, 0, 'go', label="Origin (0,0)")

plt.legend()
plt.savefig('scratch/wrist_center_plot.png')
print(f"Geometric Center: X={center_x}, Y={center_y}")
