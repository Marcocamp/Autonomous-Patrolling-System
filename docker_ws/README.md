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

### 1. Startup Troubleshooting

If the container does not start or the terminal closes, run from PowerShell:

```powershell
wsl --shutdown
```

Then restart Docker Desktop and, if needed, run from the WSL bash (in `docker_ws`):

```bash
docker compose down
```

### 2. Driving the Robot with a PS4 Controller

From PowerShell as administrator, find the controller's `<id>`:

```powershell
usbipd list
```

The first time only:

```powershell
usbipd bind --busid <id>
```

Then attach it to WSL:

```powershell
usbipd attach --wsl --busid <id>
```

In WSL, check that the device is there:

```bash
ls /dev/input/js0
```

The controller reaches the container through `docker_ws/compose.override.yaml`. This is a local file, **not tracked by Git**, so a fresh clone does not have it (nor `compose.override.yaml.off`). Create it by hand in `docker_ws` with this content:

```yaml
services:
  server:
    devices:
      - /dev/input/js0:/dev/input/js0
      - /dev/input/event0:/dev/input/event0
    group_add:
      - "995"   # gid of the "input" group on the host: check with `getent group input`
```

If you already have it and had disabled it by renaming it to `compose.override.yaml.off`, re-enable it instead:

```bash
mv compose.override.yaml.off compose.override.yaml
```

If the container was already running without the controller, stop it first, again from `docker_ws`:

```bash
docker compose down
```

Terminal 1:

```bash
cd docker_ws
./terminal.sh
colcon build --symlink-install
source install/setup.bash
ros2 launch patrol_robot_navigation simulazione.launch.py
```

Terminal 2 (new terminal, same container). From the repository root:

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 launch patrol_robot_navigation teleop_ps4.launch.py
```

Hold L1 to move the robot.

### 3. Driving the Robot with the Keyboard (No Controller)

Without a controller, the container will probably not start. If `compose.override.yaml` exists, disable it with this command in WSL, from `docker_ws`:

```bash
mv compose.override.yaml compose.override.yaml.off
```

Terminal 1 (container):

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 launch patrol_robot_navigation simulazione.launch.py
```

Terminal 2 (new terminal, with the container already running):

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=cmd_vel_keyboard
```

### 4. Navigating the 9 Waypoints

Neither teleop nor a controller is needed. The launch file also starts the simulation, opening Gazebo and RViz. If the simulation from section 2 or 3 is still running, close it first with Ctrl+C.

Terminal 1 (container):

```bash
source install/setup.bash
ros2 launch patrol_robot_navigation patrol.launch.py bt:=true
```

Terminal 2 (new terminal). From the repository root:

```bash
cd docker_ws
./terminal.sh
source install/setup.bash
```

Once the robot has started moving, print the waypoint it is heading to:

```bash
ros2 topic echo /patrol/current_waypoint
```
