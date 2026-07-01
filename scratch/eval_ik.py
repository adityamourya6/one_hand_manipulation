import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from control_msgs.action import FollowJointTrajectory
from rclpy.action import ActionClient
import time
from builtin_interfaces.msg import Duration
from tf2_ros import Buffer, TransformListener

class IKEval(Node):
    def __init__(self):
        super().__init__('ik_eval')
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        self.traj_client.wait_for_server()
        
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.sols = [
            [0.291, -1.757, 1.403, -1.849, 1.707, 1.361, 1.614],
            [2.678, 0.473, -0.369, -1.948, 0.24, 2.379, 2.171],
            [2.178, 0.448, 0.157, -1.953, -0.1, 2.393, 2.393],
            [1.495, 0.682, 0.914, -1.914, -0.692, 2.244, 2.762],
            [-1.046, -0.456, -2.897, -1.951, -0.156, 2.389, 2.43]
        ]

    def eval_solutions(self):
        for idx, sol in enumerate(self.sols):
            self.get_logger().info(f"Moving to Sol {idx}...")
            
            goal = FollowJointTrajectory.Goal()
            traj = JointTrajectory()
            traj.joint_names = [f'fer_joint{i}' for i in range(1, 8)]
            point = JointTrajectoryPoint()
            point.positions = sol
            point.time_from_start = Duration(sec=4, nanosec=0)
            traj.points.append(point)
            goal.trajectory = traj
            
            future = self.traj_client.send_goal_async(goal)
            rclpy.spin_until_future_complete(self, future)
            goal_handle = future.result()
            
            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(self, result_future)
            
            time.sleep(2.0)
            
            try:
                t4 = self.tf_buffer.lookup_transform('world', 'fer_link4', rclpy.time.Time())
                t6 = self.tf_buffer.lookup_transform('world', 'fer_link6', rclpy.time.Time())
                t7 = self.tf_buffer.lookup_transform('world', 'fer_link7', rclpy.time.Time())
                self.get_logger().info(f"Sol {idx} - Link4 Y: {t4.transform.translation.y:.3f}, Link6 Y: {t6.transform.translation.y:.3f}, Link7 Y: {t7.transform.translation.y:.3f}")
                self.get_logger().info(f"Sol {idx} - Link6 X: {t6.transform.translation.x:.3f}, Link6 Z: {t6.transform.translation.z:.3f}")
            except Exception as e:
                self.get_logger().info(f"TF failed: {e}")
                
def main():
    rclpy.init()
    node = IKEval()
    node.eval_solutions()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
