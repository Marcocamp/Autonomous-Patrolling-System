import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    BASE = get_package_share_directory('patrol_robot_navigation')
    nav2_dir = get_package_share_directory('nav2_bringup')

    def include(name, **args):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(BASE, 'launch', name)),
            launch_arguments=args.items())

    use_mux = LaunchConfiguration('use_twist_mux')

    return LaunchDescription([
        DeclareLaunchArgument(
            'rviz', default_value='true', description='Apre RViz con la vista Nav2.'),
        DeclareLaunchArgument(
            'bt', default_value='false', description='Avvia il behavior tree di pattuglia.'),
        DeclareLaunchArgument(
            'use_twist_mux', default_value='true',
            description='Usa twist_mux: Nav2 a priorita bassa, joystick/tastiera piu alti.'),
        include('simulazione.launch.py', use_twist_mux=use_mux),
        # Ritardi per dare tempo a Gazebo e al bridge di pubblicare clock, TF e scan.
        TimerAction(period=15.0, actions=[include('localizzazione.launch.py')]),
        TimerAction(
            period=20.0,
            actions=[include('navigazione.launch.py', use_twist_mux=use_mux)]),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', os.path.join(nav2_dir, 'rviz', 'nav2_default_view.rviz')],
            parameters=[{'use_sim_time': True}],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
        # Il nodo attende da sé che Nav2 sia attivo: non serve un TimerAction.
        Node(
            package='patrol_robot_navigation',
            executable='patrol_bt',
            parameters=[{'use_sim_time': True}],
            condition=IfCondition(LaunchConfiguration('bt')),
            output='screen',
            emulate_tty=True,
        ),
    ])
