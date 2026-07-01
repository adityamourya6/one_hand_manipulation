import os
import re

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/dockable_tools'
tools = ['allegro_hand.xml', 'shadow_dex_ee.xml', 'shadow_dexee.xml', 'power_drill.xml', 'robotiq_2f85.xml', 'cobot_pump.xml']

new_spools = """
        <!-- Physical Docking Spools (12x12mm Square Holes, Centered at Span 0.250m -> Y = +/- 0.125m) -->
        <!-- LEFT SPOOL (+Y) -->
        <geom type="box" size="0.015 0.04225 0.003" pos="0 0.07675 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_left_bridge"/>
        <geom type="box" size="0.015 0.00115 0.003" pos="0 0.13215 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_left_outer"/>
        <geom type="box" size="0.0045 0.006 0.003" pos="0.0105 0.125 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_left_front"/>
        <geom type="box" size="0.0045 0.006 0.003" pos="-0.0105 0.125 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_left_back"/>
        
        <!-- RIGHT SPOOL (-Y) -->
        <geom type="box" size="0.015 0.04225 0.003" pos="0 -0.07675 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_right_bridge"/>
        <geom type="box" size="0.015 0.00115 0.003" pos="0 -0.13215 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_right_outer"/>
        <geom type="box" size="0.0045 0.006 0.003" pos="0.0105 -0.125 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_right_front"/>
        <geom type="box" size="0.0045 0.006 0.003" pos="-0.0105 -0.125 0.019" rgba="1 0 0 1" contype="1" conaffinity="1" group="2" name="spool_right_back"/>
"""

for tool in tools:
    path = os.path.join(tools_dir, tool)
    with open(path, 'r') as f:
        content = f.read()
    
    # We want to replace everything from "<!-- Dynamic Rectangular Spools" to the end of the adapter body
    # The adapter body ends with "</body>"
    # We will use regex to find the adapter block
    adapter_pattern = re.compile(r'(<body name="[^"]*_custom_adapter"[^>]*>.*?</geom>)(.*?)</body>', re.DOTALL)
    
    def replacer(match):
        base = match.group(1) # The <body ...> and <geom type="mesh" ...>
        # Just in case the mesh is followed by whitespace
        return base + new_spools + "      </body>"
        
    new_content = adapter_pattern.sub(replacer, content)
    
    with open(path, 'w') as f:
        f.write(new_content)
        
    print(f"Updated {tool}")
