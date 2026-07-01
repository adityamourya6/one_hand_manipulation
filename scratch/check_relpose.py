import mujoco
import numpy as np

# Let's test what relpose="0 0 0.107 0 1 0 0" does
m = mujoco.MjModel.from_xml_string("""
<mujoco>
    <worldbody>
        <body name="b1" pos="0 0 1" quat="0 0.9238795 0.3826834 0">
            <geom type="box" size="0.1 0.1 0.1" />
        </body>
        <body name="b2" pos="0 0 0">
            <geom type="box" size="0.1 0.1 0.1" />
            <freejoint/>
        </body>
    </worldbody>
    <equality>
        <weld body1="b1" body2="b2" relpose="0 0 0.107 0 1 0 0" active="false"/>
    </equality>
</mujoco>
""")
print(m.eq_data[0:7])
