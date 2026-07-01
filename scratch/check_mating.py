import rclpy
from rclpy.node import Node
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
import math
import sys

class MatingChecker(Node):
    def __init__(self):
        super().__init__('mating_checker')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.tools = [
            "clean_franka_hand",
            "clean_robotiq_2f85",
            "clean_cobot_pump",
            "clean_power_drill",
            "clean_shadow_dexee",
            "clean_allegro_hand",
            "clean_shadow_dex_ee"
        ]
        
        self.timer = self.create_timer(1.0, self.check_mating)
        self.get_logger().info("Mating Checker started. Will check if any tool is currently mated to fer_link7...")

    def check_mating(self):
        mated = False
        for tool in self.tools:
            try:
                # Check transform from link7 to the tool's root body
                t = self.tf_buffer.lookup_transform(
                    'fer_link7',
                    tool,
                    rclpy.time.Time())
                
                # Calculate distance
                dx = t.transform.translation.x
                dy = t.transform.translation.y
                dz = t.transform.translation.z
                dist = math.sqrt(dx**2 + dy**2 + dz**2)
                
                # If distance is close to the expected relpose (0.107m), it's mated
                if abs(dist - 0.107) < 0.05:
                    self.get_logger().info(f"SUCCESS: {tool} is currently correctly mated! (dist: {dist:.3f}m)")
                    mated = True
            except TransformException as ex:
                pass
                
def main():
    rclpy.init()
    node = MatingChecker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
