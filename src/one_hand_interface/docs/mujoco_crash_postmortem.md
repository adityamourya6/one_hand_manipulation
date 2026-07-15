# MuJoCo Crash Postmortem

## Overview
This document summarizes the root causes behind the repeated `mujoco_ros2_control` segmentation faults (`exit code -11`) experienced when launching the simulation and the steps taken to permanently resolve them.

## Symptoms
When executing `ros2 launch one_hand_interface sim.launch.py`, the `mujoco_node` consistently crashed during initialization. The crash occurred specifically when the `MujocoSystemInterface` hardware plugin attempted to register MuJoCo actuators, resulting in the following fatal log output:
```
[MujocoSystemInterface]: Tendon actuator '<actuator_name>' has no matching joint. Tendon actuators must be named the same as a joint that they will control.
[MujocoSystemInterface]: Failed to register MuJoCo actuators, exiting...
```
This failure cascaded into a segmentation fault inside the `controller_manager` as it failed to initialize the `MujocoSystem` hardware component.

## Root Cause Analysis
The crash was caused by a strict name-matching requirement in the `mujoco_ros2_control` hardware interface regarding **tendon actuators**.

1. **Global Actuator Registration:** When `MujocoSystemInterface` initializes, it iterates over *every single actuator* present in the compiled MuJoCo model, regardless of whether that actuator is exposed via URDF `ros2_control` tags.
2. **Tendon Actuator Logic:** If an actuator operates on a `mjTRN_TENDON` (tendon transmission), the `MujocoSystemInterface` attempts to map it to a "virtual joint" in ROS 2 Control.
3. **The Name Mismatch:** To perform this mapping, the C++ code explicitly queries the MuJoCo model for a **joint** whose name is identical to the **tendon actuator's name**. 
   - *Example from the code:* `int joint_id = mj_name2id(simulation_->model(), mjOBJ_JOINT, act_name);`
4. **The Fault:** Several of our tool XML configurations (`shadow_dex_ee.xml`, `franka_hand.xml`, and `robotiq_2f85.xml`) define actuators that act on tendons. However, the actuators were given arbitrary names (e.g., `franka_actuator8`, `fingers_actuator`, `rh_A_FFJ0`) that **did not match any joint** in the model. 
5. **The Crash:** 3. For any subsequent tool integration, we MUST strictly verify that tendon actuator names map 1:1 with `joint_name`. Any mismatch will cause the C++ plugin to return false and fail gracefully, but the upper-level controller_manager might still segfault if it doesn't handle the hardware failure correctly.

---

## 2. Over-Saturation (Bloom) Bug

### The Problem
The simulation environment appeared completely bloated with saturation/bloom (washed out white). 

### Root Cause
The `shadow_dexee.xml` (3-finger hand) files included a global `<visual>` configuration inside them:
```xml
<headlight ambient="1 1 1" diffuse="1 1 1" specular="1 1 1"/>
```
In MuJoCo, headlights are attached to the camera. Setting the ambient light to maximum (`1 1 1`) blasts maximum white light onto every surface in the scene, completely washing out the colors and causing severe over-exposure. Global lighting settings should only be defined once in the main scene (`kitchen_scene.xml`), not inside individual tool XML files.

### The Fix
We removed the `<headlight>` and any global `<visual>` tags from all versions of `shadow_dexee.xml` (`tools/`, `active_tools/`, and `final_spooled_tools/`), returning the environment lighting back to normal.

## Resolution
To fix this, the tendon actuators in all relevant tool XML configurations had to be renamed to match the exact name of one of the joints they functionally control (or a virtual joint).

**Changes made:**
1. **Robotiq 2F-85 (`robotiq_2f85.xml`)**
   - Renamed tendon actuator from `fingers_actuator` to `right_driver_joint`.
2. **Franka Hand (`franka_hand.xml`)**
   - Renamed tendon actuator from `franka_actuator8` to `finger_joint1`.
3. **Shadow Dexterous Hand (`shadow_dex_ee.xml`)**
   - Renamed tendon actuator `rh_A_FFJ0` to `rh_FFJ2`
   - Renamed tendon actuator `rh_A_MFJ0` to `rh_MFJ2`
   - Renamed tendon actuator `rh_A_RFJ0` to `rh_RFJ2`
   - Renamed tendon actuator `rh_A_LFJ0` to `rh_LFJ2`

*Note: Scripts were written and executed (`fix_robotiq_actuator.py`, `fix_franka_actuator.py`, `fix_shadow_actuators.py`) to apply these replacements across all nested directories (`tools`, `tools/clean_tools`, `tools/placed_tools`, `tools/final_spooled_tools`).*

After making these XML modifications, running `colcon build` to propagate the changes to the `install` workspace resolved the crash entirely. The `controller_manager` now successfully loads all `fer_arm` and `joint_state_broadcaster` controllers without segfaults.
