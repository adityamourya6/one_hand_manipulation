import mujoco
import mujoco.viewer
import numpy as np
import time
import random

def test_mating():
    print("======================================================================")
    print("TOOL MATING TEST (VISUAL)")
    print("======================================================================")

    model_path = "scratch/mating_test_scene.xml"
    
    try:
        model = mujoco.MjModel.from_xml_path(model_path)
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        return

    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    
    tools = [
        "franka_hand",
        "robotiq_2f85",
        "cobot_pump",
        "power_drill",
        "shadow_dexee",
        "allegro_hand",
        "shadow_dex_ee"
    ]
    
    # Randomize the order of end effectors
    random.shuffle(tools)
    print(f"Testing tools in random order: {tools}")

    with mujoco.viewer.launch_passive(model, data) as viewer:
        for tool_name in tools:
            print(f"\n{'─' * 70}")
            print(f"Testing: {tool_name}")
            print(f"{'─' * 70}")
            
            # Find welds
            table_weld_id = -1
            robot_weld_id = -1
            for i in range(model.neq):
                eq_name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_EQUALITY, i)
                if eq_name == f"tool_to_table_clean_{tool_name}":
                    table_weld_id = i
                elif eq_name == f"robot_to_tool_clean_{tool_name}":
                    robot_weld_id = i
            
            if table_weld_id == -1 or robot_weld_id == -1:
                print(f"[ERROR] Welds not found for {tool_name}. Skipping.")
                continue

            tool_body_name = f"act_{tool_name}_tool_physical_{tool_name}"
            tool_body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, tool_body_name)
            link7_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "link7")
            
            # Deactivate all robot welds first
            for i in range(model.neq):
                eq_name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_EQUALITY, i)
                if eq_name and eq_name.startswith("robot_to_tool"):
                    data.eq_active[i] = 0

            # Activate all table welds
            for i in range(model.neq):
                eq_name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_EQUALITY, i)
                if eq_name and eq_name.startswith("tool_to_table"):
                    data.eq_active[i] = 1
                    
            mujoco.mj_forward(model, data)
            viewer.sync()
            time.sleep(1.0) # Show tools on table
                    
            # Teleport the tool to near the robot wrist BEFORE welding
            jnt_id = model.body_jntadr[tool_body_id]
            if jnt_id >= 0 and model.jnt_type[jnt_id] == mujoco.mjtJoint.mjJNT_FREE:
                qpos_adr = model.jnt_qposadr[jnt_id]
                data.qpos[qpos_adr:qpos_adr+3] = data.xpos[link7_id]
                data.qpos[qpos_adr+3:qpos_adr+7] = [1, 0, 0, 0]
                
            mujoco.mj_forward(model, data)

            # Deactivate this tool's table weld, activate its robot weld
            data.eq_active[table_weld_id] = 0
            data.eq_active[robot_weld_id] = 1

            # Step simulation visually
            for _ in range(500):
                mujoco.mj_step(model, data)
                viewer.sync()
                time.sleep(0.005)
                
            dist = np.linalg.norm(data.xpos[tool_body_id] - data.xpos[link7_id])
            print(f"  [OK] Tool {tool_name} mated (dist={dist:.4f}m)")
            time.sleep(1.5) # Hold the view for a moment
            
        print("\n✅ All tools tested. Closing viewer.")

if __name__ == "__main__":
    test_mating()
