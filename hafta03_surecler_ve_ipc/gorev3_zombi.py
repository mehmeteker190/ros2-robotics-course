"""Görev 3 - Zombi süreç

Ebeveyn bir çocuk başlatır ve onu HEMEN beklemez.
Çocuk 2 saniyede biter; ebeveyn 30 saniye boyunca wait() çağırmadığı için
çocuk "Z" (zombi) durumunda kalır. Sonra ebeveyn waitpid() çağırır ve zombi kaybolur.

Çalıştır:  python3 gorev3_zombi.py
Başka terminalde:  ps -o pid,ppid,stat,cmd --ppid <EBEVEYN_PID>
"""
import os
import time

pid = os.fork()
if pid == 0:
    print(f'[ÇOCUK] PID={os.getpid()} PPID={os.getppid()} 2 sn sonra bitiyorum')
    time.sleep(2)
    os._exit(0)

print(f'[EBEVEYN] PID={os.getpid()} çocuk PID={pid}')
print('[EBEVEYN] 30 sn boyunca çocuğu beklemiyorum (wait yok) -> çocuk zombi olacak')
time.sleep(30)

bitmis_pid, durum = os.waitpid(pid, 0)
print(f'[EBEVEYN] waitpid() çağrıldı: çocuk {bitmis_pid} toplandı, çıkış kodu {os.waitstatus_to_exitcode(durum)}')
print('[EBEVEYN] 20 sn daha açığım, ps ile zombinin kalktığını göster')
time.sleep(20)
