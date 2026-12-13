import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
import yaml


def generate_launch_description():
    BASE = get_package_share_directory('patrol_robot_navigation')
    sim_dir = get_package_share_directory('patrol_robot_simulation')
    world_dir = get_package_share_directory('patrol_robot_world')

    # Posa di spawn = waypoint di ricarica (WP1) da config/waypoints.yaml
    with open(os.path.join(BASE, 'config', 'waypoints.yaml')) as f:
        cfg = yaml.safe_load(f)
    start = next(w for w in cfg['waypoints'] if w['name'] == cfg['charging_waypoint'])

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_twist_mux', default_value='true',
            description='Avvia twist_mux (uscita /cmd_vel).'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(sim_dir, 'launch', 'twist_mux.launch.py')),
            condition=IfCondition(LaunchConfiguration('use_twist_mux')),
        ),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.join(world_dir, 'models')),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(sim_dir, 'launch', 'gz_sim.launch.py')),
            launch_arguments={
                'world': os.path.join(world_dir, 'worlds', 'magazzino.sdf'),
                # Posa di spawn passata a gz_sim.launch.py (argomenti x, y, yaw).
                'x': str(start['x']),
                'y': str(start['y']),
                'yaw': str(start['yaw']),
            }.items(),
        ),
    ])
