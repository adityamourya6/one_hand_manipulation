import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetPositionIK
from moveit_msgs.msg import PositionIKRequest
from geometry_msgs.msg import PoseStamped
import math

class IKTester(Node):
    def __init__(self):
        super().__init__('ik_tester')
        self.cli = self.create_client(GetPositionIK, '/compute_ik')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = GetPositionIK.Request()
    
    def test_ik(self):
        self.req.ik_request.group_name = 'panda_arm'
        # Set a test pose: at X=-0.25, Y=0.5, Z=0.15
        pose = PoseStamped()
        pose.header.frame_id = 'world'
        pose.pose.position.x = -0.25
        pose.pose.position.y = 0.5
        pose.pose.position.z = 0.4 # Pre-grasp height
        # Orientation pointing down
        pose.pose.orientation.x = 1.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = 0.0
        pose.pose.orientation.w = 0.0
        
        self.req.ik_request.pose_stamped = pose
        self.req.ik_request.timeout.sec = 2
        
        future = self.cli.call_async(self.req)
        rclpy.spin_until_future_complete(self, future)
        response = future.result()
        if response.error_code.val == 1:
            print("IK Solution found!")
            print(response.solution.joint_state.position)
        else:
            print(f"IK Failed with error code: {response.error_code.val}")

def main():
    rclpy.init()
    tester = IKTester()
    tester.test_ik()
    tester.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
