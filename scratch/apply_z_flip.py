import os
import glob
import xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R

tools_to_flip = [
    "robotiq_2f85",
    "cobot_pump",
    "power_drill",
    "allegro_hand",
    "shadow_dex_ee",
    "shadow_dexee"
]

def flip_tool_z(filepath):
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False
    
    worldbody = root.find("worldbody")
    if worldbody is None: return
    
    for body in worldbody.findall("body"):
        name = body.get("name", "")
        # The root body starts with tool_physical_ or act_ (in active_tools)
        if any(f"tool_physical_{t}" in name for t in tools_to_flip):
            quat_str = body.get("quat")
            if quat_str:
                w, x, y, z = map(float, quat_str.split())
                rot = R.from_quat([x, y, z, w])
                flip_z = R.from_euler('z', 180, degrees=True)
                new_rot = rot * flip_z
                nx, ny, nz, nw = new_rot.as_quat()
                
                new_quat_str = f"{nw:.7f} {nx:.7f} {ny:.7f} {nz:.7f}"
                body.set("quat", new_quat_str)
                changed = True
                print(f"Flipped Z by 180 for {name} in {filepath}")
    
    if changed:
        tree.write(filepath)

xmls = glob.glob("/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/**/*.xml", recursive=True)
for xml in xmls:
    filename = os.path.basename(xml)
    if any(filename == f"{t}.xml" for t in tools_to_flip):
        flip_tool_z(xml)
