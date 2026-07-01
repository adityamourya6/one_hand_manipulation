import mujoco
import mujoco_viewer

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/scratch/lightweight_test.xml')
data = mujoco.MjData(model)
viewer = mujoco_viewer.MujocoViewer(model, data)

while viewer.is_alive:
    mujoco.mj_step(model, data)
    viewer.render()

viewer.close()
