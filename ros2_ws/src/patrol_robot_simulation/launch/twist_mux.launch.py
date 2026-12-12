from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """twist_mux: unisce cmd_vel_nav_safe / cmd_vel_keyboard / cmd_vel_joy in /cmd_vel."""
    config = PathJoinSubstitution(
        [FindPackageShare('patrol_robot_simulation'), 'config', 'twist_mux.yaml'])
    return LaunchDescription([
        Node(
            package='twist_mux',
            executable='twist_mux',
            output='screen',
            remappings=[('/cmd_vel_out', '/cmd_vel')],
            parameters=[{'use_sim_time': True}, config],
        ),
    ])
