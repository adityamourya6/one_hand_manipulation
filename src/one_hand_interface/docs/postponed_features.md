# Postponed Features & Ideas

## Dynamic Reachability Map (Postponed from Phase 2)
*Originally discussed during Phase 2 Kinematic Self-Model (2b) development.*

- **3D Dotted Reachability Map:** A visualization (glowing spheres in RViz) showing the exact valid workspace of the robot in the kitchen scene.
- **Toggleable UI:** The map should be always running in the background but easily toggled on/off in RViz.
- **Tool-Aware Dynamic Updates:** The reachability map must automatically recalculate and update its boundaries whenever a new end-effector is swapped onto the arm. 
- **Flexible Kinematic Self-Model:** The underlying kinematics (TCP offsets, reach boundaries, and collision checks) must seamlessly adapt on the fly depending on which tool is currently attached. (Note: The core TCP offset groundwork is planned for Phase 2c/Phase 5, but the *live visualization* of these shifting boundaries is postponed).
