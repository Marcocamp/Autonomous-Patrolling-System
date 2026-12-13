from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    AndSubstitution,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Start the mapping tools: slam_toolbox and an RViz showing the map."""
    simulation_share = FindPackageShare('patrol_robot_simulation')

    slam = LaunchConfiguration('slam')
    slam_rviz = LaunchConfiguration('slam_rviz')

    args = [
        DeclareLaunchArgument(
            'slam', default_value='true',
            description='Avvia slam_toolbox (non usare insieme ad AMCL/Nav2).'),
        DeclareLaunchArgument(
            'slam_rviz', default_value='true',
            description='Apre RViz con la mappa (solo se slam:=true).'),
    ]

    slam_toolbox = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('slam_toolbox'), 'launch', 'online_async_launch.py']
            )
        ),
        launch_arguments={
            'use_sim_time': 'true',
            'slam_params_file': PathJoinSubstitution(
                [simulation_share, 'config', 'slam_toolbox.yaml']),
        }.items(),
        condition=IfCondition(slam),
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2_slam',
        arguments=['-d', PathJoinSubstitution([simulation_share, 'rviz', 'slam.rviz'])],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(AndSubstitution(slam, slam_rviz)),
        output='screen',
    )

    return LaunchDescription(args + [slam_toolbox, rviz])
