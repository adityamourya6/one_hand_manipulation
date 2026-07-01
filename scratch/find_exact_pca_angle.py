import trimesh
import numpy as np

mesh = trimesh.load('/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_3.obj')
vertices = mesh.vertices[:, :2]

# Center the data
centered = vertices - np.mean(vertices, axis=0)

# Compute covariance matrix
cov = np.cov(centered.T)

# Eigenvalues and eigenvectors
eigenvalues, eigenvectors = np.linalg.eigh(cov)

# Sort eigenvectors by eigenvalues in descending order
idx = np.argsort(eigenvalues)[::-1]
eigenvectors = eigenvectors[:,idx]

long_axis = eigenvectors[:,0]

angle_rad = np.arctan2(long_axis[1], long_axis[0])
angle_deg = np.degrees(angle_rad)

tilt = angle_deg - 90
if tilt < -90:
    tilt += 180
elif tilt > 90:
    tilt -= 180

print(f"Exact mathematical tilt from perfect Y-axis alignment: {tilt:.4f} degrees")
