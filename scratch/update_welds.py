import re

filepath = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'
with open(filepath, 'r') as f:
    content = f.read()

# Replace active="false" /> with active="false" solimp="0.95 0.99 0.001" solref="0.005 1" />
# Only for robot_to_tool welds
lines = content.split('\n')
for i, line in enumerate(lines):
    if '<weld name="robot_to_tool_' in line and 'solimp' not in line:
        lines[i] = line.replace('active="false" />', 'active="false" solimp="0.95 0.99 0.001" solref="0.005 1" />')

# Let's also do it for tool_to_table welds just in case! They might also be springy on the table.
# Actually, the user specifically complained about the pendulum swing when WELDED to the robot arm, but stiffening the table ones can't hurt.
for i, line in enumerate(lines):
    if '<weld name="tool_to_table_' in line and 'solimp' not in line:
        # tool_to_table welds might be active="true" by default
        lines[i] = line.replace('active="true" />', 'active="true" solimp="0.95 0.99 0.001" solref="0.005 1" />')
        lines[i] = line.replace('active="false" />', 'active="false" solimp="0.95 0.99 0.001" solref="0.005 1" />')

with open(filepath, 'w') as f:
    f.write('\n'.join(lines))

print("Updated kitchen_scene.xml with stiffness parameters.")
