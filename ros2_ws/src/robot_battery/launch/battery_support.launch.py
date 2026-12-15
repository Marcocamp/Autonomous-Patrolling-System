import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('robot_battery')
    battery_params_file = os.path.join(pkg_share, 'config', 'battery_params.yaml')

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Sincronizzazione con il topic /clock di Gazebo',
    )
    batteria_iniziale_arg = DeclareLaunchArgument(
        'batteria_iniziale',
        default_value='100.0',
        description='Percentuale iniziale della batteria (0.0 - 100.0)',
    )

    battery_node = Node(
        package='robot_battery',
        executable='battery_node',
        name='battery_node',
        output='screen',
        parameters=[
            battery_params_file,
            {
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'batteria_iniziale': LaunchConfiguration('batteria_iniziale'),
            },
        ],
    )

    return LaunchDescription([
        use_sim_time_arg,
        batteria_iniziale_arg,
        battery_node,
    ])
