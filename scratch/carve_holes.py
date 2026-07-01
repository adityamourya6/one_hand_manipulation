import os
import re

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/final_spooled_tools'
tools = ['allegro_hand.xml', 'shadow_dex_ee.xml', 'shadow_dexee.xml', 'power_drill.xml', 'robotiq_2f85.xml', 'cobot_pump.xml']

def convert_to_hole(geom_line, side):
    # Parse pos and size
    m_size = re.search(r'size="([\d.]+) ([\d.]+) ([\d.]+)"', geom_line)
    m_pos = re.search(r'pos="([\d.-]+) ([\d.-]+) ([\d.-]+)"', geom_line)
    m_mat = re.search(r'material="([^"]+)"', geom_line)
    
    if not m_size or not m_pos:
        return geom_line
        
    sx, sy, sz = float(m_size.group(1)), float(m_size.group(2)), float(m_size.group(3))
    px, py, pz = float(m_pos.group(1)), float(m_pos.group(2)), float(m_pos.group(3))
    mat = m_mat.group(1) if m_mat else 'black'
    
    # y_end is the absolute max reach of this spool
    if py > 0:
        y_end = py + sy
        y_start = py - sy
        y_hole = y_end - 0.008 # 0.006 hole radius + 0.002 outer wall
        
        # Bridge (from start to hole edge)
        bridge_start = y_start
        bridge_end = y_hole - 0.006
        bridge_size_y = (bridge_end - bridge_start) / 2.0
        bridge_pos_y = bridge_start + bridge_size_y
        
        # Outer wall (from hole outer edge to end)
        outer_start = y_hole + 0.006
        outer_end = y_end
        outer_size_y = (outer_end - outer_start) / 2.0
        outer_pos_y = outer_start + outer_size_y
        
    else:
        y_end = py - sy
        y_start = py + sy
        y_hole = y_end + 0.008
        
        bridge_start = y_start
        bridge_end = y_hole + 0.006
        bridge_size_y = (bridge_start - bridge_end) / 2.0
        bridge_pos_y = bridge_start - bridge_size_y
        
        outer_start = y_hole - 0.006
        outer_end = y_end
        outer_size_y = (outer_start - outer_end) / 2.0
        outer_pos_y = outer_start - outer_size_y

    # Front and back walls (beside the hole in X)
    wall_size_x = (sx - 0.006) / 2.0
    wall_pos_x1 = px + 0.006 + wall_size_x
    wall_pos_x2 = px - 0.006 - wall_size_x
    
    lines = []
    lines.append(f'        <!-- 12x12mm Square Hole carved into {side} spool (Center Y={y_hole:.4f}) -->')
    # Bridge
    lines.append(f'        <geom type="box" size="{sx:.4f} {bridge_size_y:.4f} {sz:.4f}" pos="{px:.4f} {bridge_pos_y:.4f} {pz:.4f}" material="{mat}" contype="1" conaffinity="1" group="2"/>')
    # Outer
    lines.append(f'        <geom type="box" size="{sx:.4f} {outer_size_y:.4f} {sz:.4f}" pos="{px:.4f} {outer_pos_y:.4f} {pz:.4f}" material="{mat}" contype="1" conaffinity="1" group="2"/>')
    # Front
    lines.append(f'        <geom type="box" size="{wall_size_x:.4f} 0.0060 {sz:.4f}" pos="{wall_pos_x1:.4f} {y_hole:.4f} {pz:.4f}" material="{mat}" contype="1" conaffinity="1" group="2"/>')
    # Back
    lines.append(f'        <geom type="box" size="{wall_size_x:.4f} 0.0060 {sz:.4f}" pos="{wall_pos_x2:.4f} {y_hole:.4f} {pz:.4f}" material="{mat}" contype="1" conaffinity="1" group="2"/>')
    
    return '\n'.join(lines)

for tool in tools:
    path = os.path.join(tools_dir, tool)
    with open(path, 'r') as f:
        lines = f.readlines()
        
    out = []
    for line in lines:
        if 'Dynamic Rectangular Spools' in line:
            out.append(line)
        elif 'geom type="box"' in line and '0.0542' in line: # allegro
            side = "LEFT" if 'pos="0 0.0' in line else "RIGHT"
            out.append(convert_to_hole(line, side) + '\n')
        elif 'geom type="box"' in line and 'size="0.02' in line and '0.003"' in line and ('pos="0 0.1' in line or 'pos="0 -0.1' in line or 'pos="0 0.0' in line or 'pos="0 -0.0' in line):
            side = "LEFT" if 'pos="0 0.' in line else "RIGHT"
            out.append(convert_to_hole(line, side) + '\n')
        else:
            out.append(line)
            
    with open(path, 'w') as f:
        f.writelines(out)
        
    print(f"Carved holes in {tool}")
