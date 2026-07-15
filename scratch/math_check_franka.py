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

def quat_inv(q):
    w, x, y, z = q
    return np.array([w, -x, -y, -z]) / np.dot(q, q)

q_robot_to_hand = np.array([0.9238795, 0, 0, -0.3826834])
q_robot_to_tool = np.array([0, 1, 0, 0])

q_tool_to_hand = quat_mul(quat_inv(q_robot_to_tool), q_robot_to_hand)
print(f"q_tool_to_hand: {q_tool_to_hand}")
