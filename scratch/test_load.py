import mujoco

print("Loading model...")
try:
    model = mujoco.MjModel.from_xml_path('src/one_hand_interface/config/kitchen_scene.xml')
    print("Model loaded successfully!")
except Exception as e:
    print(f"Failed to load: {e}")
