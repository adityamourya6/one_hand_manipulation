import xml.etree.ElementTree as ET
import math

def quat_to_euler(w, x, y, z):
    # euler from quaternion (w, x, y, z) - mujoco uses wxyz
    # roll (x-axis rotation)
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)
    
    # pitch (y-axis rotation)
    sinp = 2 * (w * y - z * x)
    if abs(sinp) >= 1:
        pitch = math.copysign(math.pi / 2, sinp) # use 90 degrees if out of range
    else:
        pitch = math.asin(sinp)
        
    # yaw (z-axis rotation)
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    
    return roll, pitch, yaw

def parse_body(body_node, parent_name):
    name = body_node.get('name')
    if not name:
        name = "unnamed"
        
    pos = body_node.get('pos', '0 0 0')
    quat = body_node.get('quat', '1 0 0 0')
    
    # Convert quat
    w, x, y, z = map(float, quat.split())
    r, p, y_yaw = quat_to_euler(w, x, y, z)
    
    # check if there's a joint
    joint_node = body_node.find('joint')
    joint_name = ""
    joint_type = "fixed"
    joint_axis = "1 0 0" # default in mujoco if not specified
    if joint_node is not None:
        joint_name = joint_node.get('name', f'{name}_joint')
        joint_type = "revolute" # most in robotiq are revolute
        joint_axis = joint_node.get('axis', "1 0 0") # actually in default it's 1 0 0
    else:
        joint_name = f"{parent_name}_to_{name}"
        
    print(f'<!-- Link: {name} -->')
    print(f'<link name="{name}">')
    for geom in body_node.findall('geom'):
        gtype = geom.get('type', 'mesh')
        gpos = geom.get('pos', '0 0 0')
        gquat = geom.get('quat', '1 0 0 0')
        gw, gx, gy, gz = map(float, gquat.split())
        gr, gp, gy_yaw = quat_to_euler(gw, gx, gy, gz)
        
        if gtype == 'mesh':
            mesh_name = geom.get('mesh')
            if mesh_name:
                print(f'  <visual>')
                print(f'    <origin xyz="{gpos}" rpy="{gr:.4f} {gp:.4f} {gy_yaw:.4f}"/>')
                print(f'    <geometry><mesh filename="package://one_hand_interface/urdf/external_tools/robotiq_2f85/assets/{mesh_name}.stl"/></geometry>')
                print(f'  </visual>')
        elif gtype == 'cylinder':
            size = geom.get('size', '1 1').split()
            radius, length = size[0], size[1]
            print(f'  <visual>')
            print(f'    <origin xyz="{gpos}" rpy="{gr:.4f} {gp:.4f} {gy_yaw:.4f}"/>')
            print(f'    <geometry><cylinder radius="{radius}" length="{float(length)*2}"/></geometry>') # mujoco uses half-length
            print(f'  </visual>')
        elif gtype == 'box':
            size = geom.get('size', '1 1 1').split()
            sx, sy, sz = [float(s)*2 for s in size] # mujoco uses half-sizes
            print(f'  <visual>')
            print(f'    <origin xyz="{gpos}" rpy="{gr:.4f} {gp:.4f} {gy_yaw:.4f}"/>')
            print(f'    <geometry><box size="{sx} {sy} {sz}"/></geometry>')
            print(f'  </visual>')
    print(f'</link>')
    
    print(f'<joint name="{joint_name}" type="{joint_type}">')
    print(f'  <parent link="{parent_name}"/>')
    print(f'  <child link="{name}"/>')
    print(f'  <origin xyz="{pos}" rpy="{r:.4f} {p:.4f} {y_yaw:.4f}"/>')
    if joint_type != "fixed":
        print(f'  <axis xyz="{joint_axis}"/>')
        print(f'  <limit lower="-10" upper="10" effort="100" velocity="1"/>')
    print(f'</joint>')
    print("")
    
    for child in body_node.findall('body'):
        parse_body(child, name)


tree = ET.parse('src/one_hand_interface/config/tools/robotiq_2f85.xml')
root = tree.getroot()
worldbody = root.find('worldbody')
main_body = worldbody.find('body')

for child in main_body.findall('body'):
    parse_body(child, "tool_physical_robotiq_2f85")
