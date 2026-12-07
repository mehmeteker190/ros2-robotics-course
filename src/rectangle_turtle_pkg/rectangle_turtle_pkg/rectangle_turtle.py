#!/usr/bin/env python3
"""rectangle_turtle: Turtlesim ile 3x2 dikdörtgen çizen reaktif FSM düğümü.

Durumlar: INIT -> MOVE_FORWARD -> ROTATE -> (MOVE_FORWARD ...) -> DONE
- Bloklayıcı while / time.sleep() yok; kararlar timer callback'inde verilir.
- Float karşılaştırmaları == ile değil, tolerans penceresi (deadband) ile.
- Açı farkları atan2(sin, cos) ile [-pi, +pi] aralığına normalize edilir.
- Bonus 1: P-kontrolör ile hedefe yaklaşırken hız oransal olarak düşürülür.
- Bonus 2: /turtle1/set_pen servisi ile her kenar farklı renkte çizilir
  (servis asenkron çağrılır, cevap gelene kadar FSM bekler ama bloklamaz).
"""

import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim_msgs.msg import Pose
from turtlesim_msgs.srv import SetPen

# Kenar uzunlukları (birim), saat yönünün tersine çizilir
EDGES = [3.0, 2.0, 3.0, 2.0]

# Tolerans pencereleri (deadband)
DIST_TOLERANCE = 0.01   # birim
ANGLE_TOLERANCE = 0.01  # rad (~0.57 derece)

CONTROL_PERIOD = 0.02   # s -> 50 Hz kontrol döngüsü

# P-kontrolör kazançları ve hız sınırları
KP_LINEAR = 1.5         # mesafe hatası -> doğrusal hız
KP_ANGULAR = 3.0        # dönüşte açı hatası -> açısal hız
KP_HEADING = 2.0        # düz giderken yön sapmasını düzeltme
MAX_LINEAR = 1.0
MIN_LINEAR = 0.05       # hedefe çok yakınken durup kalmasın diye
MAX_ANGULAR = 1.5
MIN_ANGULAR = 0.1

# Bonus 2: kenar renkleri (ad, (R, G, B)) ve kalem kalınlığı
PEN_COLORS = [
    ('Kırmızı', (255, 0, 0)),
    ('Yeşil', (0, 255, 0)),
    ('Mavi', (0, 0, 255)),
    ('Sarı', (255, 255, 0)),
]
PEN_WIDTH = 3


def normalize_angle(angle):
    """Açıyı [-pi, +pi] aralığına getirir (wrap-around)."""
    return math.atan2(math.sin(angle), math.cos(angle))


def clamp(value, low, high):
    return max(low, min(high, value))


class RectangleTurtle(Node):

    def __init__(self):
        super().__init__('rectangle_turtle')

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.timer = self.create_timer(CONTROL_PERIOD, self.control_loop)

        self.pose = None
        self.state = 'INIT'
        self.edge_index = 0

        self.start_x = 0.0
        self.start_y = 0.0
        self.initial_theta = 0.0
        self.target_theta = 0.0

        self.dist_error = 0.0
        self.angle_error = 0.0

        self.pen_future = None  # bekleyen set_pen isteği

        self.get_logger().info(
            'rectangle_turtle başlatıldı, /turtle1/pose bekleniyor...')

    # ------------------------------------------------------------------
    # Callback'ler
    # ------------------------------------------------------------------
    def pose_callback(self, msg):
        # Callback sadece en güncel pozu saklar; kararlar control_loop'ta.
        self.pose = msg

    def control_loop(self):
        if self.pose is None:
            return  # henüz pose gelmedi

        if self.state == 'INIT':
            self.handle_init()
        elif self.state == 'MOVE_FORWARD':
            self.handle_move_forward()
        elif self.state == 'ROTATE':
            self.handle_rotate()
        elif self.state == 'DONE':
            self.publish_velocity(0.0, 0.0)

    # ------------------------------------------------------------------
    # Durum işleyicileri
    # ------------------------------------------------------------------
    def handle_init(self):
        if not self.pen_client.service_is_ready():
            self.get_logger().info(
                '/turtle1/set_pen servisi bekleniyor...',
                throttle_duration_sec=2.0)
            return
        self.initial_theta = self.pose.theta
        self.get_logger().info(
            f'Pose alındı: x={self.pose.x:.3f}, y={self.pose.y:.3f}, '
            f'theta={self.pose.theta:.4f} rad')
        self.start_edge()

    def handle_move_forward(self):
        # Kalem rengi değişmeden yürüme; future'ı her tick'te yokla
        if self.pen_future is not None:
            if not self.pen_future.done():
                self.publish_velocity(0.0, 0.0)
                return
            color_name = PEN_COLORS[self.edge_index][0]
            self.get_logger().info(f'Kalem rengi ayarlandı: {color_name}')
            self.pen_future = None

        length = EDGES[self.edge_index]
        distance = math.hypot(self.pose.x - self.start_x,
                              self.pose.y - self.start_y)
        self.dist_error = length - distance

        # == yerine tolerans; aşma (negatif hata) durumunu da yakalar
        if self.dist_error <= DIST_TOLERANCE:
            self.publish_velocity(0.0, 0.0)
            self.get_logger().info(
                f'Kenar {self.edge_index + 1} bitti: d={distance:.4f} '
                f'(hedef {length:.1f}, hata {self.dist_error:+.4f})')
            self.target_theta = normalize_angle(
                self.initial_theta + (self.edge_index + 1) * math.pi / 2)
            self.state = 'ROTATE'
            self.get_logger().info(
                f'MOVE_FORWARD -> ROTATE (hedef açı '
                f'{self.target_theta:.4f} rad)')
            return

        # P-kontrol: hedefe yaklaştıkça yavaşla
        linear = clamp(KP_LINEAR * self.dist_error, MIN_LINEAR, MAX_LINEAR)

        # Düz giderken küçük yön sapmalarını düzelt
        heading_error = normalize_angle(self.target_theta - self.pose.theta)
        angular = clamp(KP_HEADING * heading_error, -MAX_ANGULAR, MAX_ANGULAR)

        self.publish_velocity(linear, angular)

    def handle_rotate(self):
        self.angle_error = normalize_angle(self.target_theta - self.pose.theta)

        if abs(self.angle_error) <= ANGLE_TOLERANCE:
            self.publish_velocity(0.0, 0.0)
            self.get_logger().info(
                f'Dönüş bitti: theta={self.pose.theta:.4f} rad '
                f'(hata {self.angle_error:+.4f})')
            self.edge_index += 1
            if self.edge_index >= len(EDGES):
                self.finish()
            else:
                self.start_edge()
            return

        # P-kontrol: hedef açıya yaklaştıkça açısal hızı düşür
        magnitude = clamp(abs(KP_ANGULAR * self.angle_error),
                          MIN_ANGULAR, MAX_ANGULAR)
        self.publish_velocity(0.0, math.copysign(magnitude, self.angle_error))

    # ------------------------------------------------------------------
    # Yardımcılar
    # ------------------------------------------------------------------
    def start_edge(self):
        # Her kenarın başında referans konum saklanır
        self.start_x = self.pose.x
        self.start_y = self.pose.y
        self.target_theta = normalize_angle(
            self.initial_theta + self.edge_index * math.pi / 2)
        self.request_pen_color(self.edge_index)
        self.state = 'MOVE_FORWARD'
        self.get_logger().info(
            f'-> MOVE_FORWARD: kenar {self.edge_index + 1}/{len(EDGES)}, '
            f'L={EDGES[self.edge_index]:.1f}, '
            f'başlangıç=({self.start_x:.3f}, {self.start_y:.3f})')

    def request_pen_color(self, index):
        _, (red, green, blue) = PEN_COLORS[index % len(PEN_COLORS)]
        request = SetPen.Request()
        request.r = red
        request.g = green
        request.b = blue
        request.width = PEN_WIDTH
        request.off = 0
        self.pen_future = self.pen_client.call_async(request)

    def finish(self):
        self.state = 'DONE'
        self.publish_velocity(0.0, 0.0)
        self.timer.cancel()
        self.get_logger().info(
            f'DONE: x={self.pose.x:.3f}, y={self.pose.y:.3f}, '
            f'theta={self.pose.theta:.4f} rad. Robot 0.0 hızla durdu.')

    def publish_velocity(self, linear, angular):
        twist = Twist()
        twist.linear.x = float(linear)
        twist.angular.z = float(angular)
        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = RectangleTurtle()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.publish_velocity(0.0, 0.0)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
