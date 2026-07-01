import mujoco, mujoco.viewer
with open('src/one_hand_interface/config/tools/shadow_dexee.xml', 'r') as f:
    xml = f.read()

xml = xml.replace('<mujoco model="shadow_dexee">', '<mujoco model="shadow_dexee"><visual><rgba haze="1 1 1 1"/></visual>')

model = mujoco.MjModel.from_xml_string(xml)
mujoco.viewer.launch(model)
