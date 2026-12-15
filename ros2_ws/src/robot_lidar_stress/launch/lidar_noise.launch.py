from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Sincronizzazione con il topic /clock di Gazebo',
    )
    noise_stddev_arg = DeclareLaunchArgument(
        'noise_stddev',
        default_value='0.05',
        description='Deviazione standard del rumore gaussiano LiDAR in metri',
    )

    lidar_noise_node = Node(
        package='robot_lidar_stress',
        executable='lidar_noise',
        name='lidar_noise',
        output='screen',
        parameters=[
            {
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'noise_stddev': LaunchConfiguration('noise_stddev'),
                'input_topic': '/scan',
                'output_topic': '/scan_noisy',
            }
        ],
    )

    return LaunchDescription([
        use_sim_time_arg,
        noise_stddev_arg,
        lidar_noise_node,
    ])