from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Launch Gazebo Harmonic simulation together with RViz2."""
    description_share = FindPackageShare('patrol_robot_description')
    simulation_share = FindPackageShare('patrol_robot_simulation')
    world_share = FindPackageShare('patrol_robot_world')

    world = LaunchConfiguration('world')
    world_arg = DeclareLaunchArgument(
        'world',
        default_value=PathJoinSubstitution(
            [world_share, 'worlds', 'magazzino.sdf']
        ),
        description='Gazebo world file or built-in SDF name to load.',
    )

    use_twist_mux_arg = DeclareLaunchArgument(
        'use_twist_mux',
        default_value='true',
        description='Avvia twist_mux (uscita /cmd_vel). Se false nessuno pubblica su /cmd_vel.',
    )

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [simulation_share, 'launch', 'gz_sim.launch.py']
            )
        ),
        launch_arguments={'world': world}.items(),
    )

    rviz_config = PathJoinSubstitution(
        [description_share, 'rviz', 'robot.rviz']
    )
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    twist_mux = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [simulation_share, 'launch', 'twist_mux.launch.py']
            )
        ),
        condition=IfCondition(LaunchConfiguration('use_twist_mux')),
    )

    # SLAM e RViz della mappa: argomenti slam e slam_rviz.
    mapping = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [simulation_share, 'launch', 'slam.launch.py']
            )
        ),
    )

    return LaunchDescription([
        world_arg,
        use_twist_mux_arg,
        gz_sim,
        rviz,
        twist_mux,
        mapping,
    ])
