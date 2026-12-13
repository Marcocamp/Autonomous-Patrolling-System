# Autonomous-Patrolling-System
Development of a mobile robot capable of patrolling an environment in complete autonomy, independently managing its energy consumption.

## Getting Started

1. Clone the repository.
2. Follow the setup instructions in [docker_ws/README.md](docker_ws/README.md).
3. Build and test the ROS 2 packages as described in [ros2_ws/README.md](ros2_ws/README.md).

## Repository Structure

- `docker_ws/`: Docker and Docker Compose configuration for the ROS 2 Jazzy + Gazebo Harmonic environment.
- `ros2_ws/`: ROS 2 workspace containing the robot packages (see [ros2_ws/README.md](ros2_ws/README.md)).

## Warehouse World (Current)
AWS Small Warehouse (MIT-0 license, see `ros2_ws/src/patrol_robot_world/models/LICENSE`) adapted to Gazebo Harmonic, with a green lane for patrolling.
- World: `ros2_ws/src/patrol_robot_world/worlds/magazzino.sdf`
- Models: `ros2_ws/src/patrol_robot_world/models/`
- Waypoints: `ros2_ws/src/patrol_robot_navigation/config/waypoints.yaml`

To launch it from inside the container (Gazebo with `patrol_robot` at WP1):

```bash
ros2 launch /home/rosuser/Desktop/ros2_ws/src/patrol_robot_navigation/launch/simulazione.launch.py
```

The map used by Nav2/AMCL is `ros2_ws/src/patrol_robot_navigation/maps/magazzino.yaml` (loaded by `localizzazione.launch.py`).

### Waypoints
Coordinates are in the Gazebo `world` frame, in meters and radians. The route is a closed loop of about 48.5 m; WP1 is the charging niche.
In the saved map: `map` coordinates = `world` coordinates - (-1.00, 9.22).

| Name | x | y | yaw | Position |
|---|---|---|---|---|
| WP1 | -1.00 | 9.22 | -1.5708 | charging niche, top center |
| WP2 | -3.77 | 9.22 | -1.5708 | top left corner |
| WP3 | -3.77 | 3.92 | -1.5708 | left side |
| WP4 | -3.77 | -4.16 | -1.5708 | left side |
| WP5 | -3.77 | -9.46 | 0.0 | bottom left corner |
| WP6 | 1.78 | -9.46 | 1.5708 | bottom right corner |
| WP7 | 1.78 | -4.16 | 1.5708 | right side |
| WP8 | 1.78 | 3.92 | 1.5708 | right side |
| WP9 | 1.78 | 9.22 | 3.1416 | top right corner |

![Patrol route and waypoints](assets/percorso_waypoint.png)

## Warehouse Map
Files: `ros2_ws/src/patrol_robot_navigation/maps/magazzino.pgm` and `magazzino.yaml`.

- Created with `slam_toolbox` and the `patrol_robot` robot, starting from WP1 (yaw π).
- Then rotated by 180°, so that its axes are parallel to Gazebo's.
- The origin of the `map` frame is WP1: (-1.00, 9.22) in the `world` frame.
- Conversion rule: `map` = `world` − (−1.00, 9.22).
- AMCL initial pose (robot at WP1): `x = 0`, `y = 0`, `yaw = -1.5708` (back to the north wall, facing -y).
