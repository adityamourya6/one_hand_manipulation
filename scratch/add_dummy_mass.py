import os, re

output_dir = 'src/one_hand_interface/config/tools/active_tools'

dummy_mass_injection = r'\1\n        <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0"/>'

for filename in os.listdir(output_dir):
    if not filename.endswith('.xml'): continue
    
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'r') as f:
        content = f.read()
        
    content = re.sub(r'(<body[^>]*>)', dummy_mass_injection, content)
    
    with open(filepath, 'w') as f:
        f.write(content)
