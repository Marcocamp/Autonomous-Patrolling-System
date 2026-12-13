import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    BASE = get_package_share_directory('patrol_robot_navigation')
    nav2_dir = get_package_share_directory('nav2_bringup')
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_dir, 'launch', 'localization_launch.py')),
            launch_arguments={
                'map': os.path.join(BASE, 'maps', 'magazzino.yaml'),
                'params_file': os.path.join(BASE, 'config', 'nav2_params.yaml'),
                'use_sim_time': 'true',
            }.items(),
        ),
    ])
