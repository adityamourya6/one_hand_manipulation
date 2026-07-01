import mujoco
try:
    m = mujoco.MjModel.from_xml_path("/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml")
    with open("scratch/success.txt", "w") as f:
        f.write("Success")
except Exception as e:
    with open("scratch/success.txt", "w") as f:
        f.write("Error: " + str(e))
