import trimesh

mesh = trimesh.load('/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_male_final.obj')
print("Mesh bounds:")
print("Min:", mesh.bounds[0])
print("Max:", mesh.bounds[1])
