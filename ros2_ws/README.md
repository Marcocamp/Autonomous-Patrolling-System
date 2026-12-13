# ROS 2 Workspace
<img align="right" src="../assets/robot_preview.png" alt="Simulazione del robot in Gazebo" width="200">
This directory contains the ROS 2 Jazzy workspace for the Autonomous Patrolling System project.

## Build and Setup

Inside the Docker container (from `/home/rosuser/Desktop/ros2_ws`):

```bash
colcon build --symlink-install
source install/setup.bash
```

To automatically source the workspace on every new shell session, you can add the overlay setup to `~/.bashrc`:

```bash
echo "source /home/rosuser/Desktop/ros2_ws/install/setup.bash" >> ~/.bashrc
```

## Available Packages


- `patrol_robot_description` ([src/patrol_robot_description/README.md](src/patrol_robot_description/README.md)): URDF/Xacro model of the differential-drive patrolling robot and standalone RViz visualization.
- `patrol_robot_simulation` ([src/patrol_robot_simulation/README.md](src/patrol_robot_simulation/README.md)): Gazebo Harmonic simulation, ROS-Gazebo bridge configuration, and full simulation launch files.
- `patrol_robot_navigation`: Nav2 localization and navigation, warehouse map, waypoints and patrol behavior tree.
- `patrol_robot_world`: Gazebo warehouse world and 3D models (data only, no nodes).

<br clear="right"/>

## Quick Launch

Inspect the robot model in RViz:

```bash
ros2 launch patrol_robot_description rviz.launch.py
```

Run the full Gazebo simulation together with RViz:

```bash
ros2 launch patrol_robot_simulation simulation.launch.py
```
