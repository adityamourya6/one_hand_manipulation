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
