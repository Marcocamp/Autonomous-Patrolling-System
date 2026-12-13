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

`twist_mux` publishes `/cmd_vel` and listens to `/cmd_vel_joy` (joystick, highest priority), `/cmd_vel_keyboard` and `/cmd_vel_nav_safe` (Nav2). `/cmd_vel` expects `geometry_msgs/msg/TwistStamped`, so launch `teleop_twist_keyboard` with stamped mode enabled and remap it to the keyboard input:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=cmd_vel_keyboard
```

## Velocity Multiplexer (twist_mux)

`twist_mux` is a selector for velocity commands: several sources publish on their own topic, and only the active one with the highest priority is forwarded to `/cmd_vel`. Its output is a `geometry_msgs/msg/TwistStamped`. The configuration is in `config/twist_mux.yaml`.

| Source | Input topic | Priority |
|---|---|---|
| Nav2 | `/cmd_vel_nav_safe` | 10 |
| Keyboard | `/cmd_vel_keyboard` | 90 |
| Joystick | `/cmd_vel_joy` | 100 |

It lets you take manual control while Nav2 is navigating, without two nodes fighting over `/cmd_vel`. A source stays active for 0.5 s after its last message: once you stop sending manual commands, Nav2 takes over again. The Nav2 `docking_server` publishes on `/cmd_vel` directly, so it cannot be overridden this way.

The mux is enabled by default. It can be skipped with `use_twist_mux:=false`: in `patrol_robot_navigation patrol.launch.py`, Nav2 then writes directly to `/cmd_vel`. With `simulation.launch.py`, which does not start Nav2, the keyboard and joystick inputs are no longer forwarded.

## Mapping (SLAM)

`simulation.launch.py` also starts `slam_toolbox` (online async) and a second RViz showing the map while it grows. The robot spawns at WP1 (`-1.00`, `9.22`, yaw `-1.5708`, back to the north wall), the same pose used by `patrol_robot_navigation`.

```bash
ros2 launch patrol_robot_simulation simulation.launch.py
```

To explore, drive the robot from a second terminal. That terminal must have keyboard focus:

```bash
source /home/rosuser/Desktop/ros2_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=cmd_vel_keyboard
```

`i` moves forward, `j`/`l` turn, `,` moves backward, `q`/`z` change the speed. The robot keeps the last command: press `k` to stop.

| Argument | Default | Description |
|---|---|---|
| `slam` | `true` | Start `slam_toolbox` |
| `slam_rviz` | `true` | Open the map RViz (only with `slam:=true`) |

**The SLAM map is rotated by 90 degrees with respect to the Gazebo `world` frame**, because the `map` frame follows the robot heading at spawn. Do not use it as is for AMCL/Nav2: they keep using the existing `magazzino` map.

Do not run this launch together with AMCL/Nav2 (`patrol_robot_navigation patrol.launch.py`): both publish `/map` and the `map` -> `odom` transform.
