import mujoco
model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/scratch/test_hand_only.xml')
print("Body 1 quat:", model.body_quat[1])
print("Geom 0 quat:", model.geom_quat[0])
print("Geom 0 type:", model.geom_type[0])
