import mujoco
import numpy as np

def test():
    model = mujoco.MjModel.from_xml_path("scratch/mating_test_scene.xml")
    data = mujoco.MjData(model)

    # Deactivate all table welds, activate robot welds
    for i in range(model.neq):
        eq_name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_EQUALITY, i)
        if eq_name:
            if eq_name.startswith("tool_to_table"):
                data.eq_active[i] = 0
            elif eq_name == "robot_to_tool_clean_franka_hand":
                data.eq_active[i] = 1
            elif eq_name.startswith("robot_to_tool"):
                data.eq_active[i] = 0

    # Teleport the tool to near the robot wrist
    link7_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "link7")
    tool_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "act_franka_hand_tool_physical_franka_hand")
    adapter_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "act_franka_hand_adapter_male_base")
    fingers_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "act_franka_hand_franka_hand_fingers")

    mujoco.mj_forward(model, data)
    link7_pos = data.xpos[link7_id].copy()

    jnt_id = model.body_jntadr[tool_id]
    qpos_adr = model.jnt_qposadr[jnt_id]
    data.qpos[qpos_adr:qpos_adr+3] = link7_pos
    data.qpos[qpos_adr+3:qpos_adr+7] = [1, 0, 0, 0]

    mujoco.mj_forward(model, data)

    for _ in range(50):
        mujoco.mj_step(model, data)

    print(f"link7 Z pos:   {data.xpos[link7_id][2]:.4f}")
    
    # The third column of the rotation matrix (xmat) is the local +Z axis in world coordinates
    adapter_z_axis = data.xmat[adapter_id].reshape(3, 3)[:, 2]
    fingers_z_axis = data.xmat[fingers_id].reshape(3, 3)[:, 2]
    
    print(f"adapter +Z points in world direction: {adapter_z_axis}")
    print(f"fingers +Z points in world direction: {fingers_z_axis}")

    if adapter_z_axis[2] > 0 and fingers_z_axis[2] < 0:
        print("Adapter points UP, Fingers point DOWN. (CORRECT!)")
    else:
        print("INCORRECT ORIENTATION!")

if __name__ == "__main__":
    test()
