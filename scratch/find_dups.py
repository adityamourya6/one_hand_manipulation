import os, re
tools_dir = 'src/one_hand_interface/config/tools/active_tools'
classes = {}
for file in os.listdir(tools_dir):
    if not file.endswith('.xml'): continue
    with open(os.path.join(tools_dir, file), 'r') as f:
        content = f.read()
    found = re.findall(r'<default[^>]*class="([^"]+)"', content)
    for c in found:
        if c in classes:
            print(f"DUPLICATE CLASS: {c} found in {file} and {classes[c]}")
        else:
            classes[c] = file
