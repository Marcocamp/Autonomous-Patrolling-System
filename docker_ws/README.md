# ROS 2 Workspace Docker

This repository contains the Docker environment for the ROS 2 project.

Clone or copy the repository to your machine and follow the startup procedure described below.

## Workspace Startup

From the project root directory, run:

```bash
cd docker_ws/
./terminal.sh
```

The script will build the Docker image, start the container in the background, and automatically open a shell inside the container.

The first run may take a few minutes to build the image and compile the ROS 2 workspace.

> **Fixed Issue**:
> Run the script using `./terminal.sh` instead of `. terminal.sh`. Using `source` leaves `set -e` enabled in the current shell, which may cause the terminal to close when pressing Tab.

> **Fixed Issue**:
> Gazebo's `Visualize Lidar` drew the rays at (0,0) because the robot was spawned while the GUI was still loading the world. Fixed with a spawn delay (`spawn_delay`, default 10 s, in `gz_sim.launch.py`) and longer timers in `patrol.launch.py`.

> **Fixed Issue**:
> At startup the behavior tree could hang forever if the reply from Nav2 (`bt_navigator`) was lost. The request is now repeated every 5 s and, after 120 s, the tree stops with a clear error in the log (`wait_for_bt_navigator` in `patrol_tree.py`). Gazebo, localization and Nav2 are not restarted: press Ctrl+C and launch again if needed.

> **Possible Issue and Fix**:
> Sometimes the robot stays still at WP1 (Nav2 does not activate or the behavior tree does not start) because of a lost ROS message, possibly due to leftovers of interrupted launches. Press Ctrl+C, run `docker compose restart` and then `./terminal.sh` from `docker_ws`, and launch again.

## Available Scripts

- `terminal.sh`: builds the image, starts the container, and opens a shell
- `stop.sh`: stops the container without removing any data
- `remove.sh`: removes containers, images, volumes, and Docker workspace data

## GPU Configuration

The container includes NVIDIA GPU support for simulations, such as Gazebo.

Make sure the following are installed and properly configured on the host system:

1. NVIDIA drivers
2. `nvidia-container-toolkit`

If you are not using an NVIDIA GPU, you can disable GPU support by modifying `compose.yaml`.

## Before You Start

### Startup Troubleshooting

If the container does not start or the terminal closes, run from PowerShell:

```powershell
wsl --shutdown
```

Then restart Docker Desktop and, if needed, run from the WSL bash (in `docker_ws`):

```bash
docker compose down
```

### 1. Mapping the Warehouse with SLAM (Keyboard Teleoperation)

Terminal 1. From the repository root:

```bash
cd docker_ws
./terminal.sh
colcon build --symlink-install
source install/setup.bash
ros2 launch patrol_robot_simulation simulation.launch.py
```

Terminal 2 (new terminal, same container). From the repository root:

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=cmd_vel_keyboard
```

### 2. Patrolling the 9 Waypoints

No keyboard is needed. The launch file also starts Gazebo and RViz, so if SLAM from section 2 is still running, close it first with Ctrl+C.

Terminal 1. From the repository root:

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 launch patrol_robot_navigation patrol.launch.py bt:=true
```

Terminal 2 (optional, new terminal). Once the robot has started moving, print the waypoint it is heading to:

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 topic echo /patrol/current_waypoint
```
