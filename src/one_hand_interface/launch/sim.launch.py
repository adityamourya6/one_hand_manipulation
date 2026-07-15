import os
import launch
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue, ParameterFile
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder

def launch_setup(context, *args, **kwargs):
    pkg_share = FindPackageShare("one_hand_interface")
    pkg_share_dir = get_package_share_directory("one_hand_interface")

    # Select scene file based on launch arguments
    collision_test = LaunchConfiguration("collision_test").perform(context)
    adapter_test = LaunchConfiguration("adapter_test").perform(context)
    
    if adapter_test.lower() in ("true", "1", "yes"):
        scene_file = os.path.join(pkg_share_dir, "config", "kitchen_scene_adapter_test.xml")
    elif collision_test.lower() in ("true", "1", "yes"):
        scene_file = os.path.join(pkg_share_dir, "config", "kitchen_scene_collision_test.xml")
    else:
        scene_file = os.path.join(pkg_share_dir, "config", "kitchen_scene.xml")

    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            PathJoinSubstitution([pkg_share, "urdf", "panda_mujoco.urdf.xacro"]),
        ]
    )
    robot_description_str = robot_description_content.perform(context)
    robot_description = {"robot_description": ParameterValue(value=robot_description_str, value_type=str)}

    parameters_file = PathJoinSubstitution([pkg_share, "config", "controllers.yaml"])

    nodes = []

    # Robot state publisher
    nodes.append(
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            output="both",
            parameters=[robot_description, {"use_sim_time": True}],
        )
    )

    tool_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            PathJoinSubstitution([pkg_share, "urdf", "external_tools", "standalone_robotiq_2f85.urdf.xacro"]),
        ]
    )
    tool_description_str = tool_description_content.perform(context)
    tool_description = {"robot_description": ParameterValue(value=tool_description_str, value_type=str)}

    # Robot state publisher for the tool
    nodes.append(
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="tool_state_publisher",
            output="both",
            parameters=[tool_description, {"use_sim_time": True}],
            remappings=[
                ("robot_description", "tool_description"),
                ("joint_states", "tool_joint_states"),
            ]
        )
    )

    # Joint state publisher for the tool (publishes default 0.0 for internal joints)
    nodes.append(
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='tool_joint_state_publisher',
            parameters=[{
                'source_list': ['/tool_joint_states_actual'],
                'zeros': {
                    'act_robotiq_2f85_left_driver_joint': 0.0,
                    'act_robotiq_2f85_right_spring_link_joint': 0.0090,
                    'act_robotiq_2f85_left_spring_link_joint': 0.0090,
                    'zeros.act_robotiq_2f85_right_coupler_joint': 0.0003,
                    'zeros.act_robotiq_2f85_left_coupler_joint': 0.0003
                }
            }],
            remappings=[
                ('robot_description', 'tool_description'),
                ('joint_states', 'tool_joint_states'),
            ]
        )
    )

    # Tool TF Sync node
    nodes.append(
        launch.actions.ExecuteProcess(
            cmd=["python3", "/home/mourya/one_hand_ws/scratch/tool_tf_sync.py", "--ros-args", "-p", "use_sim_time:=true"],
            output="both"
        )
    )

    # ros2_control node with MuJoCo
    nodes.append(
        Node(
            package="mujoco_ros2_control",
            executable="ros2_control_node",
            emulate_tty=True,
            output="both",
            parameters=[
                robot_description,
                {"use_sim_time": True},
                {"mujoco_model": scene_file},
                ParameterFile(parameters_file),
            ],
            remappings=[
                ("~/robot_description", "/robot_description"),
            ]
        )
    )

    # Controller spawners
    controllers_to_spawn = ["joint_state_broadcaster", "fer_arm_controller"]
        
    for controller in controllers_to_spawn:
        nodes.append(
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[controller],
                output="both",
            )
        )

    # Include MoveIt move_group
    moveit_config_share = get_package_share_directory("one_hand_moveit_config")
    nodes.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(moveit_config_share, "launch", "move_group.launch.py")
            ),
            launch_arguments={'use_sim_time': 'true'}.items()
        )
    )

    rviz_config_file = PathJoinSubstitution([pkg_share, "rviz", "view_robot.rviz"])

    moveit_config = (
        MoveItConfigsBuilder("fer", package_name="one_hand_moveit_config")
        .robot_description(file_path="/home/mourya/one_hand_ws/src/one_hand_interface/urdf/panda_mujoco_moveit.urdf.xacro")
        .to_moveit_configs()
    )

    # RViz node
    nodes.append(
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            output="log",
            arguments=["-d", rviz_config_file],
            parameters=[
                moveit_config.robot_description_semantic,
                moveit_config.robot_description_kinematics,
                {"use_sim_time": True}
            ],
            condition=launch.conditions.IfCondition(LaunchConfiguration("rviz")),
        )
    )

    return nodes

def generate_launch_description():
    return LaunchDescription(
        [
            SetEnvironmentVariable("LD_PRELOAD", "/home/mourya/one_hand_ws/scratch/libfastrtps_shim.so"),
            DeclareLaunchArgument(
                "rviz", default_value="true", description="Start RViz2 automatically with this launch file."
            ),
            DeclareLaunchArgument(
                "collision_test", default_value="false",
                description="Launch with a 10kg falling box above the robot arm to verify rigid body collisions."
            ),
            DeclareLaunchArgument(
                "adapter_test", default_value="false",
                description="Launch an isolated testing environment with only the bare robot arm and the new adapter."
            ),
            OpaqueFunction(function=launch_setup),
        ]
    )
