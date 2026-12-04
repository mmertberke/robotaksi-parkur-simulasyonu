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
