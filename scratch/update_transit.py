import re

filepath = '/home/mourya/one_hand_ws/scratch/test_all_mating.py'
with open(filepath, 'r') as f:
    content = f.read()

# Let's define a high_transit pose which is basically pointing straight up but bent slightly
# Franka upright: [0, -0.785, 0, -2.356, 0, 1.57, 0.785]
transit_pose_str = '"transit": [1.57, -0.785, 0.0, -2.356, 0.0, 1.57, 0.785],'

if '"transit"' not in content:
    content = content.replace('"safe": [', f'{transit_pose_str}\n        "safe": [')

# Now add transit before every pre_pose movement
# 1. Start of loop
# node.move_to_joint(pre_pose, duration_sec=1.5) ->
# node.move_to_joint(poses["transit"], duration_sec=1.5)
# node.move_to_joint(pre_pose, duration_sec=1.5)
content = content.replace('node.get_logger().info(f"1. Pre-dock for {tool_name}")\n        node.move_to_joint(pre_pose, duration_sec=1.5)', 'node.get_logger().info(f"1. Transit then Pre-dock for {tool_name}")\n        node.move_to_joint(poses["transit"], duration_sec=1.0)\n        node.move_to_joint(pre_pose, duration_sec=1.5)')

# 2. Before 6. Pre-dock to return tool
content = content.replace('node.get_logger().info("6. Pre-dock to return tool")\n        node.move_to_joint(pre_pose, duration_sec=1.5)', 'node.get_logger().info("6. Transit then Pre-dock to return tool")\n        node.move_to_joint(poses["transit"], duration_sec=1.0)\n        node.move_to_joint(pre_pose, duration_sec=1.5)')


with open(filepath, 'w') as f:
    f.write(content)

print("Updated test_all_mating.py with transit pose.")
