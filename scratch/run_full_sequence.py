#!/usr/bin/env python3

import rclpy
import time
from rclpy.node import Node
from rclpy.action import ActionClient
from sensor_msgs.msg import JointState
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from mujoco_ros2_control_msgs.srv import SetWeld
from std_msgs.msg import String, Float64MultiArray
from builtin_interfaces.msg import Duration

class ChoreographyNode(Node):
    def __init__(self):
        super().__init__('choreography_node', parameter_overrides=[rclpy.Parameter('use_sim_time', value=True)])
        
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        self.weld_client = self.create_client(SetWeld, '/weld_plugin/set_weld')
        self.active_tool_pub = self.create_publisher(String, '/active_tool', 10)
        self.gripper_pub = self.create_publisher(Float64MultiArray, '/robotiq_gripper_controller/commands', 10)
        
        while not self.traj_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info('Waiting for trajectory server...')
        while not self.weld_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for weld service...')

    def toggle_weld(self, weld_name, active):
        req = SetWeld.Request()
        req.weld_name = weld_name
        req.active = active
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        res = future.result()
        if res.success:
            self.get_logger().info(f"Weld '{weld_name}' set to {active}.")
        else:
            self.get_logger().error(f"Failed to set weld '{weld_name}': {res.status_message}")
        return res.success

    def move_to_joint(self, target_joints, duration_sec=3):
        self.get_logger().info(f"Moving to joint configuration...")
        goal = FollowJointTrajectory.Goal()
        traj = JointTrajectory()
        traj.joint_names = [f'fer_joint{i}' for i in range(1, 8)]
        
        point = JointTrajectoryPoint()
        point.positions = target_joints
        point.time_from_start = Duration(sec=duration_sec, nanosec=0)
        
        traj.points.append(point)
        goal.trajectory = traj

        future = self.traj_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        
        if not goal_handle.accepted:
            self.get_logger().error("Trajectory goal rejected")
            return False
            
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        time.sleep(0.5)
        return True

    def tool_exchange(self, tool_name: str, attach: bool):
        msg = String()
        if attach:
            # Table -> Wrist
            self.toggle_weld(f"robot_to_tool_clean_{tool_name}", True)
            self.toggle_weld(f"tool_to_table_clean_{tool_name}", False)
            msg.data = tool_name
        else:
            # Wrist -> Table
            self.toggle_weld(f"tool_to_table_clean_{tool_name}", True)
            self.toggle_weld(f"robot_to_tool_clean_{tool_name}", False)
            msg.data = "none"
        self.active_tool_pub.publish(msg)

def main():
    rclpy.init()
    node = ChoreographyNode()
    
    poses = {
        "safe": [1.571, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785],
        "franka_pre": [0.796, 1.135, -0.055, -1.703, 0.166, 2.834, 1.399],
        "franka_dock": [0.739, 1.688, -0.013, -1.100, 0.037, 2.788, 1.491],
        "robotiq_pre": [0.852, 1.017, 0.020, -2.070, -0.314, 3.084, 1.962],
        "robotiq_dock": [0.863, 1.532, 0.011, -1.573, -0.305, 3.104, 1.954],
        "cobot_pre": [1.195, 0.981, -0.064, -2.274, -0.443, 3.266, 2.385],
        "cobot_dock": [1.204, 1.498, -0.054, -1.795, -0.342, 3.303, 2.324],
        "drill_pre": [-0.476, -1.306, 2.434, -2.203, 1.913, 2.412, 1.215],
        "drill_dock": [-0.929, -1.584, 2.803, -1.679, 1.905, 2.782, 1.077],
        "shadow_pre": [-0.567, -1.083, 2.752, -2.112, 1.632, 2.799, 1.534],
        "shadow_dock": [-0.613, -1.589, 2.805, -1.621, 1.770, 2.798, 1.539],
        "allegro_pre": [-0.380, -1.117, 2.763, -1.952, 1.289, 2.789, 2.103],
        "allegro_dock": [-0.424, -1.629, 2.791, -1.446, 1.400, 2.786, 2.135],
        "shadow2_pre": [-0.196, -1.270, 2.644, -1.622, 1.066, 2.593, 2.575],
        "shadow2_dock": [-0.404, -1.759, 2.777, -1.041, 0.859, 2.662, 2.794],
        "mock": [1.571, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]
    }
    
    tools_sequence = [
        ("robotiq_2f85", poses["robotiq_pre"], poses["robotiq_dock"]),
    ]

    time.sleep(1.0)
    
    node.get_logger().info("STARTING FULL 7-TOOL CHOREOGRAPHY")
    node.move_to_joint(poses["safe"], duration_sec=4)

    for tool_name, pre_pose, dock_pose in tools_sequence:
        node.get_logger().info(f"================ {tool_name.upper()} ================")
        
        node.get_logger().info(f"1. Pre-dock for {tool_name}")
        node.move_to_joint(pre_pose, duration_sec=3)
        
        node.get_logger().info(f"2. Dock for {tool_name}")
        node.move_to_joint(dock_pose, duration_sec=2)
        time.sleep(1.0)
        
        node.get_logger().info(f"3. PICK: Attaching {tool_name}")
        node.tool_exchange(tool_name, attach=True)
        
        # Do a mock task
        node.get_logger().info(f"Mock Task Execution with {tool_name}")
        node.move_to_joint(poses["mock"], duration_sec=2)
        
        # Close gripper
        if tool_name == "robotiq_2f85":
            node.get_logger().info("CLOSING GRIPPER...")
            gripper_cmd = Float64MultiArray()
            gripper_cmd.data = [0.8]
            node.gripper_pub.publish(gripper_cmd)
            time.sleep(2.0)
            
        node.move_to_joint(dock_pose, duration_sec=2)
        
        # Open gripper
        if tool_name == "robotiq_2f85":
            node.get_logger().info("OPENING GRIPPER...")
            gripper_cmd = Float64MultiArray()
            gripper_cmd.data = [0.0]
            node.gripper_pub.publish(gripper_cmd)
            time.sleep(2.0)
        
        node.get_logger().info("4. Extracting tool")
        node.move_to_joint(pre_pose, duration_sec=2)
        
        node.get_logger().info("5. SAFE TRANSITION")
        node.move_to_joint(poses["safe"], duration_sec=2)
        
        node.get_logger().info("6. Mock Task Execution")
        node.move_to_joint(poses["mock"], duration_sec=4)
        time.sleep(1.0)
        
        node.get_logger().info("7. SAFE TRANSITION")
        node.move_to_joint(poses["safe"], duration_sec=4)
        
        node.get_logger().info("8. Pre-dock to return tool")
        node.move_to_joint(pre_pose, duration_sec=3)
        
        node.get_logger().info("9. Dock to place tool")
        node.move_to_joint(dock_pose, duration_sec=2)
        time.sleep(1.0)
        
        node.get_logger().info(f"10. DROP: Releasing {tool_name}")
        node.tool_exchange(tool_name, attach=False)
        
        node.get_logger().info("11. Retreating")
        node.move_to_joint(pre_pose, duration_sec=2)
        
        node.get_logger().info("12. SAFE TRANSITION")
        node.move_to_joint(poses["safe"], duration_sec=2)

    node.get_logger().info("================ CHOREOGRAPHY COMPLETE ================")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
