import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetPositionFK
from sensor_msgs.msg import JointState
from std_msgs.msg import Header

class FKEval(Node):
    def __init__(self):
        super().__init__('fk_eval')
        self.fk_client = self.create_client(GetPositionFK, '/compute_fk')
        self.fk_client.wait_for_service()
        
        self.sols = [
            [-0.391, -0.488, 2.695, -1.946, 0.295, 2.37, 2.135],
            [0.31, -1.379, 1.638, -1.85, 1.404, 1.687, 1.618],
            [1.447, 0.727, 0.977, -1.907, -0.758, 2.211, 2.798],
            [-1.046, -0.456, -2.897, -1.951, -0.156, 2.389, 2.43],
            [2.897, 0.532, -0.607, -1.938, 0.416, 2.344, 2.059]
        ]

    def eval_solutions(self):
        req = GetPositionFK.Request()
        req.header = Header(frame_id="world")
        req.fk_link_names = ["fer_link4", "fer_link6"]
        
        for idx, sol in enumerate(self.sols):
            js = JointState()
            js.name = [f'fer_joint{i}' for i in range(1, 8)]
            js.position = sol
            req.robot_state.joint_state = js
            
            future = self.fk_client.call_async(req)
            rclpy.spin_until_future_complete(self, future)
            res = future.result()
            
            # Print positions
            p4 = res.pose_stamped[0].pose.position
            p6 = res.pose_stamped[1].pose.position
            self.get_logger().info(f"Sol {idx} - Link4 Y: {p4.y:.3f}, Link6 Y: {p6.y:.3f} | Link6 X: {p6.x:.3f}")

def main():
    rclpy.init()
    node = FKEval()
    node.eval_solutions()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
