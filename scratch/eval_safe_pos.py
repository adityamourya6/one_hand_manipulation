import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class TestMover(Node):
    def __init__(self):
        super().__init__('test_mover')
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        self.traj_client.wait_for_server()

    def move(self, joints):
        goal = FollowJointTrajectory.Goal()
        traj = JointTrajectory()
        traj.joint_names = [f'fer_joint{i}' for i in range(1, 8)]
        point = JointTrajectoryPoint()
        point.positions = joints
        point.time_from_start = Duration(sec=2, nanosec=0)
        traj.points.append(point)
        goal.trajectory = traj
        future = self.traj_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        res = future.result().get_result_async()
        rclpy.spin_until_future_complete(self, res)

rclpy.init()
node = TestMover()
# Move to 90 degrees to see where it points
node.move([1.57, 1.135, -0.055, -1.703, 0.166, 2.834, 1.399])
node.destroy_node()
rclpy.shutdown()
