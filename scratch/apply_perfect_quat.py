import glob

xml_files = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/*.xml')

for file in xml_files:
    if 'franka_hand.xml' in file:
        continue
        
    with open(file, 'r') as f:
        content = f.read()
    
    # Change root body quat from whatever it is (0.7071068 0.7071068 0 0 or 0 1 0 0) 
    # to the perfect link7 docking orientation
    content = content.replace('quat="0 1 0 0"', 'quat="0 0.3826834 0.9238795 0"')
    content = content.replace('quat="0.7071068 0.7071068 0 0"', 'quat="0 0.3826834 0.9238795 0"')
    
    with open(file, 'w') as f:
        f.write(content)

print("Updated root quat in all tools to match link7 docking orientation.")

# Now update kitchen_scene.xml relpose
kitchen_file = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'
with open(kitchen_file, 'r') as f:
    kitchen_content = f.read()

kitchen_content = kitchen_content.replace('relpose="0 0 0.107 0 1 0 0"', 'relpose="0 0 0.107 1 0 0 0"')

with open(kitchen_file, 'w') as f:
    f.write(kitchen_content)
    
print("Updated relpose in kitchen_scene.xml to 1 0 0 0.")
