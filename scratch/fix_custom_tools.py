import os
import xml.etree.ElementTree as ET
import glob

workspace = "/home/mourya/one_hand_ws/src/one_hand_interface/config"

def fix_custom_tool(filepath):
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False

    for body in root.iter("body"):
        name = body.attrib.get("name", "")
        # Move the tool connector body up by 0.019
        if name in ["cobot_pump_tool_connector", "power_drill_tool_connector"]:
            pos = body.attrib.get("pos")
            if pos:
                parts = pos.split()
                if len(parts) == 3 and parts[2] == "-0.029":
                    body.attrib["pos"] = f"{parts[0]} {parts[1]} -0.01"
                    changed = True

    # Find the spacer geom (which is a cylinder at -0.024)
    # They are direct children of worldbody/body
    for geom in root.iter("geom"):
        pos = geom.attrib.get("pos")
        if pos:
            parts = pos.split()
            if len(parts) == 3 and parts[2] == "-0.024" and geom.attrib.get("type") == "cylinder":
                geom.attrib["pos"] = f"{parts[0]} {parts[1]} -0.005"
                changed = True

    if changed:
        tree.write(filepath, xml_declaration=True, encoding="utf-8")
        print(f"Fixed custom tool: {filepath}")

dirs_to_check = [
    os.path.join(workspace, "tools"),
    os.path.join(workspace, "tools", "active_tools"),
    os.path.join(workspace, "tools", "placed_tools"),
    os.path.join(workspace, "tools", "final_spooled_tools")
]

for d in dirs_to_check:
    for f in glob.glob(os.path.join(d, "*.xml")):
        if "cobot_pump" in f or "power_drill" in f:
            fix_custom_tool(f)

