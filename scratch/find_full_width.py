import mujoco
import numpy as np

model = mujoco.MjModel.from_xml_path('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/dockable_tools/franka_hand.xml')
data = mujoco.MjData(model)
mujoco.mj_step(model, data)

min_y = float('inf')
max_y = float('-inf')

for i in range(model.ngeom):
    pos = data.geom_xpos[i]
    mat = data.geom_xmat[i].reshape(3, 3)
    geom_type = model.geom_type[i]
    
    # We will just roughly check the center positions of all geoms
    # Since we know the hand is roughly centered, the geoms with the largest Y will give us a good estimate
    # Let's get the bounding box of each geom
    
    if geom_type == mujoco.mjtGeom.mjGEOM_MESH:
        mesh_id = model.geom_dataid[i]
        vert_start = model.mesh_vertadr[mesh_id]
        vert_num = model.mesh_vertnum[mesh_id]
        verts = model.mesh_vert[vert_start:vert_start+vert_num]
        
        for v in verts:
            global_v = pos + mat @ v
            if global_v[1] < min_y: min_y = global_v[1]
            if global_v[1] > max_y: max_y = global_v[1]
    
    elif geom_type == mujoco.mjtGeom.mjGEOM_BOX:
        size = model.geom_size[i]
        for dx in [-1, 1]:
            for dy in [-1, 1]:
                for dz in [-1, 1]:
                    v = np.array([dx*size[0], dy*size[1], dz*size[2]])
                    global_v = pos + mat @ v
                    if global_v[1] < min_y: min_y = global_v[1]
                    if global_v[1] > max_y: max_y = global_v[1]

print(f"Max Width (Y-axis) of entire tool: {max_y - min_y}m (from {min_y} to {max_y})")
