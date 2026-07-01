#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from one_hand_msgs.srv import SetWeld
import time

class MateCleanToolsNode(Node):
    def __init__(self):
        super().__init__('mate_clean_tools_node')
        
        self.weld_client = self.create_client(SetWeld, '/mujoco_server/set_weld')
        while not self.weld_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('weld service not available, waiting again...')
            
    def toggle_weld(self, weld_name, active):
        req = SetWeld.Request()
        req.weld_name = weld_name
        req.active = active
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        res = future.result()
        if res.success:
            self.get_logger().info(f"Successfully set weld '{weld_name}' to {'active' if active else 'inactive'}.")
        else:
            self.get_logger().error(f"Failed to set weld '{weld_name}': {res.status_message}")
        return res.success

def main():
    rclpy.init()
    node = MateCleanToolsNode()
    
    node.get_logger().info("Starting clean tools mating sequence in 3 seconds...")
    time.sleep(3)
    
    # --- MATE FRANKA HAND ---
    node.get_logger().info("=== Mating Franka Hand ===")
    node.toggle_weld("tool_to_table_clean_franka_hand", False)
    node.toggle_weld("robot_to_tool_clean_franka_hand", True)
    
    time.sleep(5)
    
    node.get_logger().info("=== Unmating Franka Hand ===")
    node.toggle_weld("robot_to_tool_clean_franka_hand", False)
    node.toggle_weld("tool_to_table_clean_franka_hand", True)
    
    time.sleep(3)
    
    # --- MATE ROBOTIQ 2F-85 ---
    node.get_logger().info("=== Mating Robotiq 2F-85 ===")
    node.toggle_weld("tool_to_table_clean_robotiq_2f85", False)
    node.toggle_weld("robot_to_tool_clean_robotiq_2f85", True)
    
    time.sleep(5)
    
    node.get_logger().info("=== Unmating Robotiq 2F-85 ===")
    node.toggle_weld("robot_to_tool_clean_robotiq_2f85", False)
    node.toggle_weld("tool_to_table_clean_robotiq_2f85", True)
    
    node.get_logger().info("Sequence complete!")
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
