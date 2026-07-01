#include <rclcpp/rclcpp.hpp>
#include <moveit_msgs/srv/get_position_ik.hpp>
#include <iostream>
#include <chrono>
#include <thread>
#include <vector>

using namespace std::chrono_literals;

int main(int argc, char **argv) {
  if (argc < 8) {
    std::cerr << "Usage: ik_cli <x> <y> <z> <qx> <qy> <qz> <qw> [seed_j1 ... seed_j7]" << std::endl;
    return 1;
  }
  
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("ik_cli_node");
  auto client = node->create_client<moveit_msgs::srv::GetPositionIK>("/compute_ik");
  
  if (!client->wait_for_service(5s)) {
    std::cerr << "ERROR: /compute_ik service not available" << std::endl;
    return 1;
  }
  
  auto req = std::make_shared<moveit_msgs::srv::GetPositionIK::Request>();
  req->ik_request.group_name = "fer_arm";
  req->ik_request.pose_stamped.header.frame_id = "world";
  req->ik_request.pose_stamped.pose.position.x = std::stod(argv[1]);
  req->ik_request.pose_stamped.pose.position.y = std::stod(argv[2]);
  req->ik_request.pose_stamped.pose.position.z = std::stod(argv[3]);
  req->ik_request.pose_stamped.pose.orientation.x = std::stod(argv[4]);
  req->ik_request.pose_stamped.pose.orientation.y = std::stod(argv[5]);
  req->ik_request.pose_stamped.pose.orientation.z = std::stod(argv[6]);
  req->ik_request.pose_stamped.pose.orientation.w = std::stod(argv[7]);

  if (argc >= 15) {
    req->ik_request.robot_state.joint_state.name = {
      "fer_joint1", "fer_joint2", "fer_joint3", "fer_joint4",
      "fer_joint5", "fer_joint6", "fer_joint7"
    };
    req->ik_request.robot_state.joint_state.position = {
      std::stod(argv[8]), std::stod(argv[9]), std::stod(argv[10]),
      std::stod(argv[11]), std::stod(argv[12]), std::stod(argv[13]),
      std::stod(argv[14])
    };
  }

  auto result = client->async_send_request(req);
  if (rclcpp::spin_until_future_complete(node, result) == rclcpp::FutureReturnCode::SUCCESS) {
    auto res = result.get();
    if (res->error_code.val == moveit_msgs::msg::MoveItErrorCodes::SUCCESS) {
      std::cout << "SUCCESS|";
      for (size_t i=0; i<res->solution.joint_state.position.size(); ++i) {
        std::cout << res->solution.joint_state.name[i] << "=" << res->solution.joint_state.position[i];
        if (i < res->solution.joint_state.position.size() - 1) std::cout << ",";
      }
      std::cout << std::endl;
    } else {
      std::cerr << "ERROR: MoveItErrorCodes=" << res->error_code.val << std::endl;
    }
  } else {
    std::cerr << "ERROR: service call failed" << std::endl;
  }
  
  rclcpp::shutdown();
  return 0;
}
