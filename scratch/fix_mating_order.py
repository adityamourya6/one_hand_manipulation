with open('scratch/test_all_mating.py', 'r') as f:
    content = f.read()

# Replace attach logic
content = content.replace(
    'self.toggle_weld(f"robot_to_tool_clean_{tool_name}", True)\n            self.toggle_weld(f"tool_to_table_clean_{tool_name}", False)',
    'self.toggle_weld(f"tool_to_table_clean_{tool_name}", False)\n            self.toggle_weld(f"robot_to_tool_clean_{tool_name}", True)'
)

# Replace detach logic
content = content.replace(
    'self.toggle_weld(f"tool_to_table_clean_{tool_name}", True)\n            self.toggle_weld(f"robot_to_tool_clean_{tool_name}", False)',
    'self.toggle_weld(f"robot_to_tool_clean_{tool_name}", False)\n            self.toggle_weld(f"tool_to_table_clean_{tool_name}", True)'
)

with open('scratch/test_all_mating.py', 'w') as f:
    f.write(content)
