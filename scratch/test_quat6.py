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

q_180y = [0, 0, 1, 0]
q_180x = [0, 1, 0, 0]

res = np.zeros(3)
mujoco.mju_rotVecQuat(res, [-1., 0., 0.], q_180y)
print("-X with 180Y:", res)

res2 = np.zeros(3)
mujoco.mju_rotVecQuat(res2, [-1., 0., 0.], q_180x)
print("-X with 180X:", res2)

q_180y_minus90z = quat_mul(q_180y, [0.7071068, 0, 0, -0.7071068])
res3 = np.zeros(3)
mujoco.mju_rotVecQuat(res3, [-1., 0., 0.], q_180y_minus90z)
print("-X with 180Y * -90Z:", res3)

q_180x_minus90z = quat_mul(q_180x, [0.7071068, 0, 0, -0.7071068])
res4 = np.zeros(3)
mujoco.mju_rotVecQuat(res4, [-1., 0., 0.], q_180x_minus90z)
print("-X with 180X * -90Z:", res4)

