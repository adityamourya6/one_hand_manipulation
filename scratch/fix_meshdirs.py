import glob
import re
import os

files = glob.glob('src/one_hand_interface/config/tools/*.xml')

for filepath in files:
    with open(filepath, 'r') as f:
        content = f.read()

    # Find the meshdir
    meshdir_match = re.search(r'<compiler[^>]*meshdir="([^"]+)"', content)
    if meshdir_match:
        meshdir = meshdir_match.group(1)
        if meshdir.startswith('/'):
            print(f"Found absolute meshdir in {filepath}: {meshdir}")
            
            # Replace file="xyz" with file="meshdir/xyz"
            # We must be careful not to replace already absolute paths
            def replacer(match):
                filename = match.group(1)
                if not filename.startswith('/'):
                    return f'file="{os.path.join(meshdir, filename)}"'
                return match.group(0)
            
            new_content = re.sub(r'file="([^"]+)"', replacer, content)
            
            # Now remove the meshdir attribute from the compiler tag
            new_content = re.sub(r'meshdir="[^"]+"\s*', '', new_content)
            
            # If compiler tag is now empty (e.g. <compiler />), we can just leave it, or if it has other things it will keep them.
            
            with open(filepath, 'w') as f:
                f.write(new_content)
            print(f"Updated {filepath}")

