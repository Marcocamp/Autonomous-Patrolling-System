# Autonomous-Patrolling-System
Development of a mobile robot capable of patrolling an environment in complete autonomy, independently managing its energy consumption.

## Getting Started

1. Clone the repository.
2. Follow the setup instructions in [docker_ws/README.md](docker_ws/README.md).
3. Build and test the ROS 2 packages as described in [ros2_ws/README.md](ros2_ws/README.md).

## Repository Structure

- `docker_ws/`: Docker and Docker Compose configuration for the ROS 2 Jazzy + Gazebo Harmonic environment.
- `ros2_ws/`: ROS 2 workspace containing the robot packages (see [ros2_ws/README.md](ros2_ws/README.md)).

Giorno 1



## Simulazione con Nav2 e TurtleBot3 burger
> **Sezione superata:** il mondo del progetto è ora il magazzino (vedi sotto). La mappa `dqn_stage2_prova` resta finché non c'è quella nuova.

Il mondo del progetto è solo la stanza quadrata `turtlebot3_dqn_stage2` con il burger (`TURTLEBOT3_MODEL=burger` è già impostato nel container). Non usare `hexa_world`, `turtlebot3_world` né `nav2_bringup tb3_simulation_launch.py` (waffle fisso).
1. primo terminale (mondo Gazebo con burger)
ros2 launch turtlebot3_gazebo turtlebot3_dqn_stage2.launch.py x_pose:=-1.7 y_pose:=-1.7
2. Nav2 e AMCL: usare sempre e solo la mappa della stanza quadrata dqn_stage2 (ancora da creare). La mappa inclusa in `turtlebot3_navigation2` è di `turtlebot3_world` e NON va usata.

## Mondo magazzino (attuale)
AWS Small Warehouse (licenza MIT-0, vedi `ros2_ws/src/patrol_system/models/LICENSE`) adattato a Gazebo Harmonic, con corsia verde per il pattugliamento.
- Mondo: `ros2_ws/src/patrol_system/worlds/magazzino.sdf`
- Modelli: `ros2_ws/src/patrol_system/models/`
- Waypoint: `ros2_ws/src/patrol_system/config/waypoints.yaml`

Avvio, dentro il container (Gazebo e TurtleBot3 burger in WP1):

```bash
ros2 launch /home/rosuser/Desktop/ros2_ws/src/patrol_system/launch/simulazione.launch.py
```

Nav2/AMCL non è ancora pronto per questo mondo: serve la mappa del magazzino (`localizzazione.launch.py` usa ancora `dqn_stage2_prova`).

### Waypoint
Frame `world` di Gazebo, metri e radianti. Giro chiuso di circa 48,5 m; WP1 è la nicchia di ricarica.
Se la mappa SLAM parte dal robot in WP1: coordinate `map` = coordinate `world` - (-1.00, 9.22).

| Nome | x | y | yaw | Posizione |
|---|---|---|---|---|
| WP1 | -1.00 | 9.22 | 3.1416 | nicchia di ricarica, alto centro |
| WP2 | -3.77 | 9.22 | -1.5708 | angolo alto sinistra |
| WP3 | -3.77 | 3.92 | -1.5708 | lato sinistro |
| WP4 | -3.77 | -4.16 | -1.5708 | lato sinistro |
| WP5 | -3.77 | -9.46 | 0.0 | angolo basso sinistra |
| WP6 | 1.78 | -9.46 | 1.5708 | angolo basso destra |
| WP7 | 1.78 | -4.16 | 1.5708 | lato destro |
| WP8 | 1.78 | 3.92 | 1.5708 | lato destro |
| WP9 | 1.78 | 9.22 | 3.1416 | angolo alto destra |
