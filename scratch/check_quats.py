from scipy.spatial.transform import Rotation as R

def print_quat(q_str, name):
    w, x, y, z = map(float, q_str.split())
    rot = R.from_quat([x, y, z, w])
    print(f"--- {name} ---")
    print(f"Quat (w,x,y,z): {w}, {x}, {y}, {z}")
    print(f"Euler (xyz): {rot.as_euler('xyz', degrees=True)}")

print_quat("0 0 0.707107 0.707107", "Original (All tools)")
print_quat("-0.7071068 0.7071068 0 0", "My flipped version")

# What if we want to rotate the Original by 180 around Z (in world frame)?
rot_orig = R.from_quat([0, 0.707107, 0.707107, 0])
flip_z_world = R.from_euler('z', 180, degrees=True)
rot_flipped_world = flip_z_world * rot_orig
x,y,z,w = rot_flipped_world.as_quat()
print(f"--- Flipped Z (world frame) ---")
print(f"Quat (w,x,y,z): {w}, {x}, {y}, {z}")
print(f"Euler (xyz): {rot_flipped_world.as_euler('xyz', degrees=True)}")

