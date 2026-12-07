# Robot Yazılımı Dersi – ROS 2 ve İşletim Sistemi Uygulamaları

Kocaeli Üniversitesi Bilgisayar Mühendisliği robotik dersi kapsamında yaptığım çalışmalar.
ROS 2 Lyrical · Python (rclpy) · Ubuntu

| Klasör | Konu |
|---|---|
| `hafta03_surecler_ve_ipc/` | Süreçler arası iletişim, sinyaller, yetim/zombi süreçler |
| `hafta07_eszamanlilik/` | ROS 2'de yarış durumu, callback grupları, kilit ve kilitlenme |
| `src/mehmet_interfaces`, `src/mehmet_nodes` | Özel mesaj tipi ile yayıncı/abone |
| `src/rectangle_turtle_pkg` | Turtlesim'de FSM + P-kontrolcü ile dikdörtgen çizimi |

## Hafta 3 – Süreçler ve süreçler arası iletişim

- **Soket (TCP):** Gönderici ve alıcı ayrı süreçler. Mesajlar `[tip | uzunluk | veri]` başlığıyla big-endian olarak serileştiriliyor; tamsayı, dizi ve yapı tipleri destekleniyor.
- **Paylaşımlı bellek:** Aynı veri `multiprocessing.shared_memory` ile aktarılıyor; eşzamanlama bir bayrak baytıyla (boş / dolu / bitti) sağlanıyor.
- **Sinyaller:** SIGINT ve SIGTERM için temizlik yapan işleyici; SIGKILL'in yakalanamadığı gösteriliyor.
- **Yetim ve zombi süreçler:** `fork` ile oluşturuluyor, `ps` ile gözlemleniyor, zombi `waitpid` ile toplanıyor.

```bash
python3 hafta03_surecler_ve_ipc/gorev2_soket.py alici       # Terminal 1
python3 hafta03_surecler_ve_ipc/gorev2_soket.py gonderici   # Terminal 2
```

## Hafta 7 – ROS 2'de eşzamanlılık

LiDAR işleme callback'i en yakın engelin menzil ve açısını ortak değişkenlere yazıyor, kaçınma callback'i bunları okuyor. İki değerin aynı taramadan gelmesi gerekiyor. `MultiThreadedExecutor` ile beş sürüm:

| Sürüm | Ne gösteriyor |
|---|---|
| `engel_v1_yaris.py` | `ReentrantCallbackGroup` ile yarış durumu: okuyucu yarım yazılmış veriyi görüyor |
| `engel_v2_grup.py` | Callback grubuyla çözüm |
| `engel_v3_kilit.py` | Kilit (lock) ile çözüm |
| `engel_v4_kilitlenme.py` | Kilitlenme (deadlock) |
| `engel_v5_kilitlenme_cozum.py` | Kilitlenmenin çözümü |

## Hafta 8 – Özel mesaj tipi: `ObstacleAlert`

```
std_msgs/Header header
string sensor_name
float32 distance
bool is_critical
float32 angle
```

`yayinci` düğümü 2 Hz'de sahte LiDAR mesafesi yayınlıyor; mesafe 0,5 m'nin altına inince `is_critical` açılıyor. `abone` düğümü kritik mesajlarda uyarı veriyor.

## Turtlesim – FSM ve P-kontrolcü ile dikdörtgen

- **Durum makinesi:** `INIT → MOVE_FORWARD → ROTATE → … → DONE`; bloklayan döngü ya da `sleep` yok, kararlar 50 Hz'lik timer'da.
- **P-kontrolcü:** Hedefe yaklaştıkça doğrusal ve açısal hız orantılı düşüyor; düz giderken yön sapması düzeltiliyor.
- **Sayısal sağlamlık:** Tolerans pencereleri; açılar `atan2(sin, cos)` ile [-π, π] aralığına çekiliyor.
- **Asenkron servis:** Her kenar `/turtle1/set_pen` ile farklı renkte; servis beklenirken düğüm bloklanmıyor.

## Derleme ve çalıştırma

```bash
colcon build --symlink-install
source install/setup.bash

ros2 run mehmet_nodes yayinci        # Terminal 1
ros2 run mehmet_nodes abone          # Terminal 2

ros2 run turtlesim turtlesim_node                 # Terminal 1
ros2 run rectangle_turtle_pkg rectangle_turtle    # Terminal 2
```
