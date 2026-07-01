import numpy as np
import mujoco

def quat_mul(q1, q2):
    w1, x1, y1, z1 = q1
    w2, x2, y2, z2 = q2
    return np.array([
        w1*w2 - x1*x2 - y1*y2 - z1*z2,
        w1*x2 + x1*w2 + y1*z2 - z1*y2,
        w1*y2 - x1*z2 + y1*w2 + z1*x2,
        w1*z2 + x1*y2 - y1*x2 + z1*w2
    ])

q_native = [0.9238795, 0, 0, 0.3826834]
q_180x = [0, 1, 0, 0]
q_minus90z = [0.7071068, 0, 0, -0.7071068]

# Rotations are applied left-to-right on vectors, so quaternion multiply is q_outer * q_inner
q_combo = quat_mul(q_180x, q_minus90z)
print("180x * -90z:", q_combo)

q_final = quat_mul(q_combo, q_native)
print("180x * -90z * native:", q_final)

res_x = np.zeros(3)
res_y = np.zeros(3)
res_z = np.zeros(3)
mujoco.mju_rotVecQuat(res_x, [1., 0., 0.], q_final)
mujoco.mju_rotVecQuat(res_y, [0., 1., 0.], q_final)
mujoco.mju_rotVecQuat(res_z, [0., 0., 1.], q_final)
print("X axis maps to:", res_x)
print("Y axis maps to:", res_y)
print("Z axis maps to:", res_z)

