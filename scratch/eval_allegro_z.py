import mujoco
import numpy as np

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml')
data = mujoco.MjData(model)

joint_names = [f'fer_joint{i}' for i in range(1, 8)]

def get_z(joints):
    for name, val in zip(joint_names, joints):
        data.joint(name).qpos[0] = val
    mujoco.mj_kinematics(model, data)
    link7_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, 'link7')
    return data.xpos[link7_id][2]

allegro_dock = [1.147, -1.629, 2.791, -1.446, 1.400, 2.786, 2.135]
allegro_pre = [1.191, -1.117, 2.763, -1.952, 1.289, 2.789, 2.103]

print(f"allegro_dock Z: {get_z(allegro_dock)}")
print(f"allegro_pre Z: {get_z(allegro_pre)}")
