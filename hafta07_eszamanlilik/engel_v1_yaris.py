"""Hafta 7 - Sürüm 1: YARIŞ DURUMU (düzeltme yok)

Senaryo: LiDAR işleme geriçağırımı en yakın engelin MENZİLİNİ ve AÇISINI hesaplayıp
ortak değişkenlere yazıyor. Kaçınma geriçağırımı bu ikisini okuyup hız komutu üretiyor.
Değişmez: menzil ve açı AYNI taramadan gelmeli (menzil_tarama == aci_tarama).

İki geriçağırım aynı ReentrantCallbackGroup içinde, MultiThreadedExecutor ile
aynı anda çalışabiliyor -> okuyucu, yazma yarıdayken okuyabiliyor.

Çalıştır:  python3 engel_v1_yaris.py
"""
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class EngelDugumu(Node):
    def __init__(self):
        super().__init__('engel_v1_yaris')
        # ortak veri
        self.menzil = 0.0
        self.menzil_tarama = 0
        self.aci = 0.0
        self.aci_tarama = 0
        self.tarama_no = 0
        # sayaçlar
        self.okuma = 0
        self.bozuk = 0

        ortak_grup = ReentrantCallbackGroup()
        self.create_timer(0.01, self.lidar_isle, callback_group=ortak_grup)    # 100 Hz yazıcı
        self.create_timer(0.005, self.kacinma, callback_group=ortak_grup)      # 200 Hz okuyucu
        self.create_timer(1.0, self.rapor, callback_group=MutuallyExclusiveCallbackGroup())

    def lidar_isle(self):
        self.tarama_no += 1
        k = self.tarama_no
        self.menzil = 0.5 + (k % 10) * 0.1
        self.menzil_tarama = k
        time.sleep(0.002)               # açıyı hesaplamak zaman alıyor
        self.aci = (k % 36) * 10.0
        self.aci_tarama = k

    def kacinma(self):
        menzil_k = self.menzil_tarama
        aci_k = self.aci_tarama
        self.okuma += 1
        if menzil_k != aci_k:
            self.bozuk += 1             # menzil ile açı farklı taramalardan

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
        print(f'SONUÇ v1: okuma={node.okuma} bozuk={node.bozuk}')
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
