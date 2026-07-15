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

q_prev = [0, 0.7071068, -0.7071068, 0]
q_minus90z = [0.7071068, 0, 0, -0.7071068]
q_plus90z = [0.7071068, 0, 0, 0.7071068]

q_new1 = quat_mul(q_minus90z, q_prev)
print("minus 90Z * prev:", q_new1)

q_new2 = quat_mul(q_plus90z, q_prev)
print("plus 90Z * prev:", q_new2)

