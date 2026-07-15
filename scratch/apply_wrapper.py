import glob
import re

tools_to_wrap = [
    'cobot_pump',
    'robotiq_2f85',
    'shadow_dexee',
    'allegro_hand',
    'shadow_dex_ee'
]

for tool in tools_to_wrap:
    filepath = f'/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/{tool}.xml'
    with open(filepath, 'r') as f:
        content = f.read()
    
    # If already wrapped, skip
    if 'name="flip_wrapper"' in content:
        continue

    # Find the end of inertial or freejoint to insert the wrapper
    # The root body has child elements. We want to wrap all children EXCEPT sphere, freejoint, inertial.
    # So we can just find the first body, geom, or site after inertial/freejoint.
    
    lines = content.split('\n')
    new_lines = []
    in_wrapper = False
    
    for i, line in enumerate(lines):
        if 'name="flip_wrapper"' in line:
            break
            
        if not in_wrapper:
            new_lines.append(line)
            # if we see custom_adapter or the first body of the tool
            if '<body name="act_' + tool + '_custom_adapter"' in line or 'name="' + tool + '_tool_connector"' in line or 'name="act_' + tool + '_custom_adapter"' in line or 'name="act_' + tool + '_base"' in line or 'name="act_' + tool + '_' + tool + '_tool_connector"' in line:
                # Insert wrapper BEFORE this line
                new_lines.pop() # remove it temporarily
                new_lines.append('      <body name="flip_wrapper" quat="0 1 0 0">')
                new_lines.append(line)
                in_wrapper = True
        else:
            if '</worldbody>' in line:
                # We need to close the wrapper before closing the root body
                # The line before </worldbody> is usually </body> (closing root body)
                # Let's insert the closing tag right before the closing root body tag
                pass
            new_lines.append(line)
            
    if in_wrapper:
        # Find the last </body> before </worldbody> and insert our closing tag there
        for j in range(len(new_lines)-1, -1, -1):
            if '</worldbody>' in new_lines[j]:
                # find the </body> before it
                for k in range(j-1, -1, -1):
                    if '</body>' in new_lines[k]:
                        new_lines.insert(k, '      </body>')
                        break
                break
                
        with open(filepath, 'w') as f:
            f.write('\n'.join(new_lines))
            
print("Successfully applied wrapper to remaining tools.")
