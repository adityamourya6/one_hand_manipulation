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
q_180x = [0, 1, 0, 0]

# Pre-multiply
res = quat_mul(q_180x, q_native)
print("180x * native:", res)

# Try 180y
q_180y = [0, 0, 1, 0]
res_y = quat_mul(q_180y, q_native)
print("180y * native:", res_y)

