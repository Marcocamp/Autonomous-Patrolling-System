import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import BatteryState
from std_srvs.srv import SetBool


class BatteryNode(Node):
    """Simula la scarica della batteria (da /odom) e la ricarica (da /battery/set_charging)."""

    def __init__(self):
        super().__init__('battery_node')

        # Dichiarazione e lettura compatta dei parametri (caricati da config/battery_params.yaml)
        self.consumo_per_metro = (
            self.declare_parameter('consumo_per_metro', 1.0)
            .get_parameter_value()
            .double_value
        )
        self.consumo_per_secondo = (
            self.declare_parameter('consumo_per_secondo', 0.0)
            .get_parameter_value()
            .double_value
        )
        self.velocita_ricarica = (
            self.declare_parameter('velocita_ricarica', 5.0)
            .get_parameter_value()
            .double_value
        )
        batteria_init = (
            self.declare_parameter('batteria_iniziale', 100.0)
            .get_parameter_value()
            .double_value
        )
        self.batteria_ripartenza = (
            self.declare_parameter('batteria_ripartenza', 100.0)
            .get_parameter_value()
            .double_value
        )
        # Parametri condivisi nello YAML per il motore decisionale / BT
        self.declare_parameter('soglia_critica', 10.0)
        self.declare_parameter('margine', 1.2)
        self.declare_parameter('riserva', 2.0)

        # Saturazione (clamping) del livello iniziale nell'intervallo [0.0, 100.0]
        self.battery_pct = max(0.0, min(100.0, batteria_init))

        # Variabili di stato interno
        self.is_charging = False
        self.last_odom_x = None
        self.last_odom_y = None
        self.total_distance_m = 0.0

        # Publisher, Subscriber e Service Server
        self.battery_pub = self.create_publisher(BatteryState, '/battery_state', 10)
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10
        )
        self.odom_sub  # evita warning su variabile non usata
        self.charging_srv = self.create_service(
            SetBool, '/battery/set_charging', self.set_charging_callback
        )

        # Timer periodico a 2 Hz (T = 0.5 s)
        self.timer_period = 0.5
        self.timer = self.create_timer(self.timer_period, self.timer_callback)

        self.get_logger().info(
            f'battery_node avviato: batteria_iniziale={self.battery_pct:.1f}%, '
            f'c={self.consumo_per_metro:.2f}%/m, ricarica={self.velocita_ricarica:.2f}%/s'
        )

    def set_charging_callback(self, request, response):
        """Avvia o arresta la ricarica della batteria tramite servizio SetBool."""
        self.is_charging = bool(request.data)
        response.success = True
        stato = 'avviata' if self.is_charging else 'fermata'
        response.message = (
            f'Ricarica {stato} (livello attuale: {self.battery_pct:.1f}%)'
        )
        self.get_logger().info(response.message)
        return response

    def odom_callback(self, msg: Odometry):
        """Calcola la distanza euclidea percorsa e aggiorna la scarica lineare."""
        curr_x = msg.pose.pose.position.x
        curr_y = msg.pose.pose.position.y

        # Primo campione odometrico: inizializza il riferimento senza scalare carica
        if self.last_odom_x is None or self.last_odom_y is None:
            self.last_odom_x = curr_x
            self.last_odom_y = curr_y
            return

        dx = curr_x - self.last_odom_x
        dy = curr_y - self.last_odom_y
        step_dist = math.sqrt(dx * dx + dy * dy)

        self.last_odom_x = curr_x
        self.last_odom_y = curr_y

        if not self.is_charging and step_dist > 0.0:
            self.total_distance_m += step_dist
            self.battery_pct = max(
                0.0, self.battery_pct - step_dist * self.consumo_per_metro
            )

    def timer_callback(self):
        """Aggiorna la dinamica temporale (ricarica/consumo passivo) e pubblica a 2 Hz."""
        if self.is_charging:
            self.battery_pct = min(
                100.0,
                self.battery_pct + self.velocita_ricarica * self.timer_period,
            )
        elif self.consumo_per_secondo > 0.0:
            self.battery_pct = max(
                0.0,
                self.battery_pct - self.consumo_per_secondo * self.timer_period,
            )

        msg = BatteryState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.percentage = float(self.battery_pct / 100.0)

        if self.is_charging:
            msg.power_supply_status = (
                BatteryState.POWER_SUPPLY_STATUS_FULL
                if self.battery_pct >= self.batteria_ripartenza
                else BatteryState.POWER_SUPPLY_STATUS_CHARGING
            )
        else:
            msg.power_supply_status = (
                BatteryState.POWER_SUPPLY_STATUS_FULL
                if self.battery_pct >= 100.0
                else BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
            )

        self.battery_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = BatteryNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()