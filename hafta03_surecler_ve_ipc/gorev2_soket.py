"""Görev 2 - Yöntem 1: Soket (TCP, localhost)

İki AYRI süreç olarak çalıştırılır:
  Terminal 1:  python3 gorev2_soket.py alici
  Terminal 2:  python3 gorev2_soket.py gonderici

Her mesaj şu biçimde gönderilir (ağ bayt sırası, '!' = big-endian):
  [tip: 1 bayt][uzunluk: 4 bayt][veri: uzunluk kadar bayt]
Alıcı önce 5 baytlık başlığı okur, sonra tam 'uzunluk' kadar bayt bekler.
"""
import os
import random
import socket
import struct
import sys

ADRES = ('127.0.0.1', 5050)

TIP_TAMSAYI = 1
TIP_DIZI = 2
TIP_YAPI = 3


# ---------- baytlara çevirme (serileştirme) ----------
def tamsayi_paketle(n):
    return struct.pack('!i', n)


def dizi_paketle(dizi):
    # önce eleman sayısı, sonra elemanlar: alıcı dizinin nerede bittiğini buradan anlar
    return struct.pack('!I', len(dizi)) + struct.pack(f'!{len(dizi)}f', *dizi)


def yapi_paketle(x, y, ad):
    ad_bayt = ad.encode('utf-8')
    return struct.pack('!ddI', x, y, len(ad_bayt)) + ad_bayt


# ---------- baytlardan geri çevirme ----------
def tamsayi_coz(veri):
    return struct.unpack('!i', veri)[0]


def dizi_coz(veri):
    n = struct.unpack('!I', veri[:4])[0]
    return list(struct.unpack(f'!{n}f', veri[4:4 + 4 * n]))


def yapi_coz(veri):
    x, y, ad_uzunluk = struct.unpack('!ddI', veri[:20])
    ad = veri[20:20 + ad_uzunluk].decode('utf-8')
    return x, y, ad


# ---------- gönderme / alma ----------
def gonder(sok, tip, veri):
    sok.sendall(struct.pack('!BI', tip, len(veri)) + veri)


def tam_oku(sok, n):
    """TCP bir bayt akışıdır: n bayt gelene kadar okumaya devam et."""
    parcalar = b''
    while len(parcalar) < n:
        parca = sok.recv(n - len(parcalar))
        if not parca:
            return None  # karşı taraf bağlantıyı kapattı
        parcalar += parca
    return parcalar


def alici():
    print(f'[ALICI] PID={os.getpid()} {ADRES} adresinde bekliyor...')
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sunucu:
        sunucu.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sunucu.bind(ADRES)
        sunucu.listen(1)
        baglanti, _ = sunucu.accept()
        with baglanti:
            print('[ALICI] gönderici bağlandı')
            while True:
                baslik = tam_oku(baglanti, 5)
                if baslik is None:
                    break
                tip, uzunluk = struct.unpack('!BI', baslik)
                veri = tam_oku(baglanti, uzunluk)
                if tip == TIP_TAMSAYI:
                    print(f'[ALICI] tamsayı: {tamsayi_coz(veri)}')
                elif tip == TIP_DIZI:
                    dizi = dizi_coz(veri)
                    print(f'[ALICI] dizi ({len(dizi)} eleman): {dizi}')
                elif tip == TIP_YAPI:
                    x, y, ad = yapi_coz(veri)
                    print(f'[ALICI] yapı: x={x}, y={y}, ad="{ad}"')
    print('[ALICI] bağlantı kapandı, çıkılıyor')


def gonderici():
    print(f'[GONDERICI] PID={os.getpid()}')
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sok:
        sok.connect(ADRES)

        n = 42
        gonder(sok, TIP_TAMSAYI, tamsayi_paketle(n))
        print(f'[GONDERICI] tamsayı gönderildi: {n}')

        # LiDAR taraması gibi: eleman sayısı çalışma anında belli oluyor
        tarama = [round(random.uniform(0.2, 5.0) * 4) / 4 for _ in range(random.randint(4, 10))]
        gonder(sok, TIP_DIZI, dizi_paketle(tarama))
        print(f'[GONDERICI] dizi gönderildi ({len(tarama)} eleman): {tarama}')

        gonder(sok, TIP_YAPI, yapi_paketle(1.25, -0.5, 'lidar_on'))
        print('[GONDERICI] yapı gönderildi: x=1.25, y=-0.5, ad="lidar_on"')


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('alici', 'gonderici'):
        print('Kullanım: python3 gorev2_soket.py alici|gonderici')
        sys.exit(1)
    alici() if sys.argv[1] == 'alici' else gonderici()
