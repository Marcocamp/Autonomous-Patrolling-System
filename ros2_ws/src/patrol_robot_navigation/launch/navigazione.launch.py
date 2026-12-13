import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import RewrittenYaml


def _nav2(context):
    BASE = get_package_share_directory('patrol_robot_navigation')
    nav2_dir = get_package_share_directory('nav2_bringup')
    params = os.path.join(BASE, 'config', 'nav2_params.yaml')
    use_mux = LaunchConfiguration('use_twist_mux').perform(context).lower() == 'true'
    if not use_mux:
        # Senza mux il collision_monitor pubblica direttamente su /cmd_vel.
        params = RewrittenYaml(
            source_file=params,
            param_rewrites={'cmd_vel_out_topic': 'cmd_vel'},
            convert_types=True).perform(context)
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_dir, 'launch', 'navigation_launch.py')),
        launch_arguments={
            'params_file': params,
            'use_sim_time': 'true',
            'autostart': 'true',
        }.items(),
    )]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_twist_mux', default_value='true',
            description='true: Nav2 -> cmd_vel_nav_safe -> twist_mux -> /cmd_vel; '
                        'false: Nav2 pubblica direttamente su /cmd_vel.'),
        OpaqueFunction(function=_nav2),
    ])
