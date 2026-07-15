#ifndef MUJOCO_ROS2_CONTROL_PLUGINS__WELD_TOGGLE_PLUGIN_HPP_
#define MUJOCO_ROS2_CONTROL_PLUGINS__WELD_TOGGLE_PLUGIN_HPP_

#include <rclcpp/rclcpp.hpp>
#include <mujoco/mujoco.h>
#include "mujoco_ros2_control_plugins/mujoco_ros2_control_plugins_base.hpp"
#include <mujoco_ros2_control_msgs/srv/set_weld.hpp>

namespace mujoco_ros2_control_plugins
{

class WeldTogglePlugin : public MuJoCoROS2ControlPluginBase
{
public:
  bool init(rclcpp::Node::SharedPtr node, const mjModel* model, mjData* data) override;
  void update(const mjModel* model, mjData* data) override;
  void cleanup() override;

private:
  void handleSetWeld(const mujoco_ros2_control_msgs::srv::SetWeld::Request::SharedPtr request,
                     mujoco_ros2_control_msgs::srv::SetWeld::Response::SharedPtr response);

  rclcpp::Node::SharedPtr node_;
  const mjModel* model_{nullptr};
  mjData* data_{nullptr};
  rclcpp::Logger logger_{rclcpp::get_logger("WeldTogglePlugin")};
  
  rclcpp::Service<mujoco_ros2_control_msgs::srv::SetWeld>::SharedPtr service_;
};

}  // namespace mujoco_ros2_control_plugins

#endif  // MUJOCO_ROS2_CONTROL_PLUGINS__WELD_TOGGLE_PLUGIN_HPP_
