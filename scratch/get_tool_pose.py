import mujoco
try:
    m = mujoco.MjModel.from_xml_path('src/one_hand_interface/config/kitchen_scene.xml')
    tool_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'tool_physical_franka_hand')
    print("Tool Body ID:", tool_id)
    if tool_id != -1:
        print("Tool Position:", m.body_pos[tool_id])
        print("Tool Quat:", m.body_quat[tool_id])
        
        # We also need to factor in the body's parent positions if it's a tree.
        # But wait, mujoco forward kinematics gives global pose.
        d = mujoco.MjData(m)
        mujoco.mj_forward(m, d)
        print("Global Tool Position (xpos):", d.xpos[tool_id])
        print("Global Tool Quat (xquat):", d.xquat[tool_id])
        
except Exception as e:
    print("Error:", e)
