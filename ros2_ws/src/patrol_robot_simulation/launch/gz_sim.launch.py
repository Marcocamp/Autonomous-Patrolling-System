from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Start Gazebo Harmonic, spawn patrol_robot, and run ros_gz_bridge."""
    description_share = FindPackageShare('patrol_robot_description')
    simulation_share = FindPackageShare('patrol_robot_simulation')

    world = LaunchConfiguration('world')
    world_arg = DeclareLaunchArgument(
        'world',
        default_value=PathJoinSubstitution(
            [simulation_share, 'worlds', 'my_world.sdf']
        ),
        description='Gazebo world file or built-in SDF name to load.',
    )

    robot_description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [description_share, 'launch', 'robot_description.launch.py']
            )
        ),
        launch_arguments={'use_sim_time': 'true'}.items(),
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py']
            )
        ),
        launch_arguments={
            'gz_args': ['-r -v 4 ', world],
            'on_exit_shutdown': 'true',
        }.items(),
    )

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'patrol_robot',
            '-z', '0.1',
        ],
        output='screen',
    )

    bridge_config = PathJoinSubstitution(
        [simulation_share, 'config', 'gz_bridge.yaml']
    )
    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p',
            ['config_file:=', bridge_config],
        ],
        output='screen',
    )

    return LaunchDescription([
        world_arg,
        robot_description,
        gazebo,
        spawn_entity,
        ros_gz_bridge,
    ])
