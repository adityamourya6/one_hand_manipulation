import os
import re
import glob

search_dirs = [
    'src/one_hand_interface/config/tools',
    'src/one_hand_interface/config/tools/placed_tools',
    'src/one_hand_interface/config/tools/final_spooled_tools'
]

changed_files = 0

for d in search_dirs:
    for filepath in glob.glob(os.path.join(d, '*.xml')):
        if 'franka_hand.xml' in filepath:
            print(f"Skipping {filepath} (default franka arm)")
            continue
            
        with open(filepath, 'r') as f:
            content = f.read()
            
        lines = content.split('\n')
        new_lines = []
        in_spools = False
        changed = False
        
        for line in lines:
            if 'Dynamic Rectangular Spools' in line:
                in_spools = True
                new_lines.append(line)
                continue
                
            if in_spools:
                if '<geom type="box"' in line and ('group="2"' in line or 'material="black"' in line or 'contype="0"' in line):
                    if 'cylinder' in line or 'size="0.03 0.001 0.01"' in line or 'size="0.0300 0.0010 0.0100"' in line:
                        in_spools = False
                    else:
                        new_line = re.sub(r'pos="([-\d\.]+)\s+([-\d\.]+)\s+[-\d\.]+"', r'pos="\1 \2 0.01"', line)
                        if new_line != line:
                            line = new_line
                            changed = True
            
            new_lines.append(line)
            
        if changed:
            with open(filepath, 'w') as f:
                f.write('\n'.join(new_lines))
            changed_files += 1
            print(f"Updated {filepath}")

print(f"Total files updated: {changed_files}")
