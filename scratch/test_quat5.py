import mujoco
import numpy as np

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
q_180y = [0, 0, 1, 0]

q_final_y = quat_mul(q_180y, q_native)

res_mx = np.zeros(3)
# Native palm is at -X. Let's see where -X ends up!
mujoco.mju_rotVecQuat(res_mx, [-1., 0., 0.], q_final_y)
print("180Y final:", q_final_y)
print("-X natively maps to:", res_mx)

q_180x = [0, 1, 0, 0]
q_final_x = quat_mul(q_180x, q_native)
res_mx_x = np.zeros(3)
mujoco.mju_rotVecQuat(res_mx_x, [-1., 0., 0.], q_final_x)
print("180X final:", q_final_x)
print("-X natively maps to:", res_mx_x)

