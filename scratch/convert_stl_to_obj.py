import os
import trimesh

mesh_dir = "src/one_hand_interface/urdf/external_tools/robotiq_2f85/assets"

for filename in os.listdir(mesh_dir):
    if filename.endswith(".stl"):
        filepath = os.path.join(mesh_dir, filename)
        obj_filename = filename.replace(".stl", ".obj")
        obj_filepath = os.path.join(mesh_dir, obj_filename)
        try:
            print(f"Converting {filename} to {obj_filename}...")
            mesh = trimesh.load(filepath)
            # fix normals just in case
            mesh.fix_normals()
            mesh.export(obj_filepath)
            print(f"Saved {obj_filename}!")
        except Exception as e:
            print(f"Failed to convert {filename}: {e}")
