import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped

class JogNode(Node):
    def __init__(self):
        super().__init__('jog_node')
        self.pub = self.create_publisher(TwistStamped, '/servo_node/delta_twist_cmds', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.count = 0

    def timer_callback(self):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'fer_link0'
        # Move +Y and +X slightly to reach the tool at 0, 0.4
        msg.twist.linear.y = 0.1
        msg.twist.linear.x = 0.05
        # Pitch down 90 degrees? Or point forward?
        self.pub.publish(msg)
        self.count += 1
        if self.count > 30:
            raise SystemExit

rclpy.init()
node = JogNode()
try:
    rclpy.spin(node)
except SystemExit:
    pass
rclpy.shutdown()
