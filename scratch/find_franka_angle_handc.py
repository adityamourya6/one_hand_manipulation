import trimesh
import numpy as np

mesh = trimesh.load('/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand.stl')
vertices = mesh.vertices
span_x = np.max(vertices[:,0]) - np.min(vertices[:,0])
span_y = np.max(vertices[:,1]) - np.min(vertices[:,1])
span_z = np.max(vertices[:,2]) - np.min(vertices[:,2])
print(f"hand.stl: span X: {span_x:.4f}, span Y: {span_y:.4f}, span Z: {span_z:.4f}")
