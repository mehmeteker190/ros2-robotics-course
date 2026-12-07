import signal

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from mehmet_interfaces.msg import ObstacleAlert


class Yayinci(Node):
    def __init__(self):
        super().__init__('yayinci')
        self.pub = self.create_publisher(ObstacleAlert, 'engel', 10)
        self.timer = self.create_timer(0.5, self.yayinla)
        self.menzil = 2.0
        self.esik = 0.5

    def yayinla(self):
        msg = ObstacleAlert()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_scan'
        msg.sensor_name = 'lidar'
        msg.distance = float(self.menzil)
        msg.is_critical = self.menzil < self.esik
        msg.angle = 0.3
        self.pub.publish(msg)
        self.get_logger().info(
            f'menzil={msg.distance:.2f} m kritik={msg.is_critical}')
        self.menzil -= 0.1
        if self.menzil < 0.1:
            self.menzil = 2.0


def main():
    # ros2 run, Ctrl+C sinyalini (SIGINT) dugume bir kez daha iletir.
    # Ilk SIGINT'te KeyboardInterrupt firlat, sonrakileri yok say.
    durduruldu = False

    def sigint_isleyici(signum, frame):
        nonlocal durduruldu
        if not durduruldu:
            durduruldu = True
            raise KeyboardInterrupt

    signal.signal(signal.SIGINT, sigint_isleyici)

    rclpy.init()
    node = Yayinci()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
