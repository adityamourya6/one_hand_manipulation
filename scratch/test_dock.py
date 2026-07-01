import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Point, Quaternion
from moveit_msgs.srv import GetPositionIK
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from rclpy.action import ActionClient
from builtin_interfaces.msg import Duration
from mujoco_ros2_control_plugins.srv import SetWeld
import time
import sys

class Tester(Node):
    def __init__(self):
        super().__init__('tester')
        self.ik_client = self.create_client(GetPositionIK, '/compute_ik')
        self.traj_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')
        self.weld_client = self.create_client(SetWeld, '/weld_plugin/set_weld')
        self.ik_client.wait_for_service()
        self.traj_client.wait_for_server()
        self.weld_client.wait_for_service()

    def call_ik(self, pose):
        req = GetPositionIK.Request()
        req.ik_request.group_name = "fer_arm"
        req.ik_request.pose_stamped = pose
        future = self.ik_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        return future.result().solution.joint_state

    def exec_traj(self, js):
        goal = FollowJointTrajectory.Goal()
        traj = JointTrajectory()
        traj.joint_names = [j for j in js.name if 'fer_joint' in j]
        pt = JointTrajectoryPoint()
        pt.positions = [js.position[js.name.index(j)] for j in traj.joint_names]
        pt.time_from_start = Duration(sec=2)
        traj.points.append(pt)
        goal.trajectory = traj
        f = self.traj_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, f)
        res = f.result().get_result_async()
        rclpy.spin_until_future_complete(self, res)
        return True
        
    def toggle(self, name, active):
        req = SetWeld.Request()
        req.weld_name = name
        req.active = active
        f = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, f)
        print("Toggled", name, "to", active, f.result().success)

rclpy.init()
t = Tester()
print("Moving to DOCK")
pose = PoseStamped()
pose.header.frame_id = "world"
pose.pose.position = Point(x=-0.675, y=0.45, z=0.5324)
pose.pose.orientation = Quaternion(x=1.0, y=0.0, z=0.0, w=0.0)
js = t.call_ik(pose)
t.exec_traj(js)

print("Welding")
t.toggle("robot_to_tool_franka_hand", True)
t.toggle("tool_to_rack_franka_hand", False)

print("Extracting")
pose.pose.position.z = 0.75
js = t.call_ik(pose)
t.exec_traj(js)

print("Check simulation visually now!")
