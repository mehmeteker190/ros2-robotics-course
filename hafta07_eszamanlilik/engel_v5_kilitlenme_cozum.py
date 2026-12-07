"""Hafta 7 - Görev 3 çözümü: KİLİTLERİ HER YERDE AYNI SIRADA AL

Sürüm 4 ile aynı senaryo. Tek fark: kacinma da önce kilit_engel, sonra kilit_komut alıyor.
Kilit sırası her yerde aynı olunca döngüsel bekleme oluşamaz -> kilitlenme olmaz.

Çalıştır:  python3 engel_v5_kilitlenme_cozum.py
"""
import threading
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class EngelDugumu(Node):
    def __init__(self):
        super().__init__('engel_v5_kilitlenme_cozum')
        self.kilit_engel = threading.Lock()
        self.kilit_komut = threading.Lock()
        self.menzil = 2.0
        self.hiz = 0.0
        self.lidar_sayac = 0
        self.kacinma_sayac = 0
        self.onceki = (0, 0)

        self.create_timer(0.1, self.lidar_isle, callback_group=MutuallyExclusiveCallbackGroup())
        self.create_timer(0.17, self.kacinma, callback_group=MutuallyExclusiveCallbackGroup())
        self.create_timer(1.0, self.rapor, callback_group=MutuallyExclusiveCallbackGroup())

    def lidar_isle(self):
        with self.kilit_engel:                 # 1. kilit: engel
            self.menzil = 0.3 + (self.lidar_sayac % 20) * 0.1
            time.sleep(0.02)
            with self.kilit_komut:             # 2. kilit: komut
                if self.menzil < 0.5:
                    self.hiz = 0.0
        self.lidar_sayac += 1

    def kacinma(self):
        with self.kilit_engel:                 # 1. kilit: engel  (ARTIK AYNI SIRA)
            time.sleep(0.02)
            with self.kilit_komut:             # 2. kilit: komut
                self.hiz = 0.0 if self.menzil < 0.5 else 0.3
        self.kacinma_sayac += 1

    def rapor(self):
        simdi = (self.lidar_sayac, self.kacinma_sayac)
        if simdi == self.onceki:
            self.get_logger().warning(f'İLERLEME YOK! lidar={simdi[0]} kacinma={simdi[1]}')
        else:
            self.get_logger().info(f'lidar={simdi[0]} kacinma={simdi[1]}')
        self.onceki = simdi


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
        print(f'SONUÇ v5: lidar={node.lidar_sayac} kacinma={node.kacinma_sayac}')
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
