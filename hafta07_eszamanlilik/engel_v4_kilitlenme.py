"""Hafta 7 - Görev 3: KİLİTLENME (deadlock)

İki ortak kaynak, iki kilit:
  kilit_engel -> en yakın engel verisi
  kilit_komut -> hız komutu
lidar_isle : önce kilit_engel, sonra kilit_komut alır (engel yakınsa komutu sıfırlamak için)
kacinma    : önce kilit_komut, sonra kilit_engel alır (komutu yazarken engeli okumak için)
Kilitleri TERS SIRADA aldıkları için bir noktada ikisi de ötekinin kilidini bekler.
Program hata vermez ama sayaçlar artmayı bırakır.

Çalıştır:  python3 engel_v4_kilitlenme.py
"""
import os
import threading
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node


class EngelDugumu(Node):
    def __init__(self):
        super().__init__('engel_v4_kilitlenme')
        self.kilit_engel = threading.Lock()
        self.kilit_komut = threading.Lock()
        self.menzil = 2.0
        self.hiz = 0.0
        self.lidar_sayac = 0
        self.kacinma_sayac = 0
        self.onceki = (0, 0)

        # her geriçağırım kendi grubunda: aynı anda çalışabilirler ama kendileriyle çakışmazlar
        self.create_timer(0.1, self.lidar_isle, callback_group=MutuallyExclusiveCallbackGroup())
        self.create_timer(0.17, self.kacinma, callback_group=MutuallyExclusiveCallbackGroup())
        self.create_timer(1.0, self.rapor, callback_group=MutuallyExclusiveCallbackGroup())

    def lidar_isle(self):
        with self.kilit_engel:                 # 1. kilit: engel
            self.menzil = 0.3 + (self.lidar_sayac % 20) * 0.1
            time.sleep(0.02)                   # tarama işleniyor
            with self.kilit_komut:             # 2. kilit: komut
                if self.menzil < 0.5:
                    self.hiz = 0.0
        self.lidar_sayac += 1

    def kacinma(self):
        with self.kilit_komut:                 # 1. kilit: komut  (TERS SIRA!)
            time.sleep(0.02)                   # komut hesaplanıyor
            with self.kilit_engel:             # 2. kilit: engel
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
        print(f'SONUÇ v4: lidar={node.lidar_sayac} kacinma={node.kacinma_sayac}')
        # Kilitlenen iki iş parçacığı hiç bitmeyeceği için normal kapatma da takılır.
        # Bu yüzden süreci os._exit ile zorla bitiriyoruz.
        os._exit(0)


if __name__ == '__main__':
    main()
