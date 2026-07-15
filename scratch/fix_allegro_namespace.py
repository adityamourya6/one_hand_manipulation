import os

file_path = '/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/allegro_hand.xml'

with open(file_path, 'r') as f:
    content = f.read()

# Fix the duplicate default class definitions by namespacing them
content = content.replace('class="visual"', 'class="allegro_visual"')
content = content.replace('class="collision"', 'class="allegro_collision"')

with open(file_path, 'w') as f:
    f.write(content)
print("Namespaced allegro_hand.xml visual and collision classes to avoid collision with panda.xml")
