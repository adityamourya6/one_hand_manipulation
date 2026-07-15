import mujoco
import numpy as np

model_path = "kitchen_scene.xml"
model = mujoco.MjModel.from_xml_path(model_path)
data = mujoco.MjData(model)

# Step for 1 second to let springref settle
for _ in range(1000):
    mujoco.mj_step(model, data)

joints_to_check = [
    "act_robotiq_2f85_right_driver_joint",
    "act_robotiq_2f85_left_driver_joint",
    "act_robotiq_2f85_right_follower_joint",
    "act_robotiq_2f85_left_follower_joint",
    "act_robotiq_2f85_right_spring_link_joint",
    "act_robotiq_2f85_left_spring_link_joint",
    "act_robotiq_2f85_right_coupler_joint",
    "act_robotiq_2f85_left_coupler_joint"
]

print("Resting Joint Angles:")
for j_name in joints_to_check:
    try:
        jnt_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, j_name)
        qpos_adr = model.jnt_qposadr[jnt_id]
        print(f"'{j_name}': {data.qpos[qpos_adr]:.6f},")
    except Exception as e:
        print(f"Failed for {j_name}: {e}")
