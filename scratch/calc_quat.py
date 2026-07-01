from scipy.spatial.transform import Rotation as R
import numpy as np

# hand orientation in mujoco: quat="0 1 0 0" (w, x, y, z)
# which is x=1, y=0, z=0, w=0 (180 deg around X axis)
r_hand = R.from_quat([1, 0, 0, 0])

# hand is attached to fer_link8 with rpy="0 0 -pi/4"
# This means: hand = fer_link8 * R_z(-pi/4)
# So fer_link8 = hand * R_z(pi/4)
r_z_45 = R.from_euler('z', np.pi/4)
r_fer_link8 = r_hand * r_z_45

print("fer_link8 quat (x,y,z,w):", r_fer_link8.as_quat())
