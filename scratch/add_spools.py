import os
import mujoco
import numpy as np
import xml.etree.ElementTree as ET
import re

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'
tools = [
    'allegro_hand.xml',
    'shadow_dex_ee.xml',
    'shadow_dexee.xml',
    'power_drill.xml',
    'cobot_pump.xml',
    'robotiq_2f85.xml'
]

# We will read each tool, compile it, find the absolute max width in Y,
# calculate the spool dimensions, and then inject the spools into the XML.

def get_max_width(model):
    # Iterate through all geoms and find the bounding box in Y.
    # Note: For tools that have movable joints, their default posture determines the width.
    # We evaluate forward kinematics first.
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    
    min_y = float('inf')
    max_y = float('-inf')
    
    for i in range(model.ngeom):
        geom_pos = data.geom_xpos[i]
        geom_mat = data.geom_xmat[i].reshape((3,3))
        geom_type = model.geom_type[i]
        geom_size = model.geom_size[i]
        
        # Simple bounding box approximation. We use the geom's bounding sphere size.
        # mujoco computes an enclosing sphere (rbound) for each geom.
        rbound = model.geom_rbound[i]
        
        y_center = geom_pos[1]
        min_y = min(min_y, y_center - rbound)
        max_y = max(max_y, y_center + rbound)
        
    return max_y - min_y

for tool in tools:
    filepath = os.path.join(tools_dir, tool)
    with open(filepath, 'r') as f:
        content = f.read()
        
    try:
        model = mujoco.MjModel.from_xml_path(filepath)
    except Exception as e:
        print(f"Failed to load {tool}: {e}")
        continue
        
    total_width = get_max_width(model)
    
    # Required span is Total Width + 2 inches (0.0508m)
    target_span = total_width + 0.0508
    
    # We want the spools to stick out from the edge of the adapter base plane
    # The adapter base plane is a cylinder with radius 0.038 at Z=0.019
    plane_edge_y = 0.038
    pos_z = 0.019
    
    spool_outer_edge = target_span / 2.0
    
    # If the tool is very narrow, the target span might be smaller than the adapter itself!
    # In that case, we MUST ensure the spools protrude at least 1 inch past the adapter.
    if spool_outer_edge <= plane_edge_y:
        spool_outer_edge = plane_edge_y + 0.0254
        target_span = spool_outer_edge * 2
        
    spool_y_size = (spool_outer_edge - plane_edge_y) / 2.0
    
    # Left spool center
    left_y_center = -(plane_edge_y + spool_y_size)
    # Right spool center
    right_y_center = (plane_edge_y + spool_y_size)
    
    # The spools are rectangular. X depth = 4cm (size=0.02), Z thickness = 6mm (size=0.003)
    # They should be positioned at the base of the adapter.
    
    # We use regex to find the custom adapter body and inject the spools.
    with open(filepath, 'r') as f:
        content = f.read()
        
    spools_xml = f'''
        <!-- Dynamic Rectangular Spools (Target Span: {target_span:.4f}m) -->
        <geom type="box" size="0.02 {spool_y_size:.4f} 0.003" pos="0 {right_y_center:.4f} {pos_z}" material="black" contype="0" conaffinity="0" group="2"/>
        <geom type="box" size="0.02 {spool_y_size:.4f} 0.003" pos="0 {left_y_center:.4f} {pos_z}" material="black" contype="0" conaffinity="0" group="2"/>
'''
    # We need to find the exact line to inject. The end of the adapter body tag is </body >
    # But it's safer to inject it right after the franka_adapter_male geom.
    
    match = re.search(r'(<geom[^>]*mesh="[^"]*franka_adapter_male"[^>]*>)', content)
    if match:
        insertion_point = match.end()
        new_content = content[:insertion_point] + spools_xml + content[insertion_point:]
        
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"[{tool}] Width: {total_width:.3f}m -> Target Span: {target_span:.3f}m -> Spool Geoms injected!")
    else:
        print(f"Could not find franka_adapter_male in {tool}")
