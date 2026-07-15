# MuJoCo Tool Mating Guide

This document outlines the standard procedure and critical rules for successfully mating custom tools and dexterous end effectors to the Franka robot arm using the universal adapter system in MuJoCo.

## 1. Universal Weld Pose (The Golden Rule)
To ensure the robot can dynamically swap between tools seamlessly, **ALL tools must use the exact same weld constraint in the scene**. Do NOT create custom `relpose` configurations for individual tools in `kitchen_scene.xml`.

```xml
<weld name="robot_to_tool_example" body1="link7" body2="act_example_tool_physical_example" relpose="0 0 0.107 0 1 0 0" active="false" />
```
* **Translation (`0 0 0.107`)**: Offsets the tool perfectly to account for the physical robot mount. Do NOT embed internal offsets inside your tool's root body.
* **Rotation (`0 1 0 0`)**: Flips the entire tool root body by 180 degrees around the X-axis so it points outward towards the workspace instead of inward towards the robot arm.

## 2. Fixing Internal Tool Orientation (The Fused Adapter Pattern)
Because the universal weld pose flips the tool 180 degrees around X, your tool's internal geometry must be properly aligned natively. If a custom tool points the wrong direction or its adapter pins face the wrong way, you must fix it **internally within the tool's XML**, not in the global weld.

**CRITICAL:** Do NOT attempt to rotate the adapter geometries separately from the hand body. This will cause the adapter to sink into the hand base and break the physical mate.

**The Fix:** You must solidly fuse the adapter geometries and the tool connector by wrapping them in a single parent body and rotating that parent:
1. Inside the tool's root body, create a new parent body: `<body name="adapter_top" quat="0 1 0 0">`
2. Move the `franka_adapter_male` geometries AND the `tool_connector` body inside this `adapter_top` body.
3. The `quat="0 1 0 0"` applied to the parent cleanly flips the entire sub-assembly by 180 degrees around X. The hand and adapter remain perfectly fused, but their internal coordinates are rotated to face the correct direction when mated to the robot.

## 3. Resolving MuJoCo XML Naming Collisions
Complex dexterous hands (like the Allegro and Shadow hands) define dozens of custom `<material>` and `<default class="...">` physics attributes. When injecting these tools into the main robot XML, **MuJoCo will instantly crash** if a tool defines a class or material that already exists in the base robot.
* **Solution:** Before merging the tool into the robot tree, deeply iterate through the tool's XML and dynamically rename any colliding classes or materials (e.g., prefix them with the tool name: `allegro_visual`, `shadow_black`).
* You must then update the `class` and `material` attributes on every single `<geom>` and `<joint>` inside the tool tree to match the new prefixed names.

## 4. Preserving Physics Constraints (Linkages & Tendons)
Many grippers are not just simple kinematic trees. Parallel-linkage grippers (like the Robotiq 2F-85) and complex hands rely on specialized physics constraints to prevent their fingers from falling apart under gravity.
When copying a tool into the robot XML, you **must** copy the following tags from the tool's root into the robot's root:
* `<equality>` (Connects parallel linkages)
* `<tendon>` (Drives underactuated fingers)
* `<contact>` (Excludes collision pairs)
* `<actuator>` (Motors)

## 5. MuJoCo Plugin Extensions
If an end effector relies on a software controller plugin (for example, the 3-finger Shadow Hand requires the `mujoco.pid` plugin), the `<extension>` tag must be copied from the tool XML to the robot XML. If the `<extension>` tag is missing, MuJoCo will fail to load the actuator elements and crash.

## 6. The Dual-Weld Teleportation Architecture (Tractor-Beam Mating)

When a tool is spawned on the stationary tool table and the robot arm is positioned at a distant docking point, activating a standard MuJoCo `<weld>` equality constraint across that translation gap induces catastrophic physics instability. 

### 6.1 The Physics Binding Problem
A standard hard weld (e.g., `solref="0.005 1"`) across a large translation gap (e.g., 1 meter) functions as an undamped, infinitely stiff spring. Upon activation, the MuJoCo solver attempts to close the 1-meter positional error instantly. This instantaneous acceleration of a ~1kg end-effector mass across the workspace applies an equal and opposite reactive force (Newton's Third Law) onto the robot's kinematic chain (`link7`). This massive force spike immediately overloads the JointTrajectoryController's PID limits, causing severe oscillation, "bounding", and ultimate control divergence.

### 6.2 The Dual-Weld Solution
To seamlessly teleport tools across the workspace without physics degradation, all tools must implement a **Dual-Weld Architecture**. This separates the mating sequence into an underdamped kinematic translation phase ("soft weld") and an infinitely rigid stabilization phase ("hard weld").

#### A. Soft Weld (Kinematic Translation)
A secondary weld constraint prefixed with `_soft_` must be defined with high damping and a large time constant:
```xml
<weld name="robot_to_tool_soft_clean_franka_hand" body1="link7" body2="act_franka_hand_tool_physical_franka_hand" relpose="0 0 0.107 0 1 0 0" active="false" solref="0.5 1" solimp="0.9 0.95 0.001" />
```
* **`solref="0.5 1"`**: Sets the constraint time constant to 0.5 seconds, effectively acting as a critically damped spring. This smoothly "floats" the tool across the workspace to the wrist over 0.5 - 1.0 seconds, completely eliminating the reactive force spike on `link7`.
* **`solimp="0.9 0.95 0.001"`**: Provides a soft impedance margin, allowing the tool to settle gracefully without bouncing upon arrival.

#### B. Hard Weld (Rigid Stabilization)
Once the tool has arrived at the wrist, the primary rigid weld must be activated to lock the tool in place and prevent gravitational sagging:
```xml
<weld name="robot_to_tool_clean_franka_hand" body1="link7" body2="act_franka_hand_tool_physical_franka_hand" relpose="0 0 0.107 0 1 0 0" active="false" solref="0.005 1" solimp="0.99 0.999 0.001" />
```
* **`solref="0.005 1"`**: A 5-millisecond time constant creates a near-instantaneous rigid lock.
* **`solimp="0.99 0.999 0.001"`**: Forces strict solver adherence, preventing the 1cm visual "sag" gap between the tool adapter and the wrist plate under load.

## 7. Mandatory Collision Exclusions
Even with a dual-weld sequence, the final hard weld forces the tool root body to a mathematically precise relative pose (`relpose="0 0 0.107 0 1 0 0"`). If this defined pose causes the tool's collision mesh to marginally intersect with the robot's `link7` collision mesh, the MuJoCo contact solver will generate infinite repulsive forces that directly fight the weld constraint.

To prevent infinite constraint fighting, **all tools must have their root physical body explicitly excluded from colliding with `link7`**:
```xml
<contact>
    <exclude body1="link7" body2="act_franka_hand_tool_physical_franka_hand" />
</contact>
```
*Note: This exclusion only applies to `link7`. The tool will still correctly collide with the environment, other robot links, and itself.*

## 8. Designated Docking Point & Scripting Reference
To standardize tool swaps and avoid kinematic singularities during the dual-weld sequence, the robot must be moved to the designated tool docking point. 

**Standard Docking Joint Configuration (`fer_arm_controller`):**
* `joint1`: 1.57079 (90 degrees left)
* `joint2`: 0.0
* `joint3`: 0.0
* `joint4`: -1.57079 (90 degree downward bend)
* `joint5`: 0.0
* `joint6`: 1.57079 (Wrist compensation)
* `joint7`: -0.7853 (Flange alignment)

**Scripting Reference:**
For a production-ready implementation of the asynchronous two-stage weld toggling sequence (including the required 1.0 second delays between the soft and hard states), developers must reference the canonical python test script:
`scratch/test_move_and_teleport.py`
