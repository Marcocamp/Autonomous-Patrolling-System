import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource

BASE = os.path.expanduser('~/Desktop/ros2_ws/src/patrol_system')


def generate_launch_description():
    gazebo_dir = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_dir = get_package_share_directory('ros_gz_sim')
    resource_path = os.pathsep.join([
        os.path.join(BASE, 'models'),
        os.path.join(gazebo_dir, 'models'),
    ])
    return LaunchDescription([
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', resource_path),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(ros_gz_dir, 'launch', 'gz_sim.launch.py')),
            launch_arguments={
                'gz_args': '-r ' + os.path.join(BASE, 'worlds', 'magazzino.sdf'),
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gazebo_dir, 'launch', 'robot_state_publisher.launch.py')),
            launch_arguments={'use_sim_time': 'true'}.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gazebo_dir, 'launch', 'spawn_turtlebot3.launch.py')),
            launch_arguments={
                'x_pose': '-1.00',
                'y_pose': '9.22',
            }.items(),
        ),
    ])
