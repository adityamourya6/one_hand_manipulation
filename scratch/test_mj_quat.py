import mujoco
xml = """
<mujoco>
  <worldbody>
    <body name="test_body" pos="0 0 0" quat="0 0 1 0">
      <geom type="cylinder" size="0.05 0.2" pos="0 0 0.2" rgba="1 0 0 1"/>
    </body>
  </worldbody>
</mujoco>
"""
m = mujoco.MjModel.from_xml_string(xml)
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)
print("Geom global pos:", d.geom_xpos[0])
