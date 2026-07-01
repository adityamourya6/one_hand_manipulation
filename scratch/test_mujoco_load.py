import mujoco
try:
    model = mujoco.MjModel.from_xml_path("install/one_hand_interface/share/one_hand_interface/config/kitchen_scene.xml")
    print("Success!")
except Exception as e:
    print(f"Failed to load: {e}")
