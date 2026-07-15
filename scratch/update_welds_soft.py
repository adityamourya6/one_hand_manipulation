import xml.etree.ElementTree as ET

xml_path = "src/one_hand_interface/config/kitchen_scene.xml"
tree = ET.parse(xml_path)
root = tree.getroot()

# Find equality block
equality = root.find("equality")

tools = [
    "franka_hand",
    "robotiq_2f85",
    "cobot_pump",
    "power_drill",
    "shadow_dexee",
    "allegro_hand",
    "shadow_dex_ee"
]

# Create soft welds for each tool
for tool in tools:
    table_weld_name = f"tool_to_table_clean_{tool}"
    robot_weld_name = f"robot_to_tool_clean_{tool}"
    
    # We find the existing welds to get body1 and body2
    table_weld = None
    robot_weld = None
    for w in equality.findall("weld"):
        if w.get("name") == table_weld_name:
            table_weld = w
        elif w.get("name") == robot_weld_name:
            robot_weld = w
            
    if table_weld is not None:
        # Create table soft weld
        soft_table = ET.Element("weld")
        soft_table.set("name", f"tool_to_table_soft_clean_{tool}")
        soft_table.set("body1", table_weld.get("body1"))
        soft_table.set("body2", table_weld.get("body2"))
        soft_table.set("active", "false")
        soft_table.set("solref", "0.5 1")
        soft_table.set("solimp", "0.9 0.95 0.001")
        
        # Insert it after the existing table weld
        equality.insert(list(equality).index(table_weld) + 1, soft_table)

    if robot_weld is not None:
        # Create robot soft weld
        soft_robot = ET.Element("weld")
        soft_robot.set("name", f"robot_to_tool_soft_clean_{tool}")
        soft_robot.set("body1", robot_weld.get("body1"))
        soft_robot.set("body2", robot_weld.get("body2"))
        soft_robot.set("relpose", robot_weld.get("relpose"))
        soft_robot.set("active", "false")
        soft_robot.set("solref", "0.5 1")
        soft_robot.set("solimp", "0.9 0.95 0.001")
        
        # Insert it after the existing robot weld
        equality.insert(list(equality).index(robot_weld) + 1, soft_robot)

# Add contact exclude block
contact = ET.Element("contact")
for tool in tools:
    exclude = ET.Element("exclude")
    exclude.set("body1", "link7")
    exclude.set("body2", f"act_{tool}_tool_physical_{tool}")
    contact.append(exclude)

root.insert(list(root).index(equality), contact)

# Write back
tree.write(xml_path, encoding="utf-8", xml_declaration=False)
