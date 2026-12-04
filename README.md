# Robotaksi Parkur Simülasyonu

ROS 2 Humble ve Gazebo Fortress üzerinde tek aracın bilinen bir parkuru takip ettiği eğitim örneği. Kontrolcü konumu Gazebo'dan alır. Kamera algılaması ve gerçek araç bağlantısı bu sürümün kapsamında değildir.

## Çalıştırma

Ubuntu 22.04 üzerinde ROS 2 Humble'ın kurulu olduğu varsayılır. Depo kökünde Bash terminalinden çalıştırın.

```bash
sudo apt install ignition-fortress ros-humble-ros-gz python3-colcon-common-extensions python3-numpy
source /opt/ros/humble/setup.bash
colcon build --packages-select robotaxi_sim
source install/setup.bash
ros2 launch robotaxi_sim test_alani.launch.py
```

Gazebo açılınca aynı dizinde ikinci bir Bash terminalinde sürüşü başlatın.

```bash
source install/setup.bash
ros2 run robotaxi_sim parkur_surusu
```

Yeni deneme için kontrolcü tamamlandıktan sonra Gazebo başlatıcısını kapatıp yeniden çalıştırın. Her deneme araç başlangıç konumundayken başlar.

## Deney

Araç 18 m düz gider, 8 m yarıçaplı sol virajı döner ve duruş çizgisine yaklaşırken yavaşlar. Pure Pursuit kontrolcüsü arka aks merkezinin 2 m ilerisindeki yol hedefinden eğrilik hesaplar. ROS hız komutu doğrusal hız ve dönüş hızını taşır. Gazebo'nun Ackermann sistemi bu komutu tekerleklere uygular.

Kontrolcü sürüş sonunda süreyi, en büyük arka aks yanal sapmasını ve ön tampon ile çizginin yakın kenarı arasındaki mesafeyi yazar. Başarı için sapma en fazla 25 cm, duruş mesafesi 0–15 cm ve ölçülen boylamasına hız en az bir saniye boyunca 0,015 m/s altında olmalıdır.

## Kaynaklar

- [Kontrolcü](robotaxi_sim/scripts/parkur_surusu)
- [Araç ve parkur](robotaxi_sim/worlds/test_alani.sdf)
- [Parkur üreteci](robotaxi_sim/tools/parkur.py)
- [Sabit direksiyon deneyi](robotaxi_sim/test/donus.py)

Araç mekaniği ve dünya, Gazebo Sim 6 Ackermann örneğinden uyarlanmıştır. [Apache 2.0 lisansı](robotaxi_sim/LICENSE).

## Doğrulanan ilk koşu

Gazebo Fortress 6.18.0 ve ROS 2 Humble ile grafik arayüzü açıkken kurulu paketten alınan sonuç: 66,62 saniye simülasyon süresi, 1,9 cm en büyük arka aks sapması ve ön tampon ile çizgi arasında 7,0 cm boşluk. Seyir hızı 0,7 m/s idi. Bu sonuç bilinen rota ve simülatör konumuyla yapılan parkur deneyine aittir.

## Ön kamera ve şerit algılama

Dünyayı yukarıdaki launch komutuyla başlattığınızda ön kamera ve şerit algılama düğümü de açılır. İşaretli görüntüyü RViz'de bir Image görünümüne `/robotaksi/serit/goruntu` konusunu seçerek izleyebilirsiniz. Sarı ve mavi noktalar sınırları, yeşil noktalar orta hattı gösterir.

Düğüm 640×360 kamera görüntüsünde düz zemin ve sabit kamera geometrisi varsayımıyla enine kesitler tarar. Her kesitte iki belirgin kenar ve uygun koridor genişliği arar. `/robotaksi/serit/merkez` (PolygonStamped) araç koordinatlarında yakından uzağa sıralı orta noktaları taşır. `/robotaksi/serit/kapsama` 28 kesitten kabul edilenlerin oranıdır. Mevcut sürüş demosu önceki referans rotasını kullanır.

[Düzlük görüntüsü](robotaxi_sim/test/goruntuler/duz.jpg) · [Viraj görüntüsü](robotaxi_sim/test/goruntuler/viraj.jpg)

### Beyaz boya kaldırılınca ne oluyor?

Düz yolda araç önce ortada, sonra yönü korunarak 50 cm sağda ölçüldü. İkinci dünyada yalnızca beyaz yan çizgiler kaldırıldı. Her koşulda 12 kamera karesi kullanıldı. Konum, kabul edilen orta noktaların araç eksenine göre medyanıdır.

| Araç | Boya | Ölçülen merkez | Kabul edilen kesit/kare |
|---|---|---|---|
| [Ortada](robotaxi_sim/test/goruntuler/painted_center.jpg) | Var | 0,2 cm sağda | 28/28 |
| [50 cm sağda](robotaxi_sim/test/goruntuler/painted_right.jpg) | Var | 49,9 cm solda | 27/28 |
| [Ortada](robotaxi_sim/test/goruntuler/bare_center.jpg) | Yok | Tam ortada | 28/28 |
| [50 cm sağda](robotaxi_sim/test/goruntuler/bare_right.jpg) | Yok | 49,9 cm solda | 26/28 |

Algılayıcı bu zeminde boya silindiğinde asfalt kenarlarını da kabul ediyor. Bu nedenle merkez çıktısı yol koridoru tahmini olarak yorumlanmalı. Kapsama oranı tek başına boya algılamanın güvenilirliğini ölçmüyor.
