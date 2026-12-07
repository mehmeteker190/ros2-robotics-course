"""Görev 3 - Yetim süreç

Ebeveyn bir çocuk başlatır ve 3 saniye sonra çocuktan ÖNCE biter.
Çocuk her 2 saniyede PPID'sini yazar: ebeveyn ölünce PPID değişir
(init/systemd ya da bir "subreaper" süreci çocuğu sahiplenir).

Çalıştır:  python3 gorev3_yetim.py
Başka terminalde:  ps -o pid,ppid,stat,cmd -p <COCUK_PID>
"""
import os
import time

pid = os.fork()
if pid == 0:
    for _ in range(10):
        print(f'[ÇOCUK] PID={os.getpid()} PPID={os.getppid()}')
        time.sleep(2)
    print('[ÇOCUK] bitti')
    os._exit(0)

print(f'[EBEVEYN] PID={os.getpid()} çocuk PID={pid}, 3 sn sonra çıkıyorum')
time.sleep(3)
print('[EBEVEYN] çıktım -> çocuk yetim kaldı')
