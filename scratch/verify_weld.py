import mujoco

xml = """
<mujoco>
  <worldbody>
    <body name="b1" pos="0 0 1">
      <freejoint/>
      <geom type="sphere" size="0.1"/>
    </body>
    <body name="b2" pos="1 0 0">
      <freejoint/>
      <geom type="sphere" size="0.1"/>
    </body>
  </worldbody>
  <equality>
    <weld name="w" body1="b1" body2="b2" relpose="0 0 0.107 0.9238795 0 0 -0.3826834"/>
  </equality>
</mujoco>
"""
m = mujoco.MjModel.from_xml_string(xml)
eq_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_EQUALITY, "w")
data = m.eq_data[eq_id*11 : eq_id*11 + 11]
print("Parsed relpose:", data[3:10])
