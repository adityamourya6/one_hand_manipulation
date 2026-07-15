import os
import glob
import re

for filepath in glob.glob('src/one_hand_interface/config/tools/*.xml'):
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Check if there is an unclassed <default> block
    if '<default>' in content:
        tool_name = os.path.basename(filepath).replace('.xml', '')
        default_class = f"{tool_name}_default"
        
        # Replace <default> with <default class="...">
        content = content.replace('<default>', f'<default class="{default_class}">')
        
        # Now find the worldbody -> body and add childclass if not present
        body_start = content.find(f'<body name="tool_physical_{tool_name}"')
        if body_start != -1:
            body_end = content.find('>', body_start)
            body_tag = content[body_start:body_end+1]
            if 'childclass=' not in body_tag:
                new_body_tag = body_tag.replace('>', f' childclass="{default_class}">')
                content = content[:body_start] + new_body_tag + content[body_end+1:]
                
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed {filepath}")
