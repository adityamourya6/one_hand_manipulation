import os
import xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R

filepath = "/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/shadow_dexee.xml"
tree = ET.parse(filepath)
root = tree.getroot()
changed = False

worldbody = root.find("worldbody")
for body in worldbody.findall("body"):
    name = body.get("name", "")
    if "act_shadow_dexee_tool_physical_shadow_dexee" in name:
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
            print(f"Old quat: {quat_str}")
            print(f"New quat: {new_quat_str}")
            print(f"Flipped Z by 180 for {name}")

if changed:
    tree.write(filepath)
    print("Saved.")
