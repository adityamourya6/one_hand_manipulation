#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import String

class ToolTFSync(Node):
    def __init__(self):
        super().__init__('tool_tf_sync')
        self.br = TransformBroadcaster(self)
        self.active_tool = "none" # can be 'none' or 'robotiq_2f85'
        
        self.subscription = self.create_subscription(
            String,
            '/active_tool',
            self.tool_cb,
            10
        )
        
        self.timer = self.create_timer(0.05, self.publish_tf)
        
    def tool_cb(self, msg):
        self.active_tool = msg.data
        self.get_logger().info(f"Active tool changed to: {self.active_tool}")

    def publish_tf(self):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.child_frame_id = 'robotiq_base_link'
        
        if self.active_tool == 'robotiq_2f85':
            # Attach to the robot's wrist with correct offset (fer_link8 is already at 0.107 from link7)
            t.header.frame_id = 'fer_link8'
            t.transform.translation.x = 0.0
            t.transform.translation.y = 0.0
            t.transform.translation.z = 0.0
            t.transform.rotation.x = 1.0
            t.transform.rotation.y = 0.0
            t.transform.rotation.z = 0.0
            t.transform.rotation.w = 0.0
        else:
            # Hide it away (matches the clean_tools_table location at 3.0, 3.0)
            t.header.frame_id = 'world'
            t.transform.translation.x = 3.0
            t.transform.translation.y = 3.0
            t.transform.translation.z = -0.375
            
            # ROS 2 TF quat is (x, y, z, w) -> (0, 0.707107, 0.707107, 0)
            t.transform.rotation.x = 0.0
            t.transform.rotation.y = 0.707107
            t.transform.rotation.z = 0.707107
            t.transform.rotation.w = 0.0
            
        self.br.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = ToolTFSync()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
