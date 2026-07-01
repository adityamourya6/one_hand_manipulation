import glob

files = glob.glob('/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/*.xml')
for file_path in files:
    if 'adapter_assets.xml' in file_path: continue
    with open(file_path, 'r') as f:
        content = f.read()
    
    if '<include file="adapter_assets.xml"' in content:
        # replace with empty
        new_content = "\n".join([line for line in content.split("\n") if '<include file="adapter_assets.xml"' not in line])
        with open(file_path, 'w') as f:
            f.write(new_content)
        print(f"Stripped duplicate include from {file_path}")
