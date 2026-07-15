import mujoco
import numpy as np
import cv2

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/scratch/lightweight_test.xml')
data = mujoco.MjData(model)
mujoco.mj_step(model, data)

renderer = mujoco.Renderer(model, 480, 640)
camera = mujoco.MjvCamera()
camera.lookat[:] = [0, 0, 0]
camera.distance = 0.3
camera.azimuth = 0
camera.elevation = -90

renderer.update_scene(data, camera)
img = renderer.render()
cv2.imwrite('/home/mourya/one_hand_ws/scratch/topdown_spools.png', cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
