#!/bin/bash
# A wrapper script to launch the simulation with the FastRTPS ABI patch

# Export the shim to patch the FastCDR missing symbols (MoveIt / RViz crash fix)
export LD_PRELOAD=/home/mourya/one_hand_ws/scratch/libfastrtps_shim.so

# Source the workspace
source /home/mourya/one_hand_ws/install/setup.bash

# Launch the simulation, passing along any arguments
ros2 launch one_hand_interface sim.launch.py "$@"
