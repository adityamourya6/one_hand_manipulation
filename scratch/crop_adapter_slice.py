import trimesh

# Load the visual meshes of the Franka hand
mesh_paths = [
    '/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_0.obj',
    '/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_1.obj',
    '/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_2.obj',
    '/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_3.obj',
    '/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_4.obj'
]

meshes = [trimesh.load(p) for p in mesh_paths]
combined_mesh = trimesh.util.concatenate(meshes)

# Slice using planes to form a 8x8cm bounding box (radius 4cm)
try:
    print("Original vertex count:", len(combined_mesh.vertices))
    m = combined_mesh
    m = trimesh.intersections.slice_mesh_plane(m, plane_origin=[0.038, 0, 0], plane_normal=[-1, 0, 0])
    m = trimesh.intersections.slice_mesh_plane(m, plane_origin=[-0.038, 0, 0], plane_normal=[1, 0, 0])
    m = trimesh.intersections.slice_mesh_plane(m, plane_origin=[0, 0.038, 0], plane_normal=[0, -1, 0])
    m = trimesh.intersections.slice_mesh_plane(m, plane_origin=[0, -0.038, 0], plane_normal=[0, 1, 0])
    
    # Also flatten the bottom (where it connects to the tool) so it's a thin plate
    # We keep the top (Z > 0) intact, but cut off the bottom portion.
    # The male connection (facing UP to the arm) is at Z=0. But wait, in hand.xml, the origin is the attachment point.
    # We want to keep Z from -0.01 to +0.02 (or whatever contains the slots).
    # Wait, earlier I found hand_0 Z goes from -0.05 to +0.09.
    # Let's not slice Z yet, let's just save the X/Y cropped version to see if it worked.
    
    print("Cropped vertex count:", len(m.vertices))
    
    out_path = '/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_male.obj'
    m.export(out_path)
    print(f"Successfully exported sliced mesh to {out_path}")
except Exception as e:
    print(f"Slicing failed: {e}")
