# patrol_robot_description

ROS 2 package containing the URDF/Xacro model, Gazebo plugin tags, and RViz visualization launch files for the autonomous patrolling robot (`patrol_robot`).

## Robot Specifications

- **Kinematics**: Differential drive (`base_link` centered at the drive axle) with a front passive caster wheel.
- **Chassis**: `0.38 m x 0.26 m x 0.11 m` (`2.2 kg`), `0.035 m` ground clearance.
- **Drive wheels**: `0.06 m` radius, `0.035 m` width, `0.305 m` wheel separation (`0.15 kg` each).
- **Front caster**: `0.0175 m` radius, zero-friction contact in Gazebo (`0.08 kg`).
- **Sensors**: 360-degree 2D GPU LiDAR (`laser_frame`) mounted on top of the chassis (`10 Hz`, `360` samples, range `0.15 m - 12.0 m`, Gaussian noise `stddev = 0.01`).

## Package Structure

- `urdf/robot.urdf.xacro`: Top-level Xacro entry point assembling the robot model.
- `urdf/robot_properties.xacro`: Shared geometric, mass, and sensor parameters.
- `urdf/inertial_macros.xacro`: Analytical inertia tensor macros for box, cylinder, and sphere links.
- `urdf/robot_core.xacro`: Chassis, parameterized differential-drive wheels, and front caster.
- `urdf/lidar.xacro`: 2D planar LiDAR link and Gazebo `gpu_lidar` sensor definition.
- `urdf/gazebo_control.xacro`: Gazebo `DiffDrive` and `JointStatePublisher` system plugins.
- `launch/`: Launch files for `robot_state_publisher` and standalone RViz inspection.
- `rviz/robot.rviz`: Preconfigured RViz2 layout displaying `RobotModel` and `TF`.

## Launch Files

- `robot_description.launch.py`: Starts `robot_state_publisher` from `robot.urdf.xacro`.

  ```bash
  ros2 launch patrol_robot_description robot_description.launch.py
  ```

- `rviz.launch.py`: Starts `robot_state_publisher`, `joint_state_publisher`, and `rviz2` for standalone model inspection.

  ```bash
  ros2 launch patrol_robot_description rviz.launch.py
  ```
