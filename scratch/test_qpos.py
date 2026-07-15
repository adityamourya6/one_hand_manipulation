import mujoco

xml = """
<mujoco>
  <compiler inertiagrouprange="0 5"/>
  <worldbody>
    <body name="tool_physical_shadow_dexee" pos="0 0 0.1" quat="0 0 1 0">
      <freejoint/>
      <geom type="cylinder" size="0.05 0.2" pos="0 0 0.2"/>
    </body>
  </worldbody>
</mujoco>
"""
m = mujoco.MjModel.from_xml_string(xml)
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)

print("qpos:", d.qpos)
