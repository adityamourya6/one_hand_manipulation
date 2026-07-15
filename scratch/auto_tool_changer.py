#!/usr/bin/env python3

import rclpy
import sys
import time
import subprocess
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from rclpy.action import ActionClient
from mujoco_ros2_control_msgs.srv import SetWeld

class AutoToolChanger(Node):
    def __init__(self):
        super().__init__('auto_tool_changer', parameter_overrides=[rclpy.Parameter('use_sim_time', value=True)])
        
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        while not self.traj_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info('Waiting for /fer_arm_controller/follow_joint_trajectory server...')

        self.weld_client = self.create_client(SetWeld, '/mujoco_ros2_control_node/set_weld')
        while not self.weld_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /mujoco_ros2_control_node/set_weld service...')

        self.tf_broadcaster = TransformBroadcaster(self)
        self.timer = self.create_timer(0.05, self.publish_tfs)

        self.active_tool = None
        self.tools = ["franka_hand", "allegro_hand", "shadow_dex_ee", "shadow_dexee", "power_drill", "cobot_pump", "robotiq_2f85"]
        
        # Approximate rack positions
        self.rack_poses = {
            "franka_hand": (-0.59, -0.2, 0.533),
            "allegro_hand": (-0.59, -0.4, 0.533),
            "shadow_dex_ee": (-0.59, -0.6, 0.533),
            "shadow_dexee": (-0.59, -0.8, 0.533),
            "power_drill": (-0.59, -1.0, 0.533),
            "cobot_pump": (-0.59, -1.2, 0.533),
            "robotiq_2f85": (-0.59, -1.4, 0.533)
        }

    def publish_tfs(self):
        for tool in self.tools:
            t = TransformStamped()
            t.header.stamp = self.get_clock().now().to_msg()
            t.child_frame_id = f"tool_physical_{tool}"
            
            if tool == self.active_tool:
                # Attached to robot wrist
                t.header.frame_id = "fer_link7"
                t.transform.translation.x = 0.0
                t.transform.translation.y = 0.0
                t.transform.translation.z = 0.107
                t.transform.rotation.w = 1.0
            else:
                # On the rack
                t.header.frame_id = "world"
                rx, ry, rz = self.rack_poses.get(tool, (0.0, 0.0, -5.0))
                t.transform.translation.x = rx
                t.transform.translation.y = ry
                t.transform.translation.z = rz
                t.transform.rotation.w = 1.0
                
            self.tf_broadcaster.sendTransform(t)

    def toggle_weld(self, weld_name, active):
        req = SetWeld.Request()
        req.weld_name = weld_name
        req.active = active
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        res = future.result()
        return res.success

    def move_arm(self, positions):
        goal = FollowJointTrajectory.Goal()
        traj = JointTrajectory()
        traj.joint_names = ['fer_joint1', 'fer_joint2', 'fer_joint3', 'fer_joint4', 'fer_joint5', 'fer_joint6', 'fer_joint7']
        point = JointTrajectoryPoint()
        
        point.positions = positions
        point.time_from_start.sec = 2
        traj.points.append(point)
        goal.trajectory = traj
        
        future = self.traj_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()
        if not goal_handle.accepted:
            return False
            
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        return True

    def move_to_swap_zone(self):
        # Point towards the rack/table gap (-135 degrees)
        return self.move_arm([-2.356, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785])

    def move_to_home(self):
        return self.move_arm([0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785])

    def equip_tool(self, tool_name):
        self.get_logger().info(f"--- MOVING TO SWAP ZONE ---")
        self.move_to_swap_zone()
        time.sleep(1.0)
        
        self.get_logger().info(f"--- AUTO REPLACING END EFFECTOR WITH: {tool_name} ---")
        
        # Detach old tool
        if self.active_tool:
            self.toggle_weld(f"robot_to_tool_{self.active_tool}", False)
            self.toggle_weld(f"tool_to_rack_{self.active_tool}", True)
            
        # Attach new tool
        self.toggle_weld(f"tool_to_rack_{tool_name}", False)
        self.toggle_weld(f"robot_to_tool_{tool_name}", True)
        
        self.active_tool = tool_name
        time.sleep(1.0) # Give physics a moment to settle
        
        self.get_logger().info(f"--- RETURNING TO HOME ---")
        self.move_to_home()


def main():
    rclpy.init()
    node = AutoToolChanger()
    
    time.sleep(1.0)
    rclpy.spin_once(node, timeout_sec=0.5)

    # Move to a safe location above the rack
    node.move_to_home()
    time.sleep(1)

    tools = ["franka_hand", "allegro_hand", "shadow_dex_ee", "robotiq_2f85", "power_drill"]
    
    for tool in tools:
        node.equip_tool(tool)
        
        # Move down to show manipulation
        node.move_arm([0.0, 0.0, 0.0, -1.57, 0.0, 1.57, 0.785])
        time.sleep(1)
        
        # Move back to safe high
        node.move_to_home()
        time.sleep(1)
        
    node.get_logger().info("Sequence Complete!")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
