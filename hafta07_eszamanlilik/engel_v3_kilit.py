"""Hafta 7 - Sürüm 3: KOD İÇİNDE ÇÖZÜM (threading.Lock)

Sürüm 1 ile aynı senaryo ve yine ReentrantCallbackGroup. Fark: ortak veriye
yazma ve okuma bir kilitle (Lock) korunuyor. İki geriçağırım aynı anda
başlayabilir ama kilitli bölgeye aynı anda giremez.

Çalıştır:  python3 engel_v3_kilit.py
"""
import threading
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class EngelDugumu(Node):
    def __init__(self):
        super().__init__('engel_v3_kilit')
        self.menzil = 0.0
        self.menzil_tarama = 0
        self.aci = 0.0
        self.aci_tarama = 0
        self.tarama_no = 0
        self.okuma = 0
        self.bozuk = 0
        self.kilit = threading.Lock()                    # YENİ

        ortak_grup = ReentrantCallbackGroup()
        self.create_timer(0.01, self.lidar_isle, callback_group=ortak_grup)
        self.create_timer(0.005, self.kacinma, callback_group=ortak_grup)
        self.create_timer(1.0, self.rapor, callback_group=MutuallyExclusiveCallbackGroup())

    def lidar_isle(self):
        with self.kilit:                                 # YENİ
            self.tarama_no += 1
            k = self.tarama_no
            self.menzil = 0.5 + (k % 10) * 0.1
            self.menzil_tarama = k
            time.sleep(0.002)
            self.aci = (k % 36) * 10.0
            self.aci_tarama = k

    def kacinma(self):
        with self.kilit:                                 # YENİ
            menzil_k = self.menzil_tarama
            aci_k = self.aci_tarama
        self.okuma += 1
        if menzil_k != aci_k:
            self.bozuk += 1

    def rapor(self):
        self.get_logger().info(f'okuma={self.okuma}  bozuk={self.bozuk}')


def main():
    rclpy.init()
    node = EngelDugumu()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f'SONUÇ v3: okuma={node.okuma} bozuk={node.bozuk}')
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
