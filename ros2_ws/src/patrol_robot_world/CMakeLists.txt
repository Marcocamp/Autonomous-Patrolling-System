cmake_minimum_required(VERSION 3.8)
project(patrol_robot_world NONE)

# Pacchetto di soli dati: mondo Gazebo e modelli 3D.
find_package(ament_cmake REQUIRED)

# install(DIRECTORY) copia tutto l'albero, anche i file sciolti come models/LICENSE.
install(DIRECTORY worlds models DESTINATION share/${PROJECT_NAME})

ament_package()
