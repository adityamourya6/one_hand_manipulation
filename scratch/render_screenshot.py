import mujoco
import numpy as np
from PIL import Image

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/scratch/lightweight_test.xml')
data = mujoco.MjData(model)
mujoco.mj_step(model, data)

cam = mujoco.MjvCamera()
mujoco.mjv_defaultCamera(cam)
cam.distance = 2.0
cam.azimuth = 90
cam.elevation = -20
cam.lookat[:] = [1.0, 0, 0]

opt = mujoco.MjvOption()
mujoco.mjv_defaultOption(opt)

renderer = mujoco.Renderer(model, 600, 800)
renderer.update_scene(data, cam, opt)
pixels = renderer.render()

img = Image.fromarray(pixels)
img.save('/home/mourya/one_hand_ws/scratch/screenshot.png')
print("Screenshot saved to scratch/screenshot.png")
