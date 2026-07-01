#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import MotionPlanRequest, WorkspaceParameters, Constraints, JointConstraint

class MoveItTester(Node):
    def __init__(self):
        super().__init__('moveit_tester')
        self._action_client = ActionClient(self, MoveGroup, 'recognize_objects') # wait, MoveGroup action is /move_action
        # Actually, MoveGroup action is 'move_action'
        self._action_client = ActionClient(self, MoveGroup, 'move_action')

    def send_goal(self):
        goal_msg = MoveGroup.Goal()
        goal_msg.request = MotionPlanRequest()
        goal_msg.request.group_name = 'fer_arm'
        goal_msg.request.num_planning_attempts = 1
        goal_msg.request.allowed_planning_time = 5.0
        goal_msg.request.max_velocity_scaling_factor = 0.1
        goal_msg.request.max_acceleration_scaling_factor = 0.1
        
        # Set a target joint state
        c = Constraints()
        joints = ['fer_joint1', 'fer_joint2', 'fer_joint3', 'fer_joint4', 'fer_joint5', 'fer_joint6', 'fer_joint7']
        target = [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785] # home
        # modify target slightly
        target[0] = 0.5
        for j, t in zip(joints, target):
            jc = JointConstraint()
            jc.joint_name = j
            jc.position = t
            jc.tolerance_above = 0.01
            jc.tolerance_below = 0.01
            jc.weight = 1.0
            c.joint_constraints.append(jc)
        goal_msg.request.goal_constraints.append(c)
        
        goal_msg.planning_options.plan_only = True

        self.get_logger().info('Waiting for action server...')
        self._action_client.wait_for_server()
        
        self.get_logger().info('Sending goal request...')
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return

        self.get_logger().info('Goal accepted :)')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'Result: Error Code: {result.error_code.val}')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    tester = MoveItTester()
    tester.send_goal()
    rclpy.spin(tester)

if __name__ == '__main__':
    main()
