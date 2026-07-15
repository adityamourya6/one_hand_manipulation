import os
import xml.etree.ElementTree as ET
import glob

workspace = "/home/mourya/one_hand_ws/src/one_hand_interface/config"
scratch = "/home/mourya/one_hand_ws/scratch"

def fix_tool_xml(filepath):
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False

    is_shadow = "shadow" in filepath.lower()

    for body in root.iter("body"):
        name = body.attrib.get("name", "")
        
        # 1. Fix adapter
        if "adapter" in name and ("custom" in name or "male_base" in name):
            if "quat" in body.attrib:
                del body.attrib["quat"]
                changed = True

        # 2. Fix tool connector
        if "connector" in name or (name == "base" and "robotiq" in filepath.lower()):
            if is_shadow:
                if body.attrib.get("quat") != "0 1 0 0":
                    body.attrib["quat"] = "0 1 0 0"
                    changed = True
            else:
                if "quat" in body.attrib:
                    # If it's a 180 flip on Y, remove it
                    if body.attrib["quat"] == "0 1 0 0":
                        del body.attrib["quat"]
                        changed = True

    if changed:
        tree.write(filepath, xml_declaration=True, encoding="utf-8")
        print(f"Fixed tool: {filepath}")


def fix_welds(filepath):
    if not os.path.exists(filepath):
        return
    tree = ET.parse(filepath)
    root = tree.getroot()
    changed = False

    for eq in root.iter("equality"):
        for weld in eq.iter("weld"):
            if "solref" not in weld.attrib or weld.attrib["solref"] != "0.005 1":
                weld.attrib["solref"] = "0.005 1"
                changed = True
            if "solimp" not in weld.attrib or weld.attrib["solimp"] != "0.95 0.99 0.001":
                weld.attrib["solimp"] = "0.95 0.99 0.001"
                changed = True

    if changed:
        # Preserve <mujoco model="..."> which ET.write tends to drop if not handled
        tree.write(filepath, xml_declaration=False, encoding="utf-8")
        print(f"Fixed welds in: {filepath}")

if __name__ == "__main__":
    # Fix tools in active_tools, placed_tools, and tools
    dirs_to_check = [
        os.path.join(workspace, "tools"),
        os.path.join(workspace, "tools", "active_tools"),
        os.path.join(workspace, "tools", "placed_tools")
    ]
    
    for d in dirs_to_check:
        for f in glob.glob(os.path.join(d, "*.xml")):
            if "franka_hand.xml" in f or "adapter_assets.xml" in f:
                continue # Skip franka_hand as it is the default
            fix_tool_xml(f)

    # Fix welds in all potential scenes
    scenes = [
        os.path.join(workspace, "kitchen_scene.xml"),
        os.path.join(workspace, "kitchen_scene_adapter_test.xml"),
        os.path.join(workspace, "kitchen_scene_collision_test.xml"),
        os.path.join(scratch, "test_all_mates.xml"),
        os.path.join(scratch, "test_mate.xml")
    ]
    for s in scenes:
        fix_welds(s)
    
    print("All fixes applied successfully.")
