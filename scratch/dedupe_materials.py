import glob
import re

files = glob.glob('src/one_hand_interface/config/tools/*.xml')

# We'll just prefix all materials and meshes with the filename to guarantee uniqueness
# Wait, if we prefix them, we also need to update the <geom material="..."> references!
# Actually, if they are exactly identical, we can just delete all but one definition!
# Let's extract ALL <material .../> and <mesh .../> lines, and deduplicate them globally.

import os

global_materials = set()
global_meshes = set()

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    # Find and delete duplicate materials
    def repl_mat(m):
        mat_str = m.group(0)
        mat_name = re.search(r'name="([^"]+)"', mat_str)
        if mat_name:
            name = mat_name.group(1)
            if name in global_materials:
                return f"<!-- duplicate material {name} removed -->"
            else:
                global_materials.add(name)
        return mat_str

    content = re.sub(r'<material\s+name="[^"]+"[^>]*/>', repl_mat, content)

    # Find and delete duplicate meshes
    def repl_mesh(m):
        mesh_str = m.group(0)
        mesh_name = re.search(r'name="([^"]+)"', mesh_str)
        if mesh_name:
            name = mesh_name.group(1)
            if name in global_meshes:
                return f"<!-- duplicate mesh {name} removed -->"
            else:
                global_meshes.add(name)
        return mesh_str

    content = re.sub(r'<mesh\s+name="[^"]+"[^>]*/>', repl_mesh, content)

    with open(filepath, 'w') as f:
        f.write(content)
        
    print(f"Processed {filepath}")

# We must also process panda.xml and kitchen_scene.xml to avoid duplicates between tools and the main robot!
for filepath in ['src/one_hand_interface/config/panda.xml', 'src/one_hand_interface/config/kitchen_scene.xml']:
    with open(filepath, 'r') as f:
        content = f.read()
    content = re.sub(r'<material\s+name="[^"]+"[^>]*/>', repl_mat, content)
    content = re.sub(r'<mesh\s+name="[^"]+"[^>]*/>', repl_mesh, content)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"Processed {filepath}")

