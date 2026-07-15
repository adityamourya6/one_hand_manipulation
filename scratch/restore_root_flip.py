import glob

xml_files = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/*.xml')

for file in xml_files:
    with open(file, 'r') as f:
        content = f.read()
    
    # Restore the root body quat
    new_content = content.replace('quat="0.7071068 -0.7071068 0 0"', 'quat="0.7071068 0.7071068 0 0"')
    
    with open(file, 'w') as f:
        f.write(new_content)
        
print("Successfully restored root quat to all 7 tools.")
