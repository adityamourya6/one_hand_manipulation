import glob

xml_files = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/*.xml')

for file in xml_files:
    # Skip franka_hand because it doesn't have an adapter and its default root quat is 1 0 0 0 (fingers up)
    if 'franka_hand.xml' in file:
        continue
        
    with open(file, 'r') as f:
        content = f.read()
    
    # Change the root body quat from 0.7071068 0.7071068 0 0 to 0 1 0 0
    # This will make the adapter (which is at 0 1 0 0 relative to root) point exactly UP (1 0 0 0 in world)
    new_content = content.replace('quat="0.7071068 0.7071068 0 0"', 'quat="0 1 0 0"')
    
    with open(file, 'w') as f:
        f.write(new_content)
        
print("Successfully changed root quat to 0 1 0 0 for adapter-based tools.")
