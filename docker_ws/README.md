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