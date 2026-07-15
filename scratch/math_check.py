from scipy.spatial.transform import Rotation as R

# MuJoCo format: w x y z
# So w=0, x=0, y=-0.7071068, z=0.7071068
# Scipy format: x y z w -> 0, -0.7071068, 0.7071068, 0
r = R.from_quat([0, -0.7071068, 0.7071068, 0])

print("Z-axis (adapter) points to:", r.apply([0, 0, 1]))
print("Y-axis (native UP) points to:", r.apply([0, 1, 0]))
print("X-axis points to:", r.apply([1, 0, 0]))
