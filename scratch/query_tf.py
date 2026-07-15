import rclpy
from rclpy.node import Node
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

def main():
    rclpy.init()
    node = Node('tf2_listener')
    tf_buffer = Buffer()
    tf_listener = TransformListener(tf_buffer, node)
    
    for i in range(10):
        rclpy.spin_once(node, timeout_sec=0.1)
        try:
            t = tf_buffer.lookup_transform('world', 'fer_link8', rclpy.time.Time())
            print(f"fer_link8 is at: X={t.transform.translation.x}, Y={t.transform.translation.y}, Z={t.transform.translation.z}")
            break
        except TransformException as ex:
            pass
    node.destroy_node()
    rclpy.shutdown()
main()
