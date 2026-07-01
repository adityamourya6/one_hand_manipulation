import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import PoseStamped
import sys

def main():
    pass
# Wait, I can't easily query MuJoCo global poses from ROS without a tf listener.
