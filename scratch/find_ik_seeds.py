import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetPositionIK
from geometry_msgs.msg import PoseStamped, Quaternion, Point
from sensor_msgs.msg import JointState
import math
import random

class IKFinder(Node):
    def __init__(self):
        super().__init__('ik_finder')
        self.ik_client = self.create_client(GetPositionIK, '/compute_ik')
        while not self.ik_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('IK service not available, waiting again...')
        
    def find_solutions(self, x, y, z, qx, qy, qz, qw, num_samples=100):
        req = GetPositionIK.Request()
        req.ik_request.group_name = "fer_arm"
        req.ik_request.ik_link_name = "fer_link8"
        
        pose = PoseStamped()
        pose.header.frame_id = "world"
        pose.pose.position = Point(x=x, y=y, z=z)
        pose.pose.orientation = Quaternion(x=qx, y=qy, z=qz, w=qw)
        req.ik_request.pose_stamped = pose
        req.ik_request.avoid_collisions = True

        solutions = []
        
        for i in range(num_samples):
            # random seed
            seed = JointState()
            seed.name = [f'fer_joint{j}' for j in range(1, 8)]
            seed.position = [random.uniform(-2.8, 2.8) for _ in range(7)]
            req.ik_request.robot_state.joint_state = seed
            
            future = self.ik_client.call_async(req)
            rclpy.spin_until_future_complete(self, future)
            res = future.result()
            
            if res.error_code.val == 1:
                # got a solution!
                solutions.append(res.solution.joint_state)
        
        return solutions

def main():
    rclpy.init()
    node = IKFinder()
    sols = node.find_solutions(-0.675, 0.45, 0.65, 1.0, 0.0, 0.0, 0.0, 50)
    print(f"Found {len(sols)} unique IK solutions.")
    for idx, s in enumerate(sols[:5]):
        print(f"Sol {idx}: {[round(p, 3) for p in s.position]}")
    rclpy.shutdown()

if __name__ == '__main__':
    main()
