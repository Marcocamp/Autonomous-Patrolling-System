import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
import yaml


def generate_launch_description():
    BASE = get_package_share_directory('patrol_system')
    sim_dir = get_package_share_directory('patrol_robot_simulation')

    # Posa di spawn = waypoint di ricarica (WP1) da config/waypoints.yaml
    with open(os.path.join(BASE, 'config', 'waypoints.yaml')) as f:
        cfg = yaml.safe_load(f)
    start = next(w for w in cfg['waypoints'] if w['name'] == cfg['charging_waypoint'])

    return LaunchDescription([
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.join(BASE, 'models')),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(sim_dir, 'launch', 'gz_sim.launch.py')),
            launch_arguments={
                'world': os.path.join(BASE, 'worlds', 'magazzino.sdf'),
                # Posa di spawn passata a gz_sim.launch.py (argomenti x, y, yaw).
                'x': str(start['x']),
                'y': str(start['y']),
                'yaw': str(start['yaw']),
            }.items(),
        ),
    ])
