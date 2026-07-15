import mujoco
import mujoco.viewer
import time

model = mujoco.MjModel.from_xml_path("scratch/view_franka_hand.xml")
data = mujoco.MjData(model)

print("Starting viewer. Close the window to exit.")
with mujoco.viewer.launch_passive(model, data) as viewer:
    # Set the camera to look at the tool
    viewer.cam.lookat[:] = [3.0, 2.3, 0.15]
    viewer.cam.distance = 0.5
    viewer.cam.azimuth = 90
    viewer.cam.elevation = -20
    
    while viewer.is_running():
        mujoco.mj_step(model, data)
        viewer.sync()
        time.sleep(0.01)
