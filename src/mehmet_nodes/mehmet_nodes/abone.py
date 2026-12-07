import signal

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from mehmet_interfaces.msg import ObstacleAlert


class Abone(Node):
    def __init__(self):
        super().__init__('abone')
        self.sub = self.create_subscription(
            ObstacleAlert, 'engel', self.geldi, 10)

    def geldi(self, msg):
        if msg.is_critical:
            self.get_logger().warning(
                f'KRİTİK: {msg.sensor_name} engeli {msg.distance:.2f} m')
        else:
            self.get_logger().info(f'menzil {msg.distance:.2f} m')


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
    node = Abone()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
