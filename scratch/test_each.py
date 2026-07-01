import mujoco
tools = [
    "franka_hand.xml",
    "allegro_hand.xml",
    "shadow_dex_ee.xml",
    "shadow_dexee.xml",
    "power_drill.xml",
    "cobot_pump.xml",
    "robotiq_2f85.xml"
]
for t in tools:
    print("Testing", t)
    try:
        # We can't load them standalone because they lack assets.
        # Let's create a dummy scene that includes placed_tools + ONE active_tool.
        scene_xml = f"""
        <mujoco>
            <include file="src/one_hand_interface/config/kitchen_scene.xml"/>
        </mujoco>
        """
        # wait, kitchen_scene ALREADY includes all of them!
        pass
    except Exception as e:
        print(e)
