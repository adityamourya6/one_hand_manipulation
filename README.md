# Franka Panda manipulation in MuJoCo

This ROS 2 workspace connects a seven-joint arm and gripper to simulated controllers and uses MoveIt 2 to plan target poses around obstacles.

| Start here | What to inspect |
|---|---|
| [Simulation launch](src/one_hand_interface/launch/sim.launch.py) | Robot description, controllers and visualization |
| [Plan only](src/one_hand_moveit_config/scripts/plan_only.py) | Inspect a plan before execution |
| [Reach a target](src/one_hand_moveit_config/scripts/reach_object.py) | Pose request and planning interface |
| [Obstacle avoidance](src/one_hand_moveit_config/scripts/obstacle_avoidance.py) | Collision objects and planning scene |

## Reproduction notes

Use a Linux ROS 2 environment with MoveIt 2, ros2_control and MuJoCo. Inspect [the wrapper](run_sim.sh) and the launch file before running. Both reference the original workspace path. Adapt the URDF and helper paths to your checkout. The FastRTPS compatibility shim is specific to the original ABI. Review [its source](scratch/fastrtps_shim.cpp) before deciding whether to rebuild it for your environment.

After resolving dependencies and local paths, build with `colcon build --symlink-install`, source `install/setup.bash` and launch `ros2 launch one_hand_interface sim.launch.py`. Verify joint states and the planning scene in RViz before trying the examples. This workspace targets simulation. No hardware execution or collision-rate benchmark is claimed.

The workspace includes upstream packages under `src/`. Their respective attribution and licenses apply.
