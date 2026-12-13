import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('patrol_robot_navigation'), 'config', 'ps4_teleop.yaml')
    use_sim_time = ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool)

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        # Stesso ingresso del twist_mux del joystick di Marco (cmd_vel_joy).
        # Con use_twist_mux:=false lanciare con cmd_vel_topic:=cmd_vel.
        DeclareLaunchArgument('cmd_vel_topic', default_value='cmd_vel_joy'),
        Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            parameters=[config, {'use_sim_time': use_sim_time}],
        ),
        Node(
            package='teleop_twist_joy',
            executable='teleop_node',
            name='teleop_twist_joy_node',
            parameters=[config, {'use_sim_time': use_sim_time}],
            remappings=[('cmd_vel', LaunchConfiguration('cmd_vel_topic'))],
        ),
    ])
