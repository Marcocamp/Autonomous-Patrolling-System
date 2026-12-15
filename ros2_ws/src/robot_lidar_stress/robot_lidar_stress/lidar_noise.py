import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class LidarNoiseNode(Node):
    def __init__(self):
        super().__init__('lidar_noise')
        self.declare_parameter('noise_stddev', 0.05)
        self.declare_parameter('input_topic', '/scan')
        self.declare_parameter('output_topic', '/scan_noisy')

        input_topic = self.get_parameter('input_topic').get_parameter_value().string_value
        output_topic = self.get_parameter('output_topic').get_parameter_value().string_value
        stddev = self.get_parameter('noise_stddev').get_parameter_value().double_value

        self.pub = self.create_publisher(LaserScan, output_topic, qos_profile_sensor_data)
        self.sub = self.create_subscription(
            LaserScan, input_topic, self.scan_callback, qos_profile_sensor_data
        )
        self.sub  # prevent unused variable warning

        self.get_logger().info(
            f'lidar_noise avviato: {input_topic} -> {output_topic} (noise_stddev={stddev:.3f} m)'
        )

    def scan_callback(self, msg: LaserScan):
        stddev = self.get_parameter('noise_stddev').get_parameter_value().double_value

        noisy_msg = LaserScan()
        noisy_msg.header = msg.header
        noisy_msg.angle_min = msg.angle_min
        noisy_msg.angle_max = msg.angle_max
        noisy_msg.angle_increment = msg.angle_increment
        noisy_msg.time_increment = msg.time_increment
        noisy_msg.scan_time = msg.scan_time
        noisy_msg.range_min = msg.range_min
        noisy_msg.range_max = msg.range_max
        noisy_msg.intensities = list(msg.intensities)

        if stddev <= 0.0:
            noisy_msg.ranges = list(msg.ranges)
        else:
            ranges = np.array(msg.ranges, dtype=np.float32)
            valid_mask = (
                np.isfinite(ranges)
                & (ranges >= msg.range_min)
                & (ranges <= msg.range_max)
            )
            noise = np.random.normal(0.0, stddev, size=ranges.shape).astype(np.float32)
            ranges[valid_mask] = np.clip(
                ranges[valid_mask] + noise[valid_mask],
                msg.range_min,
                msg.range_max,
            )
            noisy_msg.ranges = ranges.tolist()

        self.pub.publish(noisy_msg)


def main(args=None):
    rclpy.init(args=args)
    node = LidarNoiseNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()