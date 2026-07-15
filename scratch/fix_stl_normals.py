import os
import trimesh

mesh_dir = "src/one_hand_interface/urdf/external_tools/robotiq_2f85/assets"

for filename in os.listdir(mesh_dir):
    if filename.endswith(".stl"):
        filepath = os.path.join(mesh_dir, filename)
        try:
            mesh = trimesh.load(filepath)
            if not mesh.is_winding_consistent:
                print(f"Fixing normals for {filename}...")
                mesh.fix_normals()
                mesh.export(filepath)
                print(f"Saved {filename}!")
            else:
                print(f"{filename} is already consistent.")
        except Exception as e:
            print(f"Failed to process {filename}: {e}")
