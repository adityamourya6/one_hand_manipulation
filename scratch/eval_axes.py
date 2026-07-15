import numpy as np
from scipy.spatial.transform import Rotation as R

# link7
q_link7 = [0.3826834, 0.9238795, 0, 0] # x, y, z, w
r_link7 = R.from_quat(q_link7)
print("link7 X:", r_link7.apply([1, 0, 0]))
print("link7 Y:", r_link7.apply([0, 1, 0]))
print("link7 Z:", r_link7.apply([0, 0, 1]))

# relpose = 1 0 0 0
q_rel = [0, 0, 0, 1]
r_rel = R.from_quat(q_rel)

r_tool = r_link7 * r_rel

# adapter = 0 1 0 0
q_adapt = [1, 0, 0, 0]
r_adapt = r_tool * R.from_quat(q_adapt)
print("\nadapter X:", r_adapt.apply([1, 0, 0]))
print("adapter Y:", r_adapt.apply([0, 1, 0]))
print("adapter Z:", r_adapt.apply([0, 0, 1]))
