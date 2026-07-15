import trimesh
import matplotlib.pyplot as plt
import numpy as np

# Load the base_link mesh
mesh = trimesh.load('src/mujoco_menagerie/wonik_allegro/assets/base_link.stl')

# We want a side view to see the "rectangle" the user is talking about.
# The user's image is a side view where fingers point down (-Z).
# The wrist rectangle is at the top.
# Let's project all vertices onto the X-Z plane.
vertices = mesh.vertices

# Plot X vs Z
plt.figure(figsize=(10, 10))
plt.scatter(vertices[:, 0], vertices[:, 2], s=1, alpha=0.5)

# Add grid and ticks every 5mm
plt.grid(True, which='both')
plt.xticks(np.arange(-0.04, 0.04, 0.005))
plt.yticks(np.arange(-0.1, 0.02, 0.01))

plt.xlabel('X coordinate')
plt.ylabel('Z coordinate')
plt.title('Side View (X-Z plane) of Allegro base_link')

# Save to file
plt.savefig('scratch/allegro_side_view.png')
print("Saved side view plot to scratch/allegro_side_view.png")
