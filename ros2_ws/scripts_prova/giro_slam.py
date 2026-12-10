#!/usr/bin/env python3
"""Giro lento dei 9 waypoint per costruire la mappa SLAM (script di prova, fuori dal pacchetto).

La mappa di slam_toolbox nasce nella posa di spawn (WP1): l'origine e' WP1 e l'asse x
punta dove guarda il robot (yaw di WP1, cioe' pi). I waypoint (frame world) vengono
traslati e ruotati in quel frame. La posizione del robot e' la TF map -> base_link.
Si ferma se un ostacolo entra nella sagoma del robot. Invia sempre uno stop finale.

Uso: giro_slam.py        giro completo, il robot parte da WP1
     giro_slam.py WP7    riprende puntando a WP7 (SLAM ancora acceso, tratto libero)
"""
import math
import sys

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformException, TransformListener
import yaml

WP_FILE = '/home/rosuser/Desktop/ros2_ws/src/patrol_system/config/waypoints.yaml'
V_LIN = 0.10          # m/s massimo
W_ROT = 0.30          # rad/s massimo
TOL_POS = 0.10
TOL_YAW = 0.05
LOOKAHEAD = 0.5       # m, punto inseguito sul tratto: tiene il robot in mezzo alla corsia
LIDAR_X = 0.08        # m, posizione del LiDAR rispetto a base_link
ROT_RADIUS = 0.30     # m, spazio libero per ruotare (il robot occupa 0.28)
STOP_X = 0.45         # m davanti a base_link (muso a 0.25)
STOP_HALF_Y = 0.20    # m ai lati (ruote a 0.17)


def norm(a):
    return math.atan2(math.sin(a), math.cos(a))


class Giro(Node):
    def __init__(self):
        super().__init__('giro_slam', parameter_overrides=[
            rclpy.parameter.Parameter('use_sim_time', value=True)])
        with open(WP_FILE) as f:
            cfg = yaml.safe_load(f)
        wps = cfg['waypoints']
        names = [w['name'] for w in wps]
        home = wps[names.index(cfg['charging_waypoint'])]
        c, s = math.cos(home['yaw']), math.sin(home['yaw'])

        def to_map(w):
            dx, dy = w['x'] - home['x'], w['y'] - home['y']
            return (c * dx + s * dy, -s * dx + c * dy)

        loop = [to_map(w) for w in wps] + [to_map(wps[0])]
        first = max(1, names.index(sys.argv[1])) if len(sys.argv) >= 2 else 1
        self.path = loop
        self.names = names + [names[0]]
        self.idx = first
        self.phase = 'rotate'
        self.points = None
        self.abort = None
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(LaserScan, '/scan', self.on_scan, 10)
        self.create_timer(0.1, self.tick)
        self.get_logger().info('Percorso (map): %s' % [
            (round(x, 2), round(y, 2)) for x, y in loop])

    def pose(self):
        try:
            t = self.buffer.lookup_transform('map', 'base_link', Time()).transform
        except TransformException:
            return None
        q = t.rotation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        return t.translation.x, t.translation.y, yaw

    def on_scan(self, m):
        pts = []
        for i, r in enumerate(m.ranges):
            if m.range_min < r < m.range_max:
                a = m.angle_min + i * m.angle_increment
                pts.append((LIDAR_X + r * math.cos(a), r * math.sin(a)))
        self.points = pts

    def send(self, v, w):
        m = TwistStamped()
        m.header.stamp = self.get_clock().now().to_msg()
        m.header.frame_id = 'base_link'
        m.twist.linear.x = float(v)
        m.twist.angular.z = float(w)
        self.pub.publish(m)

    def stop(self):
        for _ in range(5):
            self.send(0.0, 0.0)

    def tick(self):
        pose = self.pose()
        if pose is None or self.points is None:
            self.get_logger().info('Aspetto TF map->base_link e /scan...',
                                   throttle_duration_sec=5.0)
            return
        if self.abort or self.idx >= len(self.path):
            return
        x, y, yaw = pose
        ax, ay = self.path[self.idx - 1]
        bx, by = self.path[self.idx]
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        along = (x - ax) * ux + (y - ay) * uy
        if math.hypot(bx - x, by - y) < TOL_POS or along >= length:
            self.get_logger().info('Raggiunto punto %d/%d (map %.2f, %.2f)' % (
                self.idx, len(self.path) - 1, x, y))
            self.idx += 1
            self.phase = 'rotate'
            self.send(0.0, 0.0)
            return
        ahead = min(length, max(0.0, along) + LOOKAHEAD)
        err = norm(math.atan2(ay + uy * ahead - y, ax + ux * ahead - x) - yaw)
        if self.phase == 'rotate':
            near = min((math.hypot(px, py) for px, py in self.points), default=math.inf)
            if abs(err) < TOL_YAW:
                self.phase = 'drive'
                self.send(0.0, 0.0)
            elif near < ROT_RADIUS:
                self.abort = 'ostacolo a %.2f m durante la rotazione' % near
            else:
                self.send(0.0, math.copysign(min(W_ROT, max(0.08, abs(err))), err))
            return
        front = [px for px, py in self.points if 0.0 < px < STOP_X and abs(py) < STOP_HALF_Y]
        if front:
            self.abort = 'ostacolo a %.2f m davanti a base_link' % min(front)
        elif abs(err) > 0.35:  # fuori rotta: riallinea
            self.phase = 'rotate'
            self.send(0.0, 0.0)
        else:
            v = min(V_LIN, max(0.03, 0.5 * math.hypot(bx - x, by - y)))
            self.send(v, max(-0.2, min(0.2, err)))


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    n = Giro()
    try:
        while rclpy.ok() and n.idx < len(n.path) and not n.abort:
            rclpy.spin_once(n, timeout_sec=0.1)
    except KeyboardInterrupt:
        n.abort = 'interrotto'
    finally:
        if rclpy.ok():
            n.stop()
        if n.abort:
            nxt = n.names[min(n.idx, len(n.names) - 1)]
            print('STOP: %s (stavo andando a %s)' % (n.abort, nxt))
        else:
            print('Giro completato, ritorno in WP1')
        rclpy.try_shutdown()
    sys.exit(1 if n.abort else 0)


if __name__ == '__main__':
    main()
