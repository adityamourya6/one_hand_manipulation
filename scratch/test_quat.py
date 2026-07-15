from scipy.spatial.transform import Rotation as R
import numpy as np

# Apply 0 1 0 0 (180X) to a vector along Y [0, 1, 0]
r = R.from_quat([1, 0, 0, 0]) # scipy format is x, y, z, w
v = np.array([0, 1, 0])
print("180X on Y axis:", r.apply(v))

# Apply 0 1 0 0 (180X) to a vector along X [1, 0, 0]
v2 = np.array([1, 0, 0])
print("180X on X axis:", r.apply(v2))
