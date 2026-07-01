import mujoco

xml = """
<mujoco>
  <asset>
    <!-- Use a dummy cylinder instead of STL so it compiles -->
  </asset>
  <worldbody>
    <body name="tool_physical_shadow_dexee" pos="0 0 0.1" quat="0 0 1 0">
      <freejoint/>
      <body name="hand_base">
        <!-- We'll simulate the mesh refquat using a body to see the final orientation -->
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

geom_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "mesh_frame")
print("Geom mat:\n", d.geom_xmat[0].reshape(3,3))

