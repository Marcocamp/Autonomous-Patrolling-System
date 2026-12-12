from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Start Gazebo Harmonic, spawn patrol_robot, and run ros_gz_bridge."""
    description_share = FindPackageShare('patrol_robot_description')
    simulation_share = FindPackageShare('patrol_robot_simulation')
    # Runtime lookup only: declaring patrol_system in package.xml would create
    # a dependency cycle (patrol_system already depends on this package).
    patrol_share = FindPackageShare('patrol_system')

    world = LaunchConfiguration('world')
    world_arg = DeclareLaunchArgument(
        'world',
        default_value=PathJoinSubstitution(
            [patrol_share, 'worlds', 'magazzino.sdf']
        ),
        description='Gazebo world file or built-in SDF name to load.',
    )

    # Default spawn pose: WP1 (charging niche) of the warehouse world.
    x_arg = DeclareLaunchArgument(
        'x', default_value='-1.00', description='Robot spawn x [m].')
    y_arg = DeclareLaunchArgument(
        'y', default_value='9.22', description='Robot spawn y [m].')
    yaw_arg = DeclareLaunchArgument(
        'yaw', default_value='-1.5708', description='Robot spawn yaw [rad].')

    # La GUI di Gazebo perde dati del robot se lo spawn avviene mentre sta ancora
    # caricando il mondo (es. Visualize Lidar disegna i raggi in (0,0)).
    spawn_delay_arg = DeclareLaunchArgument(
        'spawn_delay', default_value='10.0',
        description='Attesa [s] prima dello spawn, per dare tempo alla GUI.')

    models_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH',
        PathJoinSubstitution([patrol_share, 'models']),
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
            '-x', LaunchConfiguration('x'),
            '-y', LaunchConfiguration('y'),
            '-z', '0.1',
            '-Y', LaunchConfiguration('yaw'),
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
        x_arg,
        y_arg,
        yaw_arg,
        spawn_delay_arg,
        models_path,
        robot_description,
        gazebo,
        TimerAction(
            period=LaunchConfiguration('spawn_delay'), actions=[spawn_entity]),
        ros_gz_bridge,
    ])
