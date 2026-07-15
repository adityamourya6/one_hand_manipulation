import mujoco
import numpy as np
from transforms3d.quaternions import qmult

class TeleportChanger:
    def __init__(self, model, data):
        self.model = model
        self.data = data
        self.active_tool = None
        
        # Tools we care about (from mating_instructions.md)
        self.tool_names = [
            "franka_hand",
            "allegro_hand",
            "shadow_dex_ee"
        ]
        
        # Initialize all tools to be hidden and detached
        for t in self.tool_names:
            weld_name = f"{t}_weld"
            if weld_name in [self.model.eq(i).name for i in range(self.model.neq)]:
                weld_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_EQUALITY, weld_name)
                self.data.eq_active[weld_id] = 0
            
            body_name = f"tool_physical_{t}"
            if body_name in [self.model.body(i).name for i in range(self.model.nbody)]:
                joint_name = f"act_{t}_" # wait, freejoints don't have explicit names if not named!
                # If freejoint has no name, we can find it by body id
                body_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, body_name)
                jnt_id = self.model.body_jntadr[body_id]
                qpos_adr = self.model.jnt_qposadr[jnt_id]
                
                # Teleport away
                self.data.qpos[qpos_adr:qpos_adr+3] = [0, 0, -5.0]
                self.data.qpos[qpos_adr+3:qpos_adr+7] = [1, 0, 0, 0]

    def equip_tool(self, new_tool_name):
        if new_tool_name not in self.tool_names:
            print(f"Tool {new_tool_name} not recognized.")
            return

        print(f"--- Teleporting away {self.active_tool} and equipping {new_tool_name} ---")

        # 1. Detach old tool
        if self.active_tool:
            old_weld_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_EQUALITY, f"{self.active_tool}_weld")
            self.data.eq_active[old_weld_id] = 0
            
            old_body_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, f"tool_physical_{self.active_tool}")
            old_jnt_id = self.model.body_jntadr[old_body_id]
            old_qpos_adr = self.model.jnt_qposadr[old_jnt_id]
            
            # Hide old tool
            self.data.qpos[old_qpos_adr:old_qpos_adr+3] = [0, 0, -5.0]
            self.data.qpos[old_qpos_adr+3:old_qpos_adr+7] = [1, 0, 0, 0]

        # 2. Attach new tool
        self.active_tool = new_tool_name
        
        # Get wrist pose (link8)
        wrist_body_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "link8")
        wrist_pos = self.data.xpos[wrist_body_id]
        wrist_quat = self.data.xquat[wrist_body_id]
        
        # New tool
        new_body_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, f"tool_physical_{new_tool_name}")
        new_jnt_id = self.model.body_jntadr[new_body_id]
        new_qpos_adr = self.model.jnt_qposadr[new_jnt_id]
        
        # Teleport new tool to wrist
        self.data.qpos[new_qpos_adr:new_qpos_adr+3] = wrist_pos
        self.data.qpos[new_qpos_adr+3:new_qpos_adr+7] = wrist_quat
        
        # Activate weld
        new_weld_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_EQUALITY, f"{new_tool_name}_weld")
        self.data.eq_active[new_weld_id] = 1

