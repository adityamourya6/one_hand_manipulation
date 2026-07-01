# One Hand Manipulation - Project Handoff

## 🎯 What We Are Doing
We are implementing a **Dynamic Tool Swap Choreography** for a robotic arm (Franka) using MuJoCo and ROS 2 Control. The goal is to perform a visually stunning and physically stable tool swap using a **dual-model visual trick**:
- **Spooled Tools** (`final_spooled_tools/`): These have visual cables hanging down and stay on the rack as visual props.
- **Clean Tools** (`active_tools/`): These are completely clean (no cables) and are what the robot actually attaches to its wrist to perform tasks.

The swap relies on a hidden table placed behind the kitchen (`x=2, y=2`). When the robot docks into the rack:
1. We use the custom `weld_plugin`'s teleportation logic to hide the spooled tool (by welding it to the hidden table) and extract the clean tool (by welding it from the hidden table to the robot's wrist).
2. When returning a tool, we do the reverse exchange.

---

## 📍 Where We Left Off & What Was Done So Far
1. **Simulation Tuning**: Removed a rogue `<headlight>` tag from the `shadow_dexee.xml` (3-finger version) configurations that was causing global bloom/saturation issues. Logged this in `docs/mujoco_crash_postmortem.md`.
2. **`kitchen_scene.xml` Updated**: Added the `hidden_table` body to `src/one_hand_interface/config/kitchen_scene.xml`. We included both the `final_spooled_tools` and `active_tools` for `franka_hand` and `robotiq_2f85`. We also completely rewrote the `<equality>` weld constraints to support the visual exchange trick (`hide_spooled`, `hide_clean`, `robot_to_tool`, etc.).
3. **Python Choreography Updated**: Completely rewrote `scratch/run_full_sequence.py` to perform the full sequence using the dual-model swap logic for both the `franka_hand` and the `robotiq_2f85`.
4. **The XML Load Error (Current Blocker)**: After building the workspace and restarting the simulation, `controller_manager` crashed with the following error:
   ```
   [ros2_control_node-2] XML Error: Error: repeated name 'franka_adapter_male' in mesh
   ```
   **Cause**: We included both the `active_tools` and `final_spooled_tools` versions of `franka_hand.xml` in `kitchen_scene.xml`. The mesh `franka_adapter_male` is already defined globally in `adapter_assets.xml`, but `final_spooled_tools/franka_hand.xml` explicitly defines it *again* in its `<asset>` section:
   `<mesh name="franka_adapter_male" file="..."/>`
   Because both files are loaded, MuJoCo throws a duplicate mesh error and crashes. I was attempting to remove this redundant mesh definition when the system restarted/timed out.

---

## 📂 Required Files & Documentation
- **Main Scene Config**: `src/one_hand_interface/config/kitchen_scene.xml`
- **Spooled Tools**: `src/one_hand_interface/config/tools/final_spooled_tools/`
- **Clean Active Tools**: `src/one_hand_interface/config/tools/active_tools/`
- **Choreography Script**: `scratch/run_full_sequence.py`

### 📝 The Agent "Brain" Markdown Files (Critical Context)
These `.md` files track our phase plan, tasks, and implementation strategy. **Always review these when continuing work:**
1. **`implementation_plan.md`**: Contains the full architectural strategy and logic for the dual-model swap trick. **Read this to understand the "Why" and "How" of the current implementation.**
2. **`task.md`**: Our living checklist. It tracks exactly what step of the implementation plan we are on. Currently, steps 1 & 2 are complete, and we are on step 3 (Execution & Verification). Update this as you progress.
3. **`walkthrough.md`**: Used at the very end of a phase to summarize changes and prove functionality (usually with screenshots/videos).
4. **`mujoco_crash_postmortem.md`**: Located in `src/one_hand_interface/docs/`. This is our knowledge base for obscure MuJoCo bugs we've already fixed (like the `controller_manager` tendon segfault, or the headlight bloom issue). Check this before debugging new crashes.

---

## 🚀 Immediate Next Steps (How to Continue)
1. **Fix the XML Crash**: Use `replace_file_content` on `src/one_hand_interface/config/tools/final_spooled_tools/franka_hand.xml`. Remove or comment out line 45: 
   `<mesh name="franka_adapter_male" file="/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_male_final.obj"/>` 
   (The mesh is already provided globally by `adapter_assets.xml`). Check `robotiq_2f85.xml` to ensure it doesn't have the same issue.
2. **Rebuild & Relaunch**:
   ```bash
   colcon build --packages-select one_hand_interface
   source install/setup.bash
   ros2 launch one_hand_interface sim.launch.py
   ```
3. **Run Choreography**: In a separate terminal (or as a background task):
   ```bash
   source install/setup.bash
   python3 scratch/run_full_sequence.py
   ```
4. **Verify**: Ensure the robot smoothly navigates to the rack, docks, teleports the spooled tool away and the clean tool to its wrist, performs the mock task, returns it, and then swaps to the Robotiq 2F-85.
5. **Complete Tasks**: Mark tasks 3 & 4 as complete in `task.md` and generate the final `walkthrough.md`.
