# ROS 2 Workspace Docker

This repository contains the Docker environment for the ROS 2 project.

Clone or copy the repository to your machine and follow the startup procedure described below.

## Workspace Startup

From the project root directory, run:

```bash
cd docker_ws/
. terminal.sh
```

The script will build the Docker image, start the container in the background, and automatically open a shell inside the container.

The first run may take a few minutes to build the image and compile the ROS 2 workspace.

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

## Prima di avviare

### 1. Avviso iniziale

Se il container non parte o il terminale si chiude, esegui da PowerShell:
wsl --shutdown

Poi riavvia Docker Desktop e, se serve, nella bash di WSL (da `docker_ws`):
docker compose down

### 2. Guidare il robot con il joystick PS4

Da PowerShell come amministratore, leggi l'`<id>` del joystick:
usbipd list
Solo la prima volta:
usbipd bind --busid <id>
Poi collegalo a WSL:
usbipd attach --wsl --busid <id>


In WSL, controlla che ci sia:
ls /dev/input/js0

Se avevi disattivato `compose.override.yaml`, riattivalo da `docker_ws`,altrimenti il joystick non arriva al container:
mv compose.override.yaml.off compose.override.yaml

Se il container era già acceso senza joystick, spegnilo prima, sempre da `docker_ws`:
docker compose down

Terminale 1:
cd docker_ws
. terminal.sh
colcon build --symlink-install
source install/setup.bash
ros2 launch patrol_system simulazione.launch.py

Terminale 2 (nuovo terminale, stesso container). Dalla radice del repository:
cd docker_ws
. terminal.sh
source install/setup.bash
ros2 launch patrol_system teleop_ps4.launch.py

Per muovere il robot tieni premuto L1.

### 3. Guidare il robot con la tastiera (senza joystick)

Senza joystick il container probabilmente non parte. Se esiste `compose.override.yaml`, disattivalo con questo comando in WSL, da `docker_ws`:
mv compose.override.yaml compose.override.yaml.off

Terminale 1 (container):
cd docker_ws
. terminal.sh
source install/setup.bash
ros2 launch patrol_system simulazione.launch.py

Terminale 2 (nuovo terminale, con il container già in esecuzione).
cd docker_ws
. terminal.sh
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true

### 4. Navigazione dei 9 waypoint

Non servono né teleop né joystick. Il launch avvia già la simulazione aprendo Gazebo e RViz. Se è ancora aperta la simulazione del punto 2 o 3, chiudila prima con Ctrl+C.

Terminale 1 (container):
source install/setup.bash
ros2 launch patrol_system patrol.launch.py bt:=true

Terminale 2 (nuovo terminale). Dalla radice del repository:
cd docker_ws
. terminal.sh
source install/setup.bash

Quando il robot ha iniziato a muoversi, stampa il waypoint a cui sta andando:
ros2 topic echo /patrol/current_waypoint
