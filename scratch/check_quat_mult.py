import numpy as np
from transforms3d.quaternions import qmult
# W X Y Z format for transforms3d
link7_world = np.array([0, -0.92387953, -0.38268343, 0])
relpose = np.array([0, 1, 0, 0]) # 180 deg around X
target_world = qmult(link7_world, relpose)
print("Target world quat (WXYZ):", target_world)
