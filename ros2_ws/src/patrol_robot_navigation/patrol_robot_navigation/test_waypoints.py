"""Giro dei waypoint con Nav2: WP2..WP9 in sequenza, poi ritorno a WP1."""
import math
import os

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.signals import SignalHandlerOptions
import yaml


def make_pose(x, y, yaw):
    """Crea una PoseStamped nel frame map (stamp a zero: ultima TF disponibile)."""
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def load_route():
    """Legge waypoints.yaml e restituisce la posa di partenza e le mete in map."""
    path = os.path.join(
        get_package_share_directory('patrol_robot_navigation'), 'config', 'waypoints.yaml')
    with open(path) as f:
        cfg = yaml.safe_load(f)

    # map = world - origine di WP1 (sola traslazione, gli angoli non cambiano)
    off = cfg['map_offset']
    points = {
        w['name']: (w['x'] - off['x'], w['y'] - off['y'], w['yaw'])
        for w in cfg['waypoints']
    }
    home = cfg['charging_waypoint']
    names = [n for n in points if n != home] + [home]

    goals = []
    for i, name in enumerate(names):
        x, y, yaw = points[name]
        # Orientamento verso la meta successiva; all'arrivo in WP1 resta quello del file.
        if i + 1 < len(names):
            next_x, next_y, _ = points[names[i + 1]]
            yaw = math.atan2(next_y - y, next_x - x)
        goals.append((name, make_pose(x, y, yaw)))

    return make_pose(*points[home]), goals


def main():
    """Esegue un giro completo e stampa l'esito di ogni waypoint."""
    # Import locale: patrol_tree importa a sua volta load_route da questo modulo.
    from patrol_robot_navigation.behaviors.patrol_tree import (
        TIMEOUT_NAV2_S, wait_for_bt_navigator)

    # Senza i gestori di rclpy, Ctrl+C lascia il contesto attivo per annullare la meta.
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    navigator = BasicNavigator()
    try:
        start, goals = load_route()
        # Il robot deve trovarsi in WP1: posizione (0, 0), yaw di WP1.
        navigator.setInitialPose(start)
        if not wait_for_bt_navigator(navigator):
            navigator.get_logger().error(
                f'bt_navigator non attivo dopo {TIMEOUT_NAV2_S:.0f} s: il giro NON parte. '
                'Controllare il log di Nav2 e rilanciare.')
            raise SystemExit(1)

        for name, pose in goals:
            label = f"WP {name.removeprefix('WP')}"
            if not navigator.goToPose(pose):
                print(f'{label}: failed (meta rifiutata)', flush=True)
                continue
            while not navigator.isTaskComplete():
                pass

            result = navigator.getResult()
            if result == TaskResult.SUCCEEDED:
                print(f'{label} raggiunto', flush=True)
            else:
                print(f'{label}: {result.name.lower()}', flush=True)
    except KeyboardInterrupt:
        navigator.cancelTask()
    finally:
        navigator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
