import trimesh
import numpy as np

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

# Create a cylinder to act as our "cookie cutter". 
# The Franka flange has a diameter of around 8cm (radius 0.04m).
# We want to keep everything within this radius, and cut off the bulky sides.
# The cylinder needs to cover the entire Z range of the hand base.
z_min, z_max = combined_mesh.bounds[0][2], combined_mesh.bounds[1][2]
height = z_max - z_min + 0.1 # Add some padding

cylinder = trimesh.creation.cylinder(radius=0.038, height=height)
# Position the cylinder at the origin, but shifted in Z to cover the mesh
cylinder.apply_translation([0, 0, (z_min + z_max) / 2])

# Perform the boolean intersection! 
# This keeps ONLY the parts of the hand base that are INSIDE the cylinder.
try:
    cropped_mesh = trimesh.boolean.intersection([combined_mesh, cylinder], engine='manifold')
    
    # We also need to slice the top and bottom flat.
    # The male connection (facing UP to the arm) is at Z=0.
    # The bottom (facing DOWN to the tool) should be flattened at Z=0.02 (or similar) to make it a thin puck.
    # Actually, let's just leave it as a puck from z_min to z_max, and the user can sink it into the tool.
    
    out_path = '/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_male.obj'
    cropped_mesh.export(out_path)
    print(f"Successfully exported cropped mesh to {out_path}")
except Exception as e:
    print(f"Boolean intersection failed: {e}")
