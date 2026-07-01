#include "mujoco_ros2_control_plugins/weld_toggle_plugin.hpp"
#include <string>
#include <pluginlib/class_list_macros.hpp>

namespace mujoco_ros2_control_plugins
{

bool WeldTogglePlugin::init(rclcpp::Node::SharedPtr node, const mjModel* model, mjData* data)
{
  node_ = node;
  logger_ = node_->get_logger().get_child(node->get_sub_namespace());
  model_ = model;
  data_ = data;

  service_ = node_->create_service<mujoco_ros2_control_msgs::srv::SetWeld>(
      "set_weld", std::bind(&WeldTogglePlugin::handleSetWeld, this, std::placeholders::_1, std::placeholders::_2));

  RCLCPP_INFO(logger_, "WeldTogglePlugin initialised. Service available at '%s'.", service_->get_service_name());
  return true;
}

void WeldTogglePlugin::update(const mjModel* /*model*/, mjData* /*data*/)
{
  // Nothing to do in the fast loop, we just modify data_ in the service callback
  // which is safe enough for toggling a boolean.
}

void WeldTogglePlugin::cleanup()
{
  RCLCPP_INFO(logger_, "WeldTogglePlugin cleanup.");
  service_.reset();
  node_.reset();
}

void WeldTogglePlugin::handleSetWeld(const mujoco_ros2_control_msgs::srv::SetWeld::Request::SharedPtr request,
                                     mujoco_ros2_control_msgs::srv::SetWeld::Response::SharedPtr response)
{
  if (!model_ || !data_) {
    response->success = false;
    response->status_message = "MuJoCo model or data not available.";
    return;
  }

  // Find the equality constraint by name
  int eq_id = mj_name2id(model_, mjOBJ_EQUALITY, request->weld_name.c_str());
  if (eq_id < 0) {
    response->success = false;
    response->status_message = "Weld constraint '" + request->weld_name + "' not found in MuJoCo model.";
    RCLCPP_WARN(logger_, "%s", response->status_message.c_str());
    return;
  }

  // Check if it's actually a weld (mjEQ_WELD)
  if (model_->eq_type[eq_id] != mjEQ_WELD) {
    response->success = false;
    response->status_message = "Constraint '" + request->weld_name + "' is not a weld type.";
    RCLCPP_WARN(logger_, "%s", response->status_message.c_str());
    return;
  }

  // Set the active state
  data_->eq_active[eq_id] = request->active ? 1 : 0;
  
    if (request->active) {
    // Teleport obj2 to obj1 to avoid huge physics spikes
    int obj1_id = model_->eq_obj1id[eq_id];
    int obj2_id = model_->eq_obj2id[eq_id];
    
    if (obj1_id >= 0 && obj2_id >= 0) {
      int jnt_id = model_->body_jntadr[obj2_id];
      if (jnt_id >= 0 && model_->jnt_type[jnt_id] == mjJNT_FREE) {
        int qpos_adr = model_->jnt_qposadr[jnt_id];
        
        // Read obj1 world pose
        mjtNum* obj1_xpos = data_->xpos + 3 * obj1_id;
        mjtNum* obj1_xquat = data_->xquat + 4 * obj1_id;
        
        // Read relpose from eq_data. For mjEQ_WELD, the layout is anchor (3), relpos (3), relquat (4), torquescale (1)
        // So relpose starts at offset 3.
        mjtNum* relpose = model_->eq_data + mjNEQDATA * eq_id + 3;
        
        // Compute target global pose: target_pose = obj1_pose * relpose
        mjtNum target_pos[3];
        mjtNum target_quat[4];
        mju_mulPose(target_pos, target_quat, obj1_xpos, obj1_xquat, relpose, relpose + 3);
        
        // Teleport freejoint of obj2 to target_pose
        data_->qpos[qpos_adr] = target_pos[0];
        data_->qpos[qpos_adr + 1] = target_pos[1];
        data_->qpos[qpos_adr + 2] = target_pos[2];
        data_->qpos[qpos_adr + 3] = target_quat[0];
        data_->qpos[qpos_adr + 4] = target_quat[1];
        data_->qpos[qpos_adr + 5] = target_quat[2];
        data_->qpos[qpos_adr + 6] = target_quat[3];
        
        // Zero out velocity
        int dof_adr = model_->jnt_dofadr[jnt_id];
        for (int i = 0; i < 6; ++i) {
          data_->qvel[dof_adr + i] = 0.0;
        }
      }
    }
  } else {
    // If deactivated, we could optionally teleport it away to [0,0,-5], 
    // but the caller usually handles activating the 'hide' weld immediately after.
  }
  
  response->success = true;
  response->status_message = "Successfully set weld '" + request->weld_name + "' to " + (request->active ? "active" : "inactive") + ".";
  RCLCPP_INFO(logger_, "%s", response->status_message.c_str());
}

}  // namespace mujoco_ros2_control_plugins

// Export the plugin
PLUGINLIB_EXPORT_CLASS(mujoco_ros2_control_plugins::WeldTogglePlugin,
                       mujoco_ros2_control_plugins::MuJoCoROS2ControlPluginBase)
