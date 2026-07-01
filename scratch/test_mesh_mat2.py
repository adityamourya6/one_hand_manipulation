import mujoco

xml = """
<mujoco>
  <asset>
  </asset>
  <worldbody>
    <body name="tool_physical_shadow_dexee" pos="0 0 0.1" quat="0 0.7071068 -0.7071068 0">
      <freejoint/>
      <body name="hand_base">
        <body name="mesh_frame" quat="1 -1 0 0">
           <geom type="box" size="0.1 0.1 0.1"/>
        </body>
      </body>
    </body>
  </worldbody>
</mujoco>
"""
m = mujoco.MjModel.from_xml_string(xml)
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)

print("Geom mat:\n", d.geom_xmat[0].reshape(3,3))

