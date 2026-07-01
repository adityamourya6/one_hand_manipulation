import trimesh
import numpy as np
import glob

for obj_file in glob.glob('/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_*.obj'):
    mesh = trimesh.load(obj_file)
    vertices = mesh.vertices
    span_x = np.max(vertices[:,0]) - np.min(vertices[:,0])
    span_y = np.max(vertices[:,1]) - np.min(vertices[:,1])
    span_z = np.max(vertices[:,2]) - np.min(vertices[:,2])
    print(f"{obj_file.split('/')[-1]}: span X: {span_x:.4f}, span Y: {span_y:.4f}, span Z: {span_z:.4f}")
