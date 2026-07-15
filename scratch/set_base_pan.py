import re

with open('scratch/test_all_mating.py', 'r') as f:
    lines = f.readlines()

out_lines = []
for line in lines:
    if '": [' in line and 'poses = {' not in line:
        # It's a pose line, e.g., "safe": [-1.916, -1.749, ...],
        m = re.search(r'(\s*"[^"]+":\s*\[)[^,]+(.*)', line)
        if m:
            out_lines.append(f"{m.group(1)}-1.57{m.group(2)}\n")
        else:
            out_lines.append(line)
    else:
        out_lines.append(line)

with open('scratch/test_all_mating.py', 'w') as f:
    f.writelines(out_lines)

print("Base pan set to -1.57 for all poses.")
