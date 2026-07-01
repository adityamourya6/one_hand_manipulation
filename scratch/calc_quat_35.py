import numpy as np
def get_quat(deg):
    rad = np.radians(deg)
    w = np.cos(rad/2)
    z = np.sin(rad/2)
    return f"{w:.6f} 0 0 {z:.6f}"

print("3.5 deg:", get_quat(3.5))
print("4.0 deg:", get_quat(4.0))
