import mujoco
import numpy as np

q_test = [0, 0.7071068, -0.7071068, 0]
res = np.zeros(3)
mujoco.mju_rotVecQuat(res, [0., -1., 0.], q_test)
print("-Y maps to:", res)

res_z = np.zeros(3)
mujoco.mju_rotVecQuat(res_z, [0., 0., 1.], q_test)
print("Z maps to:", res_z)
