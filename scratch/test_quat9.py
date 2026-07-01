import mujoco
import numpy as np

# Let's test the combination of quaternions on Allegro hand!
# In allegro_hand.xml:
# root body has quat="0.9238795 0 0 0.3826834" natively.
# But master_rack_builder overrides the root quat!
# allegro_custom_adapter has quat="0 1 0 0"
# palm has quat="0 0 1 0"

# If master_rack_builder gives the root quat="0 0 0 1"
q_root = [0, 0, 0, 1]

# What is the orientation of the adapter?
q_adapter = [0, 1, 0, 0]
# Total adapter orientation = q_root * q_adapter
q_adapter_total = np.zeros(4)
mujoco.mju_mulQuat(q_adapter_total, q_root, q_adapter)

res_adapter_z = np.zeros(3)
mujoco.mju_rotVecQuat(res_adapter_z, [0, 0, 1], q_adapter_total)
print("Adapter Z maps to:", res_adapter_z)

# What is the orientation of the palm?
q_palm = [0, 0, 1, 0]
q_palm_total = np.zeros(4)
mujoco.mju_mulQuat(q_palm_total, q_root, q_palm)

res_palm_z = np.zeros(3)
mujoco.mju_rotVecQuat(res_palm_z, [0, 0, 1], q_palm_total)
print("Palm Z maps to:", res_palm_z)

res_palm_x = np.zeros(3)
mujoco.mju_rotVecQuat(res_palm_x, [-1, 0, 0], q_palm_total)
print("Palm Native -X maps to:", res_palm_x)

