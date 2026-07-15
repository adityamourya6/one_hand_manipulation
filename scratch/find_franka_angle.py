import trimesh
import numpy as np

mesh = trimesh.load('/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_0.obj')
vertices = mesh.vertices

# Find the bounding box in XY plane
min_x, max_x = np.min(vertices[:,0]), np.max(vertices[:,0])
min_y, max_y = np.min(vertices[:,1]), np.max(vertices[:,1])

print(f"X bounds: {min_x:.4f} to {max_x:.4f} (span: {max_x-min_x:.4f})")
print(f"Y bounds: {min_y:.4f} to {max_y:.4f} (span: {max_y-min_y:.4f})")

# If it is diagonal, the bounding box will be much larger than the true width/length.
# Let's test rotations from 0 to 90 degrees and find the one that minimizes the bounding box area!
min_area = float('inf')
best_angle = 0

for angle_deg in np.arange(-90, 90, 0.1):
    angle_rad = np.radians(angle_deg)
    c, s = np.cos(angle_rad), np.sin(angle_rad)
    rot_matrix = np.array([[c, -s], [s, c]])
    
    rotated_xy = np.dot(vertices[:,:2], rot_matrix.T)
    span_x = np.max(rotated_xy[:,0]) - np.min(rotated_xy[:,0])
    span_y = np.max(rotated_xy[:,1]) - np.min(rotated_xy[:,1])
    area = span_x * span_y
    
    if area < min_area:
        min_area = area
        best_angle = angle_deg

print(f"Best rotation to square the mesh: {best_angle:.2f} degrees")
