import os
import re

source_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/final_spooled_tools'
output_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/placed_tools'
os.makedirs(output_dir, exist_ok=True)

# Define the layout
# Bottom tier (heavy tools): Z = 1.3, adapter points UP (quat="0 1 0 0")
# Top tier (lighter tools): Z = 1.8, adapter points DOWN (quat="1 0 0 0")
# Note: franka_hand's default quat might be different, but we'll use 1 0 0 0 and 0 1 0 0 for now.

tools_info = {
    'shadow_dexee.xml':  {'tier': 'bottom', 'y': -0.4, 'span': 0.3660},
    'allegro_hand.xml':  {'tier': 'bottom', 'y': 0.0, 'span': 0.2768},
    'shadow_dex_ee.xml': {'tier': 'bottom', 'y': 0.4, 'span': 0.3476},

    'power_drill.xml':   {'tier': 'top', 'y': -0.45, 'span': 0.2472},
    'robotiq_2f85.xml':  {'tier': 'top', 'y': -0.15, 'span': 0.1940},
    'cobot_pump.xml':    {'tier': 'top', 'y': 0.15, 'span': 0.1568},
    'franka_hand.xml':   {'tier': 'top', 'y': 0.45, 'span': 0.2500},
}

z_bottom = 0.1
z_top = 0.5
x_pos = -0.675  # Tool adapter is spawned closer to the front edge to avoid back collisions

rack_geoms = []

# Generate the Skeleton Rack
rack_geoms.append('<!-- ================= SKELETON RACK ================= -->')
# Vertical Legs (From floor Z=-0.85 to Z=0.8)
rack_geoms.append('<geom type="cylinder" size="0.02 0.8" pos="-0.85 -0.6 -0.05" material="black" contype="1" conaffinity="1"/>')
rack_geoms.append('<geom type="cylinder" size="0.02 0.8" pos="-0.85 0.6 -0.05" material="black" contype="1" conaffinity="1"/>')

# Horizontal Backbones
rack_geoms.append(f'<geom type="cylinder" size="0.02 0.7" pos="-0.85 0 {z_bottom}" euler="1.570796 0 0" material="black" contype="1" conaffinity="1"/>')
rack_geoms.append(f'<geom type="cylinder" size="0.02 0.7" pos="-0.85 0 {z_top}" euler="1.570796 0 0" material="black" contype="1" conaffinity="1"/>')

rack_sites = []
welds = []

# Process each tool
for filename, info in tools_info.items():
    tier = info['tier']
    y = info['y']
    span = info['span']
    z = z_bottom if tier == 'bottom' else z_top
    rack_z = z
    tool_z = rack_z + 0.0324  # ALL tools now spawn at the exact same height as franka_hand!
    
    # We strip out the native 45-degree rotation because it causes the custom spools to become diagonal
    # and penetrate the red forks.
    if tier == 'bottom':
        if filename in ['allegro_hand.xml', 'shadow_dex_ee.xml']:
            quat = "0 0 0 1"
        elif filename == 'shadow_dexee.xml':
            quat = "0 0 1 0"
        else:
            quat = "0 1 0 0"
    else:
        if filename == 'franka_hand.xml':
            quat = "0 1 0 0"
        else:
            quat = "1 0 0 0"
    
    # 1. Build the U-Forks for this slot
    half_span = span / 2.0
    
    rack_geoms.append(f'<!-- Slot for {filename} (Tier: {tier}) -->')
    
    # Left side (20cm long box from X=-0.65 to X=-0.85, so center is X=-0.75, size X=0.10)
    rack_geoms.append(f'<geom type="box" size="0.10 0.01 0.01" pos="-0.75 {y - half_span} {rack_z - 0.02}" material="red_metal" contype="1" conaffinity="1" solref="0.001 1" solimp="0.99 0.99 0.001"/>')
    rack_geoms.append(f'<geom type="cylinder" size="0.005 0.03" pos="{x_pos} {y - half_span} {rack_z}" material="red_metal" contype="1" conaffinity="1" solref="0.001 1" solimp="0.99 0.99 0.001"/>')
    # Right side
    rack_geoms.append(f'<geom type="box" size="0.10 0.01 0.01" pos="-0.75 {y + half_span} {rack_z - 0.02}" material="red_metal" contype="1" conaffinity="1" solref="0.001 1" solimp="0.99 0.99 0.001"/>')
    rack_geoms.append(f'<geom type="cylinder" size="0.005 0.03" pos="{x_pos} {y + half_span} {rack_z}" material="red_metal" contype="1" conaffinity="1" solref="0.001 1" solimp="0.99 0.99 0.001"/>')
    
    # 2. Update the Tool XML with its starting position and quat
    with open(os.path.join(source_dir, filename), 'r') as f:
        content = f.read()
        
    def body_replacer(match):
        tag = match.group(0)
        # Remove existing pos and quat
        tag = re.sub(r'\spos="[^"]+"', '', tag)
        tag = re.sub(r'\squat="[^"]+"', '', tag)
        # Inject new pos and quat
        return tag.replace('<body ', f'<body pos="{x_pos} {y} {tool_z}" quat="{quat}" ', 1)

    content = re.sub(r'<body[^>]*name="tool_physical_[^"]*"[^>]*>', body_replacer, content, count=1)
    
    # Strip any redundant mesh definitions for franka_adapter_male, as panda.xml already provides it globally
    content = re.sub(r'<mesh[^>]*name="franka_adapter_male"[^>]*/>', '', content)
    
    tool_prefix = filename.split('.')[0]
    
    # Prefix the 'split' tendon to avoid collision with panda.xml's 'split' tendon
    content = content.replace('name="split"', f'name="{tool_prefix}_split"')
    content = content.replace('tendon="split"', f'tendon="{tool_prefix}_split"')
    
    # BULLETPROOF FIX: The custom grey spools were placed too high up (Z=0.019) inside the tool!
    # This caused the native tool bases to stick out underneath and hit the rack before the spools did.
    # We shift the spools down to Z=-0.0100 so they are perfectly flush with the bottom, EXACTLY like franka_hand!
    content = content.replace(' 0.0190"', ' -0.0100"')
    
    # We also apply strict collisions ONLY to the spools, avoiding internal tool explosions!
    content = re.sub(r'(<geom type="box"[^>]*group="2"[^>]*)/>', r'\1 solref="0.001 1" solimp="0.99 0.99 0.001"/>', content)
    
    
    # BULLETPROOF FIX: Inject a 10-gram, completely invisible, non-colliding microscopic sphere into EVERY body.
    # This mathematically guarantees no body will ever trigger the mjMINVAL zero-mass crash in MuJoCo, 
    # regardless of how the global kitchen compiler environment interprets visual-only inertia.
    dummy_mass_injection = r'\1\n        <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0"/>'
    content = re.sub(r'(<body[^>]*>)', dummy_mass_injection, content)
    
    body_match = re.search(r'<body[^>]*name="(tool_physical_[^"]*)"', content)
    if body_match:
        tool_body_name = body_match.group(1)
        # DISABLE the tool-to-rack weld so gravity takes over and tools physically slide down the pegs!
        welds.append(f'<weld name="tool_to_rack_{tool_prefix}" body1="metal_rack_frame" body2="{tool_body_name}" active="false"/>')
        welds.append(f'<weld name="robot_to_tool_{tool_prefix}" body1="link7" body2="{tool_body_name}" active="false"/>')
    
    with open(os.path.join(output_dir, filename), 'w') as f:
        f.write(content)

# Now INJECT into the authentic kitchen_scene.xml
kitchen_file = '/home/mourya/one_hand_ws/src/one_hand_interface/config/kitchen_scene.xml'
with open(kitchen_file, 'r') as f:
    kitchen_content = f.read()

# 1. Inject missing materials and compiler into <asset>
if 'material name="red_metal"' not in kitchen_content:
    assets_injection = '''
        <material name="red_metal" rgba="0.8 0.1 0.1 1" metallic="1.0" roughness="0.5"/>
'''
    kitchen_content = kitchen_content.replace('</asset>', f'{assets_injection}\n    </asset>')
    
    # Also inject the compiler tag right before <visual> or <asset> to guarantee inertia is calculated correctly
    kitchen_content = kitchen_content.replace('<visual>', '<compiler inertiagrouprange="0 5"/>\n    <visual>')

# 2. Inject <include> tags before </mujoco> (or right after the existing includes)
includes_xml = '''
    <!-- The 7 Dynamic Tools -->
    <include file="tools/placed_tools/franka_hand.xml"/>
    <include file="tools/placed_tools/allegro_hand.xml"/>
    <include file="tools/placed_tools/shadow_dex_ee.xml"/>
    <include file="tools/placed_tools/shadow_dexee.xml"/>
    <include file="tools/placed_tools/power_drill.xml"/>
    <include file="tools/placed_tools/cobot_pump.xml"/>
    <include file="tools/placed_tools/robotiq_2f85.xml"/>
'''
# We will just put them right before </mujoco>
kitchen_content = kitchen_content.replace('</mujoco>', f'{includes_xml}\n</mujoco>')

# 3. Inject the metal skeleton into <worldbody>
rack_body_xml = f'''
    <!-- The Dual-Tier Skeleton Rack -->
    <body name="metal_rack_frame" pos="0 0 0">
      {chr(10).join(rack_geoms)}
    </body>
'''
kitchen_content = kitchen_content.replace('</worldbody>', f'{rack_body_xml}\n    </worldbody>')

# 4. Inject the <equality> constraints
equality_xml = f'''
  <equality>
    {chr(10).join(welds)}
  </equality>
'''
kitchen_content = kitchen_content.replace('</mujoco>', f'{equality_xml}\n</mujoco>')

with open(kitchen_file, 'w') as f:
    f.write(kitchen_content)

print(f"Dual-Tier Skeleton Rack successfully injected into {kitchen_file}")
