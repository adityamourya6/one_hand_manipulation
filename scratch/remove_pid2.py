import re

for filename in ['src/one_hand_interface/config/tools/shadow_dexee.xml']:
    with open(filename, 'r') as f:
        content = f.read()

    # Just remove ALL <plugin ... plugin="mujoco.pid" ... /> tags entirely regardless of newlines
    content = re.sub(r'<plugin[^>]*plugin="mujoco\.pid"[^>]*>', '', content, flags=re.DOTALL)
    
    with open(filename, 'w') as f:
        f.write(content)
    print(f"Scrubbed PID from {filename}")
