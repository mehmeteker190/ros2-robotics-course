"""Görev 2 - Yöntem 2: Paylaşımlı bellek (multiprocessing.shared_memory)

İki AYRI süreç olarak çalıştırılır (önce alıcı, çünkü bölgeyi o oluşturur):
  Terminal 1:  python3 gorev2_paylasimli_bellek.py alici
  Terminal 2:  python3 gorev2_paylasimli_bellek.py gonderici

Ortak bölgenin düzeni:
  [0]      bayrak: 0 = boş (yazılabilir), 1 = dolu (okunabilir), 2 = bitti
  [1]      tip
  [2:6]    veri uzunluğu (uint32)
  [6: ...] veri

Eşzamanlama: gönderici veriyi yazar, EN SON bayrağı 1 yapar.
Alıcı bayrak 1 olmadan okumaz; okuyunca bayrağı 0 yapar.
Gönderici de bayrak 0 olmadan yeni veri yazmaz.
"""
import os
import random
import struct
import sys
import time
from multiprocessing import shared_memory

AD = 'hafta3_shm'
BOYUT = 4096

BOS, DOLU, BITTI = 0, 1, 2
TIP_TAMSAYI, TIP_DIZI, TIP_YAPI = 1, 2, 3


def bekle(buf, istenen):
    while buf[0] != istenen:
        time.sleep(0.01)


def yaz(buf, tip, veri):
    bekle(buf, BOS)                      # alıcı önceki veriyi okuyana kadar bekle
    buf[1] = tip
    buf[2:6] = struct.pack('!I', len(veri))
    buf[6:6 + len(veri)] = veri
    buf[0] = DOLU                        # bayrak EN SON: yazma bitti


def alici():
    shm = shared_memory.SharedMemory(name=AD, create=True, size=BOYUT)
    buf = shm.buf
    buf[0] = BOS
    print(f'[ALICI] PID={os.getpid()} "{AD}" bölgesini oluşturdu, bekliyor...')
    try:
        while True:
            while buf[0] == BOS:
                time.sleep(0.01)
            if buf[0] == BITTI:
                break
            tip = buf[1]
            uzunluk = struct.unpack('!I', bytes(buf[2:6]))[0]
            veri = bytes(buf[6:6 + uzunluk])
            buf[0] = BOS                 # okudum, gönderici yenisini yazabilir
            if tip == TIP_TAMSAYI:
                print(f'[ALICI] tamsayı: {struct.unpack("!i", veri)[0]}')
            elif tip == TIP_DIZI:
                n = struct.unpack('!I', veri[:4])[0]
                dizi = list(struct.unpack(f'!{n}f', veri[4:4 + 4 * n]))
                print(f'[ALICI] dizi ({n} eleman): {dizi}')
            elif tip == TIP_YAPI:
                x, y, ad_uz = struct.unpack('!ddI', veri[:20])
                ad = veri[20:20 + ad_uz].decode('utf-8')
                print(f'[ALICI] yapı: x={x}, y={y}, ad="{ad}"')
    finally:
        del buf
        shm.close()
        shm.unlink()                     # bölgeyi işletim sisteminden sil
        print('[ALICI] bölge silindi, çıkılıyor')


def gonderici():
    shm = shared_memory.SharedMemory(name=AD, track=False)
    buf = shm.buf
    print(f'[GONDERICI] PID={os.getpid()} "{AD}" bölgesine bağlandı')

    n = 42
    yaz(buf, TIP_TAMSAYI, struct.pack('!i', n))
    print(f'[GONDERICI] tamsayı yazıldı: {n}')

    # LiDAR taraması gibi: eleman sayısı çalışma anında belli oluyor
    tarama = [round(random.uniform(0.2, 5.0) * 4) / 4 for _ in range(random.randint(4, 10))]
    yaz(buf, TIP_DIZI, struct.pack('!I', len(tarama)) + struct.pack(f'!{len(tarama)}f', *tarama))
    print(f'[GONDERICI] dizi yazıldı ({len(tarama)} eleman): {tarama}')

    ad = 'lidar_on'.encode('utf-8')
    yaz(buf, TIP_YAPI, struct.pack('!ddI', 1.25, -0.5, len(ad)) + ad)
    print('[GONDERICI] yapı yazıldı: x=1.25, y=-0.5, ad="lidar_on"')

    bekle(buf, BOS)
    buf[0] = BITTI                       # alıcıya bitti de
    del buf
    shm.close()


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('alici', 'gonderici'):
        print('Kullanım: python3 gorev2_paylasimli_bellek.py alici|gonderici')
        sys.exit(1)
    alici() if sys.argv[1] == 'alici' else gonderici()
