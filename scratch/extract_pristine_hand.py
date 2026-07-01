import xml.etree.ElementTree as ET
import copy

panda_path = "/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/panda.xml"
out_path = "/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/franka_hand.xml"

tree = ET.parse(panda_path)
root = tree.getroot()

# Create a brand new clean franka_hand.xml
new_root = ET.Element('mujoco')

# 1. Copy <compiler> and <option> (optional but good)
for child in root:
    if child.tag in ['compiler', 'option']:
        new_root.append(copy.deepcopy(child))

# 2. Extract <asset> specifically for the hand
asset_out = ET.Element('asset')
# Add materials used by hand
materials = ['white', 'off_white', 'black', 'green', 'light_blue']
for mat in materials:
    for m in root.find('asset').findall('material'):
        if m.get('name') == mat:
            m_copy = copy.deepcopy(m)
            m_copy.attrib.pop('class', None)
            asset_out.append(m_copy)

# Add hand meshes
for mesh in root.find('asset').findall('mesh'):
    file_attr = mesh.get('file', '')
    name_attr = mesh.get('name', '')
    if 'hand' in file_attr or 'finger' in file_attr or 'hand' in name_attr or 'finger' in name_attr:
        m = copy.deepcopy(mesh)
        # Force a name attribute if missing
        if not m.get('name'):
            base = file_attr.split('/')[-1].split('.')[0]
            m.set('name', base)
        # Fix paths to absolute
        if file_attr and not file_attr.startswith('/'):
            if not file_attr.startswith('assets/'):
                file_attr = 'assets/' + file_attr
            m.set('file', f"/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/{file_attr}")
        asset_out.append(m)

# Also add the adapter mesh
adapter_mesh = ET.Element('mesh', {'name': 'franka_adapter_male', 'file': '/home/mourya/one_hand_ws/src/one_hand_interface/urdf/external_tools/franka_adapter_male_final.obj'})
asset_out.append(adapter_mesh)

new_root.append(asset_out)

# 3. Create pristine <default> classes
default_out = ET.Element('default')
d_hand = ET.Element('default', {'class': 'franka_hand'})
d_hand.append(ET.Element('material', {'specular': '0.5', 'shininess': '0.25'}))
d_finger = ET.Element('default', {'class': 'franka_finger'})
d_finger.append(ET.Element('joint', {'axis': '0 1 0', 'type': 'slide', 'range': '0 0.04', 'armature': '0.1', 'damping': '1'}))
d_hand.append(d_finger)

d_visual = ET.Element('default', {'class': 'visual'})
d_visual.append(ET.Element('geom', {'type': 'mesh', 'contype': '0', 'conaffinity': '0', 'group': '2'}))

d_col = ET.Element('default', {'class': 'collision'})
d_col.append(ET.Element('geom', {'type': 'mesh', 'group': '3'}))

default_out.append(d_hand)
default_out.append(d_visual)
default_out.append(d_col)
new_root.append(default_out)

# 4. Extract <body name="hand">
worldbody = ET.Element('worldbody')

hand_body = None
for body in root.iter('body'):
    if body.get('name') == 'hand':
        hand_body = copy.deepcopy(body)
        break

# Strip fingertip pad collisions because they are what caused the giant red boxes in the viewer
to_remove = []
for geom in hand_body.iter('geom'):
    if 'class' in geom.attrib:
        c = geom.get('class')
        if c.startswith('fingertip'):
            to_remove.append(geom)
for g in to_remove:
    # Need to find parent
    for parent in hand_body.iter():
        if g in parent:
            parent.remove(g)


# Rename the classes in the hand body (but DO NOT STRIP visual or collision!)
for geom in hand_body.iter('geom'):
    if 'class' in geom.attrib:
        c = geom.get('class')
        if c == 'finger': geom.set('class', 'franka_finger')
        elif c.startswith('fingertip'): geom.set('class', 'franka_' + c)

for joint in hand_body.iter('joint'):
    if 'class' in joint.attrib:
        if joint.get('class') == 'finger': joint.set('class', 'franka_finger')

hand_body.set('childclass', 'franka_hand')

# Wrap the hand in a physical tool body like all our tools
physical_body = ET.Element('body', {'name': 'tool_physical_franka_hand', 'pos': '0 0 0.2', 'quat': '1 0 0 0'})
freejoint = ET.Element('freejoint')
inertial = ET.Element('inertial', {'mass': '1.5', 'pos': '0 0 -0.05', 'diaginertia': '0.01 0.01 0.005'})
physical_body.append(freejoint)
physical_body.append(inertial)

# Modify the hand body to act as the adapter top
hand_body.set('name', 'franka_hand_adapter_top')
# Remove its native pos and quat because we want it perfectly straight at Z=0.107 (below adapter base)
hand_body.attrib.pop('quat', None)
hand_body.set('pos', '0 0 0.107')

# Inject our adapter male base AT THE TOP of the hand_body
adapter_base = ET.Element('body', {'name': 'adapter_male_base', 'pos': '0 0 -0.01'})
adapter_geom = ET.Element('geom', {'type': 'mesh', 'mesh': 'franka_adapter_male', 'material': 'black', 'contype': '0', 'conaffinity': '0', 'group': '2'})
adapter_base.append(adapter_geom)
hand_body.insert(1, adapter_base)

physical_body.append(hand_body)
worldbody.append(physical_body)
new_root.append(worldbody)

new_tree = ET.ElementTree(new_root)
new_tree.write(out_path, encoding='utf-8', xml_declaration=True)
print("Successfully extracted pristine Franka hand from Menagerie!")
