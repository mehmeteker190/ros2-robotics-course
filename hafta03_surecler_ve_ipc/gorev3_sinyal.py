"""Görev 3 - SIGINT, SIGTERM, SIGKILL

Program PID'sini yazar ve sonsuz döngüde çalışır.
SIGINT ve SIGTERM için işleyici var: kapanmadan önce "temizlik" yapar.
SIGKILL yakalanamaz: program hiçbir şey yapamadan ölür.

Çalıştır:  python3 gorev3_sinyal.py
Başka terminalde (her seferinde programı yeniden başlatıp):
  kill -s INT  <PID>
  kill -s TERM <PID>
  kill -s KILL <PID>
"""
import os
import signal
import sys
import time


def temizle_ve_cik(signum, frame):
    ad = signal.Signals(signum).name
    print(f'\n[SİNYAL] {ad} geldi -> temizlik: motorları durdur, dosyayı kapat...')
    time.sleep(1)
    print('[SİNYAL] temizlik bitti, çıkıyorum')
    sys.exit(0)


signal.signal(signal.SIGINT, temizle_ve_cik)
signal.signal(signal.SIGTERM, temizle_ve_cik)
# signal.signal(signal.SIGKILL, ...) yazılamaz: işletim sistemi izin vermez

print(f'[PROGRAM] PID={os.getpid()} çalışıyor')
sayac = 0
while True:
    sayac += 1
    print(f'[PROGRAM] çalışıyorum... {sayac}')
    time.sleep(1)
