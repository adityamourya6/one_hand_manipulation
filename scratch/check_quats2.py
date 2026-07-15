from scipy.spatial.transform import Rotation as R

rot = R.from_euler('xyz', [90, 0, 0], degrees=True)
x,y,z,w = rot.as_quat()
print(f"Quat for [90, 0, 0]: {w:.7f} {x:.7f} {y:.7f} {z:.7f}")

