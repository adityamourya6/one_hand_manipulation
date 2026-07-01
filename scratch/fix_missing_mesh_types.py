import os
import re

tools_dir = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools'

for filename in os.listdir(tools_dir):
    if not filename.endswith('.xml'):
        continue
    filepath = os.path.join(tools_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()
    
    # We want to find <geom ...> tags that have a mesh="..." attribute
    # but lack a type="..." attribute, and inject type="mesh" into them.
    # We can do this safely with regex:
    
    # Match any <geom ... mesh=... > that doesn't have type=
    def replacer(match):
        tag = match.group(0)
        if ' type=' not in tag:
            # Inject type="mesh" right after <geom
            return tag.replace('<geom', '<geom type="mesh"', 1)
        return tag
    
    # Matches <geom followed by anything until >
    # Using re.sub with a callback
    new_content = re.sub(r'<geom\s+[^>]*mesh=[^>]*>', replacer, content)
    
    if new_content != content:
        with open(filepath, 'w') as f:
            f.write(new_content)
        print(f"Fixed missing type='mesh' in {filename}")

