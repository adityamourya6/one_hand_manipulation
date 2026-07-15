import re
import random

filepath = '/home/mourya/one_hand_ws/scratch/test_all_mating.py'
with open(filepath, 'r') as f:
    content = f.read()

# Fix the names in the tuples
content = content.replace('("drill",', '("power_drill",')
content = content.replace('("shadow_hand",', '("shadow_dex_ee",')
content = content.replace('("shadow_hand2",', '("shadow_dexee",')

# Randomize the sequence list
# We can just parse out the tools_sequence, shuffle it, and put it back.
# But it's easier to just add random.shuffle(tools_sequence) right after its definition
if "import random" not in content:
    content = content.replace("import time", "import time\nimport random")

if "random.shuffle(tools_sequence)" not in content:
    content = content.replace("time.sleep(0.2)", "random.shuffle(tools_sequence)\n    time.sleep(0.2)")

with open(filepath, 'w') as f:
    f.write(content)

print("Updated test_all_mating.py with correct names and randomization.")
