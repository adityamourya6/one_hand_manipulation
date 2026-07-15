import mujoco
import numpy as np

xml = """
<mujoco>
  <compiler inertiagrouprange="0 5"/>
  <worldbody>
    <body name="tool_physical_shadow_dexee" pos="0 0 0.1" quat="0 0 1 0">
      <freejoint/>
      <body name="shadow_ee_adapter_male_base" pos="0 0 0">
        <geom type="cylinder" size="0.05 0.05" pos="0 0 0"/>
      </body>
      <body name="shadow_dexee_tool_connector" pos="0 0 0.027">
        <body name="hand_base">
          <geom name="hand_base_CollisionGeom_1" type="cylinder" size="0.08" fromto="0 0 -0.01 0 0 0.195"/>
        </body>
      </body>
    </body>
  </worldbody>
</mujoco>
"""
m = mujoco.MjModel.from_xml_string(xml)
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)

geom_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "hand_base_CollisionGeom_1")
print("Geom pos:", d.geom_xpos[geom_id])
print("Geom mat:\n", d.geom_xmat[geom_id].reshape(3,3))

