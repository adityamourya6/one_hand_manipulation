import rclpy
from sensor_msgs.msg import JointState

def cb(msg):
    names = [n for n in msg.name if "act_robotiq_2f85" in n]
    print("Found Robotiq joints:", names)
    rclpy.shutdown()

rclpy.init()
node = rclpy.create_node('get_tool_joints')
node.create_subscription(JointState, '/joint_states', cb, 1)
rclpy.spin(node)
