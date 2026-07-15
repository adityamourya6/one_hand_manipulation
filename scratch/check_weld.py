from scipy.spatial.transform import Rotation as R

# Current relpose quat: w=0, x=1, y=0, z=0
rot_weld = R.from_quat([1, 0, 0, 0]) # scipy is x, y, z, w

# We want to flip the tool 180 degrees around Z (the wrist approach axis)
flip_z = R.from_euler('z', 180, degrees=True)

# Compose (flip Z on top of current weld)
# Does the flip happen in the robot's local frame or tool's local frame?
# We want the tool to be rotated 180 around Z relative to the robot.
new_rot = rot_weld * flip_z

x, y, z, w = new_rot.as_quat()
print(f"New quat (w,x,y,z): {w:.7f} {x:.7f} {y:.7f} {z:.7f}")

