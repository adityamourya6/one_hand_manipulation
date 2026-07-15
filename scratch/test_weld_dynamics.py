import mujoco
import numpy as np
m = mujoco.MjModel.from_xml_path("scratch/tiny.xml")
print("eq_data for weld:")
data = m.eq_data
# eq_data length is 11
print("anchor_1 (local to b1):", np.round(data[0:3], 4))
print("relpose_pos (b2 pos in b1 frame):", np.round(data[3:6], 4))
print("relpose_quat (b2 quat in b1 frame):", np.round(data[6:10], 4))
# Wait, MuJoCo eq_data structure for weld:
# [obj1, obj2, active, ...] wait no, m.eq_data is a flat array!
# actually mjModel eq_data is size neq * 11
# Let's print the whole array for the single equality
print(np.round(data, 4))
