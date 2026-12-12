# patrol_robot_simulation

ROS 2 package for simulating `patrol_robot` in Gazebo Harmonic, including the ROS-Gazebo bridge configuration and simulation launch files.

## Package Structure

- `config/gz_bridge.yaml`: Topic bridge mapping between Gazebo and ROS 2.
- `launch/gz_sim.launch.py`: Starts Gazebo Harmonic, spawns `patrol_robot`, and runs `ros_gz_bridge`.
- `launch/simulation.launch.py`: Starts `gz_sim.launch.py` together with `rviz2`.

## Launch Files

- `gz_sim.launch.py`: Starts Gazebo Harmonic without RViz. Accepts an optional `world` argument (default: `magazzino.sdf`, installed by the `patrol_robot_world` package) and optional `x`, `y`, `yaw` spawn arguments (default: WP1, `-1.00`, `9.22`, `-1.5708`).

  ```bash
  ros2 launch patrol_robot_simulation gz_sim.launch.py
  ```

- `simulation.launch.py`: Launches the full Gazebo simulation together with `rviz2` using simulation time.

  ```bash
  ros2 launch patrol_robot_simulation simulation.launch.py
  ```

## Teleoperation

Because `/cmd_vel` expects `geometry_msgs/msg/TwistStamped`, launch `teleop_twist_keyboard` with stamped mode enabled:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true
```
