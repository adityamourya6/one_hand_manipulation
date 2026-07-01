import re

with open('src/mujoco_menagerie/shadow_dexee/shadow_dexee.xml', 'r') as f:
    xml = f.read()

# Replace compiler meshdir
xml = re.sub(r'<compiler(.*??)meshdir="assets"(.*?)/>', 
             r'<compiler\1meshdir="/home/mourya/one_hand_ws/src/mujoco_menagerie/shadow_dexee/assets"\2/>\n  <include file="adapter_assets.xml"/>', 
             xml)

# Find worldbody contents
wb_start = xml.find('<worldbody>') + len('<worldbody>')
wb_end = xml.find('</worldbody>')
wb_content = xml[wb_start:wb_end]

new_wb = """
  <worldbody>
    <body name="tool_physical_shadow_dexee" pos="-0.59 -0.8 0.533" quat="0.9238795 0 0 0.3826834">
      <freejoint/>
      
      <!-- Custom Male Adapter (Flipped 180deg so flat base is at Z=-0.019, pegs point UP) -->
      <body name="adapter_male_base" pos="0 0 0" quat="0 1 0 0">
          <geom type="mesh" mesh="franka_adapter_male" material="franka_black" contype="0" conaffinity="0" group="2"/>
          <geom type="cylinder" size="0.038 0.001" pos="0 0 0.019" material="franka_black" contype="0" conaffinity="0" group="2"/>
          <geom type="box" size="0.03 0.001 0.01" pos="0 -0.0415 0.01" material="franka_black" contype="0" conaffinity="0" group="2"/>
          <geom type="box" size="0.03 0.001 0.01" pos="0 0.0415 0.01" material="franka_black" contype="0" conaffinity="0" group="2"/>
      </body>
      
      <!-- Capping Plane to flatten the hand's native -7mm skirt -->
      <!-- The flat base of the adapter is at Z=-0.019. We place the capping plane there. -->
      <geom type="cylinder" size="0.06 0.001" pos="0 0 -0.020" material="franka_black" contype="0" conaffinity="0" group="2"/>
      
      <!-- The hand's native base goes down to Z=-0.007. We want the Z=-0.007 skirt to rest on the Z=-0.019 plane. -->
      <!-- So we offset the hand by Z = -0.019 - (-0.007) = -0.012 -->
      <body name="shadow_dexee_tool_connector" pos="0 0 -0.012">
"""
new_wb += wb_content
new_wb += """
      </body>
    </body>
  </worldbody>
"""

xml = xml[:wb_start-len('<worldbody>')] + new_wb + xml[wb_end+len('</worldbody>'):]

with open('src/one_hand_interface/config/tools/shadow_dexee.xml', 'w') as f:
    f.write(xml)

