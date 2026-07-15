xml_content = """<mujoco model="franka_hand">

  <default>
    <default class="act_franka_hand_franka_hand">
      <material specular="0.5" shininess="0.25" />
      <default class="act_franka_hand_franka_finger">
        <joint axis="0 1 0" type="slide" range="0 0.04" armature="0.1" damping="1" />
      </default>
      <default class="act_franka_hand_franka_fingertip_pad_collision_1">
        <geom type="box" size="0.0085 0.004 0.0085" pos="0 0.0055 0.0445" />
      </default>
      <default class="act_franka_hand_franka_fingertip_pad_collision_2">
        <geom type="box" size="0.003 0.002 0.003" pos="0.0055 0.002 0.05" />
      </default>
      <default class="act_franka_hand_franka_fingertip_pad_collision_3">
        <geom type="box" size="0.003 0.002 0.003" pos="-0.0055 0.002 0.05" />
      </default>
      <default class="act_franka_hand_franka_fingertip_pad_collision_4">
        <geom type="box" size="0.003 0.002 0.0035" pos="0.0055 0.002 0.0395" />
      </default>
      <default class="act_franka_hand_franka_fingertip_pad_collision_5">
        <geom type="box" size="0.003 0.002 0.0035" pos="-0.0055 0.002 0.0395" />
      </default>
    </default>
  </default>

  <asset>
    <material name="act_franka_hand_franka_white" rgba="1 1 1 1" />
    <material name="act_franka_hand_franka_off_white" rgba="0.901961 0.921569 0.929412 1" />
    <material name="act_franka_hand_franka_black" rgba="0.25 0.25 0.25 1" />
    <mesh name="act_franka_hand_franka_hand_c" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand.stl" />
    <mesh name="act_franka_hand_franka_hand_0" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_0.obj" />
    <mesh name="act_franka_hand_franka_hand_1" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_1.obj" />
    <mesh name="act_franka_hand_franka_hand_2" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_2.obj" />
    <mesh name="act_franka_hand_franka_hand_3" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_3.obj" />
    <mesh name="act_franka_hand_franka_hand_4" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/hand_4.obj" />

    <mesh name="act_franka_hand_franka_finger_0" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/finger_0.obj" />
    <mesh name="act_franka_hand_franka_finger_1" file="/home/mourya/one_hand_ws/src/mujoco_menagerie/franka_emika_panda/assets/finger_1.obj" />
  </asset>

  <worldbody>
    <body name="act_franka_hand_tool_physical_franka_hand" pos="3.0 2.3 0.15" quat="0.7071068 0.7071068 0 0">
      <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0" />
      <freejoint />
      <inertial mass="1.5" pos="0 0 -0.05" diaginertia="0.01 0.01 0.005" />

      <!-- Adapter Top geometry purely for flipping 180 degrees -->
      <body name="act_franka_hand_adapter_top" quat="0 1 0 0">
        <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0" />

        <!-- Hand Geometries straight from panda.xml -->
        <body name="act_franka_hand_hand" pos="0 0 0" quat="0.9238795 0 0 -0.3826834" childclass="act_franka_hand_franka_hand">
          <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0" />
          <inertial mass="0.73" pos="-0.01 0 0.03" diaginertia="0.001 0.0025 0.0017"/>
          <geom type="mesh" mesh="act_franka_hand_franka_hand_0" material="act_franka_hand_franka_off_white" contype="0" conaffinity="0" group="2" />
          <geom type="mesh" mesh="act_franka_hand_franka_hand_1" material="act_franka_hand_franka_black" contype="0" conaffinity="0" group="2" />
          <geom type="mesh" mesh="act_franka_hand_franka_hand_2" material="act_franka_hand_franka_black" contype="0" conaffinity="0" group="2" />
          <geom type="mesh" mesh="act_franka_hand_franka_hand_3" material="act_franka_hand_franka_white" contype="0" conaffinity="0" group="2" />
          <geom type="mesh" mesh="act_franka_hand_franka_hand_4" material="act_franka_hand_franka_off_white" contype="0" conaffinity="0" group="2" />
          <geom type="mesh" mesh="act_franka_hand_franka_hand_c" group="3" />

          <body name="act_franka_hand_left_finger" pos="0 0 0.0584">
            <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0" />
            <inertial mass="0.015" pos="0 0 0" diaginertia="2.375e-6 2.375e-6 7.5e-7"/>
            <joint name="act_franka_hand_finger_joint1" class="act_franka_hand_franka_finger"/>
            <geom type="mesh" mesh="act_franka_hand_franka_finger_0" material="act_franka_hand_franka_off_white" contype="0" conaffinity="0" group="2" />
            <geom type="mesh" mesh="act_franka_hand_franka_finger_1" material="act_franka_hand_franka_black" contype="0" conaffinity="0" group="2" />
            <geom type="mesh" mesh="act_franka_hand_franka_finger_0" group="3" />
            <geom class="act_franka_hand_franka_fingertip_pad_collision_1"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_2"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_3"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_4"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_5"/>
          </body>
          <body name="act_franka_hand_right_finger" pos="0 0 0.0584" quat="0 0 0 1">
            <geom type="sphere" size="0.001" mass="0.01" group="4" contype="0" conaffinity="0" rgba="0 0 0 0" />
            <inertial mass="0.015" pos="0 0 0" diaginertia="2.375e-6 2.375e-6 7.5e-7"/>
            <joint name="act_franka_hand_finger_joint2" class="act_franka_hand_franka_finger"/>
            <geom type="mesh" mesh="act_franka_hand_franka_finger_0" material="act_franka_hand_franka_off_white" contype="0" conaffinity="0" group="2" />
            <geom type="mesh" mesh="act_franka_hand_franka_finger_1" material="act_franka_hand_franka_black" contype="0" conaffinity="0" group="2" />
            <geom type="mesh" mesh="act_franka_hand_franka_finger_0" group="3" />
            <geom class="act_franka_hand_franka_fingertip_pad_collision_1"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_2"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_3"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_4"/>
            <geom class="act_franka_hand_franka_fingertip_pad_collision_5"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>

  <equality>
    <joint joint1="act_franka_hand_finger_joint1" joint2="act_franka_hand_finger_joint2" solimp="0.95 0.99 0.001" solref="0.005 1"/>
  </equality>

</mujoco>
"""

with open("/home/mourya/one_hand_ws/src/one_hand_interface/config/tools/active_tools/franka_hand.xml", "w") as f:
    f.write(xml_content)

print("franka_hand.xml updated successfully.")
