#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import tf2_ros
from geometry_msgs.msg import TransformStamped
import time
import math

class VerificationNode(Node):
    def __init__(self):
        super().__init__('verify_mating_node')
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.get_logger().info("Verification Node Started. Waiting for TF data...")

    def verify(self):
        # Wait a moment for TF buffer to fill
        time.sleep(2.0)
        
        try:
            # Check the transform from link7 to the attached tool
            # (In standard Franka, the flange is link8, but we weld to link7)
            # If the tool is attached in MoveIt, it might broadcast tf, or we check the weld.
            # We will also check the current position of link7 in world to see if it reached Z=0.483
            now = rclpy.time.Time()
            trans = self.tf_buffer.lookup_transform('world', 'link7', now, rclpy.duration.Duration(seconds=1.0))
            
            z_pos = trans.transform.translation.z
            self.get_logger().info(f"Current link7 Z-Height: {z_pos:.4f}")
            
            # The target was 0.483
            if abs(z_pos - 0.483) < 0.005:
                self.get_logger().info("[SUCCESS] Robot successfully reached the exact horizontal U-fork height (0.483)!")
            else:
                self.get_logger().error(f"[FAILED] Robot is at Z={z_pos:.4f}, expected ~0.483!")
                
            # Check orientation
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w
            self.get_logger().info(f"Current link7 Orientation (x,y,z,w): ({qx:.4f}, {qy:.4f}, {qz:.4f}, {qw:.4f})")
            
            # We expected qy=1.0 for the 180 Y-flip
            if abs(abs(qy) - 1.0) < 0.05:
                self.get_logger().info("[SUCCESS] Orientation matches the 180-degree Y-flip perfectly!")
            else:
                self.get_logger().error(f"[FAILED] Orientation does not match 180-degree Y-flip!")

        except Exception as e:
            self.get_logger().error(f"Could not get transform: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = VerificationNode()
    
    # Run verification once
    node.verify()
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
