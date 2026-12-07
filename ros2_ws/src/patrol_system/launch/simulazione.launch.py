import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gazebo_dir, 'launch', 'turtlebot3_dqn_stage2.launch.py')),
            launch_arguments={
                'x_pose': '-1.7',
                'y_pose': '-1.7',
            }.items(),
        ),
    ])
