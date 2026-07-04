import rclpy
from rclpy.node import Node
from mujoco_ros2_control_msgs.srv import SetWeld
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from rclpy.action import ActionClient
import time

class MoveAndTeleportNode(Node):
    def __init__(self):
        super().__init__('move_and_teleport_node')
        
        # Tools to cycle through (we start with franka_hand)
        self.tools = [
            "franka_hand",
            "robotiq_2f85",
            "cobot_pump",
            "power_drill",
            "shadow_dexee",
            "allegro_hand",
            "shadow_dex_ee"
        ]
        
        self.weld_client = self.create_client(SetWeld, '/weld_plugin/set_weld')
        self.trajectory_client = ActionClient(self, FollowJointTrajectory, '/fer_arm_controller/follow_joint_trajectory')

    def set_weld(self, weld_name, active):
        req = SetWeld.Request()
        req.weld_name = weld_name
        req.active = active
        future = self.weld_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        if future.result() is not None:
            if future.result().success:
                self.get_logger().info(f"Successfully set weld '{weld_name}' to {'active' if active else 'inactive'}.")
            else:
                self.get_logger().error(f"Failed to set weld '{weld_name}': {future.result().message}")
        else:
            self.get_logger().error(f"Service call failed for '{weld_name}'")

    def move_to_change_spot(self):
        self.get_logger().info('Waiting for trajectory action server...')
        self.trajectory_client.wait_for_server()
        
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory.joint_names = [
            'fer_joint1', 'fer_joint2', 'fer_joint3', 'fer_joint4',
            'fer_joint5', 'fer_joint6', 'fer_joint7'
        ]
        
        point = JointTrajectoryPoint()
        # The change spot (downward crane pose swinging 90 degrees left)
        point.positions = [1.57079, 0.0, 0.0, -1.57079, 0.0, 1.57079, -0.7853]
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 500000000
        
        goal_msg.trajectory.points.append(point)
        
        self.get_logger().info('Moving to tool change spot...')
        send_goal_future = self.trajectory_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_goal_future)
        goal_handle = send_goal_future.result()
        
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected :(')
            return False
            
        self.get_logger().info('Goal accepted, waiting for execution...')
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info('Move complete!')
        return True

    def run_sequence(self):
        while not self.weld_client.wait_for_service(timeout_sec=2.0):
            self.get_logger().info('Waiting for weld service...')
        self.get_logger().info('Weld service is ready!')
        
        # 1. Move to the change spot
        if not self.move_to_change_spot():
            return
            
        time.sleep(2.0)
        
        self.get_logger().info('STARTING TOOL SWAP SEQUENCE')
        
        # First pick up the franka_hand
        current_tool = None
        
        for tool in self.tools:
            self.get_logger().info(f"================ {tool.upper()} ================")
            
            # If we have a current tool attached, send it back to the table smoothly
            if current_tool is not None:
                self.get_logger().info(f"RELEASING {current_tool} back to table...")
                # Activate soft return to table
                self.set_weld(f"tool_to_table_soft_clean_{current_tool}", True)
                # Deactivate hard robot weld
                self.set_weld(f"robot_to_tool_clean_{current_tool}", False)
                time.sleep(1.0) # Wait for it to smoothly fly back to table
                # Activate hard table weld
                self.set_weld(f"tool_to_table_clean_{current_tool}", True)
                # Deactivate soft table weld
                self.set_weld(f"tool_to_table_soft_clean_{current_tool}", False)
                
            self.get_logger().info(f"ATTACHING {tool} to wrist...")
            # Activate soft pull to robot
            self.set_weld(f"robot_to_tool_soft_clean_{tool}", True)
            # Deactivate hard table weld
            self.set_weld(f"tool_to_table_clean_{tool}", False)
            time.sleep(1.0) # Wait for it to smoothly fly to wrist
            # Activate hard robot weld
            self.set_weld(f"robot_to_tool_clean_{tool}", True)
            # Deactivate soft pull
            self.set_weld(f"robot_to_tool_soft_clean_{tool}", False)
            
            current_tool = tool
            
            self.get_logger().info("Waiting 10 seconds...")
            time.sleep(10.0)

        if current_tool is not None:
            self.get_logger().info(f"RELEASING {current_tool} back to table...")
            self.set_weld(f"tool_to_table_soft_clean_{current_tool}", True)
            self.set_weld(f"robot_to_tool_clean_{current_tool}", False)
            time.sleep(1.0)
            self.set_weld(f"tool_to_table_clean_{current_tool}", True)
            self.set_weld(f"tool_to_table_soft_clean_{current_tool}", False)
        
        self.get_logger().info('MATING SEQUENCE COMPLETE')

def main(args=None):
    rclpy.init(args=args)
    node = MoveAndTeleportNode()
    try:
        node.run_sequence()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
