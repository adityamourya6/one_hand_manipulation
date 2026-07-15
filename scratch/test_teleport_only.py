#!/usr/bin/env python3

import rclpy
import time
from rclpy.node import Node
from mujoco_ros2_control_msgs.srv import SetWeld

class TeleportOnlyNode(Node):
    def __init__(self):
        super().__init__('teleport_only_node', parameter_overrides=[rclpy.Parameter('use_sim_time', value=True)])
        
        self.weld_client = self.create_client(SetWeld, '/weld_plugin/set_weld')
        
        self.get_logger().info('Waiting for weld service...')
        while not self.weld_client.wait_for_service(timeout_sec=2.0):
            self.get_logger().info('Still waiting for weld service...')
        self.get_logger().info('Weld service is ready!')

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
    node = TeleportOnlyNode()

    node.get_logger().info("STARTING TELEPORT-ONLY MATING TEST")
    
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
        
        node.get_logger().info(f"ATTACHING {tool} to wrist...")
        node.tool_exchange(tool, attach=True)
        
        node.get_logger().info(f"Waiting 10 seconds...")
        time.sleep(10.0)
        
        node.get_logger().info(f"RELEASING {tool} back to table...")
        node.tool_exchange(tool, attach=False)
        time.sleep(1.0)

    node.get_logger().info("MATING SEQUENCE COMPLETE")
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
