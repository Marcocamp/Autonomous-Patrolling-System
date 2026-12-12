# Autonomous-Patrolling-System
Development of a mobile robot capable of patrolling an environment in complete autonomy, independently managing its energy consumption.

## Getting Started

1. Clone the repository.
2. Follow the setup instructions in [docker_ws/README.md](docker_ws/README.md).
3. Build and test the ROS 2 packages as described in [ros2_ws/README.md](ros2_ws/README.md).

## Repository Structure

- `docker_ws/`: Docker and Docker Compose configuration for the ROS 2 Jazzy + Gazebo Harmonic environment.
- `ros2_ws/`: ROS 2 workspace containing the robot packages (see [ros2_ws/README.md](ros2_ws/README.md)).

## Mondo magazzino (attuale)
AWS Small Warehouse (licenza MIT-0, vedi `ros2_ws/src/patrol_system/models/LICENSE`) adattato a Gazebo Harmonic, con corsia verde per il pattugliamento.
- Mondo: `ros2_ws/src/patrol_system/worlds/magazzino.sdf`
- Modelli: `ros2_ws/src/patrol_system/models/`
- Waypoint: `ros2_ws/src/patrol_system/config/waypoints.yaml`

Avvio, dentro il container (Gazebo e `patrol_robot` in WP1):

```bash
ros2 launch /home/rosuser/Desktop/ros2_ws/src/patrol_system/launch/simulazione.launch.py
```

La mappa per Nav2/AMCL è `ros2_ws/src/patrol_system/maps/magazzino.yaml` (usata da `localizzazione.launch.py`).

### Waypoint
Frame `world` di Gazebo, metri e radianti. Giro chiuso di circa 48,5 m; WP1 è la nicchia di ricarica.
Nella mappa salvata: coordinate `map` = coordinate `world` - (-1.00, 9.22).

| Nome | x | y | yaw | Posizione |
|---|---|---|---|---|
| WP1 | -1.00 | 9.22 | -1.5708 | nicchia di ricarica, alto centro |
| WP2 | -3.77 | 9.22 | -1.5708 | angolo alto sinistra |
| WP3 | -3.77 | 3.92 | -1.5708 | lato sinistro |
| WP4 | -3.77 | -4.16 | -1.5708 | lato sinistro |
| WP5 | -3.77 | -9.46 | 0.0 | angolo basso sinistra |
| WP6 | 1.78 | -9.46 | 1.5708 | angolo basso destra |
| WP7 | 1.78 | -4.16 | 1.5708 | lato destro |
| WP8 | 1.78 | 3.92 | 1.5708 | lato destro |
| WP9 | 1.78 | 9.22 | 3.1416 | angolo alto destra |

![Percorso di pattugliamento e waypoint](docs/percorso_waypoint.png)

## Mappa del magazzino
File: `ros2_ws/src/patrol_system/maps/magazzino.pgm` e `magazzino.yaml`.

- Creata con `slam_toolbox` e il robot `patrol_robot`, partendo da WP1 (yaw π).
- Poi ruotata di 180°, così gli assi sono paralleli a quelli di Gazebo.
- L'origine del frame `map` è WP1: (-1.00, 9.22) nel frame `world`.
- Regola di conversione: `map` = `world` − (−1.00, 9.22).
- Posa iniziale di AMCL (robot in WP1): `x = 0`, `y = 0`, `yaw = -1.5708` (spalle al muro nord, sguardo verso -y).

