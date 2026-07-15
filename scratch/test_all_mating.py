#!/usr/bin/env python3

import rclpy
import time
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from mujoco_ros2_control_msgs.srv import SetWeld
from builtin_interfaces.msg import Duration

class ChoreographyNode(Node):
    def __init__(self):
        super().__init__('choreography_node', parameter_overrides=[rclpy.Parameter('use_sim_time', value=True)])
        
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        self.weld_client = self.create_client(SetWeld, '/weld_plugin/set_weld')
        
        self.get_logger().info('Waiting for trajectory server...')
        while not self.traj_client.wait_for_server(timeout_sec=2.0):
            self.get_logger().info('Still waiting for trajectory server...')
            
        self.get_logger().info('Trajectory server found. Waiting 15s for controller manager to fully activate...')
        time.sleep(15.0)
        
        self.get_logger().info('Waiting for weld service...')
        while not self.weld_client.wait_for_service(timeout_sec=2.0):
            self.get_logger().info('Still waiting for weld service...')

    def move_to_joint(self, positions, duration_sec=2.0):
        goal_msg = FollowJointTrajectory.Goal()
        trajectory = JointTrajectory()
        trajectory.joint_names = [f'fer_joint{i}' for i in range(1, 8)]
        
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=int(duration_sec), nanosec=int((duration_sec % 1) * 1e9))
        
        trajectory.points.append(point)
        goal_msg.trajectory = trajectory
        
        future = self.traj_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, future)
        
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Trajectory goal rejected')
            return False

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        return True

    def tool_exchange(self, tool_name, attach=True):
        req = SetWeld.Request()
        
        robot_weld = f"robot_to_tool_clean_{tool_name}"
        table_weld = f"tool_to_table_clean_{tool_name}"
        
        # 1. Enable new weld
        req.weld_name = robot_weld if attach else table_weld
        req.active = True
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        if not future.result() or not future.result().success:
            self.get_logger().error(f"Failed to set weld '{req.weld_name}'")

        # 2. Disable old weld
        req.weld_name = table_weld if attach else robot_weld
        req.active = False
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        if not future.result() or not future.result().success:
            self.get_logger().error(f"Failed to set weld '{req.weld_name}'")

def main(args=None):
    rclpy.init(args=args)
    node = ChoreographyNode()

    # Docking position pointing straight forward, using the standard resting pose to avoid collisions
    dock_pose = [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]

    node.get_logger().info("STARTING SIMPLIFIED MATING VERIFICATION")
    
    node.get_logger().info("Moving directly to the open docking area...")
    node.move_to_joint(dock_pose, duration_sec=5.0)
    time.sleep(2.0)
    
    tools_sequence = [
        "franka_hand",
        "robotiq_2f85",
        "cobot_pump",
        "power_drill",
        "shadow_dexee",
        "allegro_hand",
        "shadow_dex_ee"
    ]

    for tool in tools_sequence:
        node.get_logger().info(f"================ {tool.upper()} ================")
        
        node.get_logger().info(f"PICK: Attaching {tool}")
        node.tool_exchange(tool, attach=True)
        time.sleep(3.0)
        
        node.get_logger().info(f"DROP: Releasing {tool}")
        node.tool_exchange(tool, attach=False)
        time.sleep(2.0)

    node.get_logger().info("MATING SEQUENCE COMPLETE")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
