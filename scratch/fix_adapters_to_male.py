import glob
import os

xml_files = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/*.xml')

for file_path in xml_files:
    if 'adapter_assets.xml' in file_path:
        continue
    with open(file_path, 'r') as f:
        content = f.read()

    # Replace the link7 visuals with hand_0 to hand_4 visuals
    old_visuals = """        <body name="flange_visuals" pos="0 0 -0.107">
            <geom type="mesh" mesh="link7_1" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_2" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_3" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_4" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_5" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_6" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="link7_7" material="franka_white" contype="0" conaffinity="0" group="2"/>
        </body>"""
    
    new_visuals = """        <!-- VISUAL: Franka Hand Base (MALE slotted pattern) -->
        <body name="adapter_male_base" pos="0 0 0">
            <geom type="mesh" mesh="franka_hand_0" material="franka_off_white" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="franka_hand_1" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="franka_hand_2" material="franka_black" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="franka_hand_3" material="franka_white" contype="0" conaffinity="0" group="2"/>
            <geom type="mesh" mesh="franka_hand_4" material="franka_off_white" contype="0" conaffinity="0" group="2"/>
        </body>"""
    
    if old_visuals in content:
        content = content.replace(old_visuals, new_visuals)
        
        # Also remove the link7 meshes from the asset tag if they are there
        for i in range(1, 8):
            link7_line = f'    <mesh name="link7_{i}"  file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/link7_{i}.obj"/>\n'
            content = content.replace(link7_line, '')
            
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"Updated {file_path}")
    else:
        print(f"Skipped {file_path}")
