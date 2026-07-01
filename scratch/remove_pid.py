import re

for filename in ['src/one_hand_interface/config/tools/shadow_dexee.xml', 'src/one_hand_interface/config/tools/shadow_dex_ee.xml']:
    with open(filename, 'r') as f:
        content = f.read()

    # Remove the whole <extension> ... </extension> block if present
    content = re.sub(r'<extension>.*?</extension>', '', content, flags=re.DOTALL)
    
    # Remove <plugin plugin="mujoco.pid"> ... </plugin>
    content = re.sub(r'<plugin plugin="mujoco\.pid">.*?</plugin>', '', content, flags=re.DOTALL)

    # Convert actuator plugins to <position> actuators
    # <plugin name="F0/J0_actuator" plugin="mujoco.pid" instance="actuator_J0" ctrlrange="-0.8727 0.8727" forcerange="-0.9 0.53" dyntype="none" joint="F0/J0" actdim="2"/>
    content = re.sub(r'<plugin name="(.*?)" plugin="mujoco\.pid" instance=".*?" ctrlrange="(.*?)"\s*forcerange="(.*?)" dyntype="none" joint="(.*?)" actdim="2"/>',
                     r'<position name="\1" joint="\4" ctrlrange="\2" forcerange="\3" kp="1.0"/>', content)
                     
    # Also handle without forcerange just in case
    content = re.sub(r'<plugin name="(.*?)" plugin="mujoco\.pid".*?joint="(.*?)".*?/>',
                     r'<position name="\1" joint="\2" kp="1.0"/>', content)

    with open(filename, 'w') as f:
        f.write(content)
    print(f"Removed PID from {filename}")
