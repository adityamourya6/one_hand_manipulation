import trimesh
import numpy as np

def get_mesh_tilt(file_path):
    try:
        mesh = trimesh.load(file_path, force='mesh')
        if isinstance(mesh, trimesh.Scene):
            meshes = [m for m in mesh.geometry.values() if isinstance(m, trimesh.Trimesh)]
            if not meshes: return "No Trimesh found"
            mesh = max(meshes, key=lambda m: len(m.vertices))
            
        vertices = mesh.vertices[:, :2]
        centered = vertices - np.mean(vertices, axis=0)
        cov = np.cov(centered.T)
        eigenvalues, eigenvectors = np.linalg.eigh(cov)
        idx = np.argsort(eigenvalues)[::-1]
        eigenvectors = eigenvectors[:,idx]
        long_axis = eigenvectors[:,0]
        
        angle_rad = np.arctan2(long_axis[1], long_axis[0])
        angle_deg = np.degrees(angle_rad)
        
        tilt = angle_deg % 90
        if tilt > 45:
            tilt -= 90
            
        return f"{tilt:.4f} degrees"
    except Exception as e:
        return f"Error: {e}"

print("Analyzing meshes...")
print("Franka: " + get_mesh_tilt('/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_3.obj'))
print("Robotiq: " + get_mesh_tilt('/home/mourya/one_hand_ws/src/mujoco_menagerie/robotiq_2f85/assets/base_mount.stl'))
print("Shadow: " + get_mesh_tilt('/home/mourya/one_hand_ws/src/mujoco_menagerie/shadow_hand/assets/forearm_0.obj'))
print("Allegro: " + get_mesh_tilt('/home/mourya/one_hand_ws/src/mujoco_menagerie/allegro_hand_right/assets/base_link.obj'))
