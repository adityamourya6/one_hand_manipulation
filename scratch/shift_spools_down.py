import os
import re
import glob

# Paths to search
search_dirs = [
    'src/one_hand_interface/config/tools',
    'src/one_hand_interface/config/tools/placed_tools',
    'src/one_hand_interface/config/tools/final_spooled_tools'
]

# Regex to match the spool geoms
# Original: <geom type="box" size="0.02 0.0765 0.003" pos="0 0.1145 0.019" material="black" contype="0" conaffinity="0" group="2"/>
# We want to match: pos="0 (\-?[0-9\.]+) 0.019" and replace with pos="0 \1 0.01"
spool_pattern = re.compile(r'(<geom type="box" size="0\.02 [0-9\.]+ 0\.003" pos="0 (\-?[0-9\.]+) )0\.019(" material="black" contype="0" conaffinity="0" group="2"/>)')

total_files = 0
changed_files = 0

for d in search_dirs:
    for filepath in glob.glob(os.path.join(d, '*.xml')):
        if 'franka_hand.xml' in filepath:
            print(f"Skipping {filepath} (default franka arm)")
            continue
            
        with open(filepath, 'r') as f:
            content = f.read()
            
        if 'Dynamic Rectangular Spools' in content:
            new_content = spool_pattern.sub(r'\g<1>0.01\3', content)
            if new_content != content:
                with open(filepath, 'w') as f:
                    f.write(new_content)
                changed_files += 1
                print(f"Updated {filepath}")
        
print(f"Total files updated: {changed_files}")
