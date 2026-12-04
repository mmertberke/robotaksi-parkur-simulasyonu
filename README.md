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

### İlk sürümde beyaz boya kaldırma deneyi

Düz yolda araç önce ortada, sonra yönü korunarak 50 cm sağda ölçüldü. İkinci dünyada yalnızca beyaz yan çizgiler kaldırıldı. Her koşulda 12 kamera karesi kullanıldı. Konum, kabul edilen orta noktaların araç eksenine göre medyanıdır.

| Araç | Boya | Ölçülen merkez | Kabul edilen kesit/kare |
|---|---|---|---|
| [Ortada](robotaxi_sim/test/goruntuler/painted_center.jpg) | Var | 0,2 cm sağda | 28/28 |
| [50 cm sağda](robotaxi_sim/test/goruntuler/painted_right.jpg) | Var | 49,9 cm solda | 27/28 |
| [Ortada](robotaxi_sim/test/goruntuler/bare_center.jpg) | Yok | Tam ortada | 28/28 |
| [50 cm sağda](robotaxi_sim/test/goruntuler/bare_right.jpg) | Yok | 49,9 cm solda | 26/28 |

Algılayıcı bu zeminde boya silindiğinde asfalt kenarlarını da kabul ediyor. Bu nedenle merkez çıktısı yol koridoru tahmini olarak yorumlanmalı. Kapsama oranı tek başına boya algılamanın güvenilirliğini ölçmüyor.

### Çift kenar kontrolüyle tekrarlanan deney

Güncel algılayıcı her kamera kesitinde iki yandan daha koyu piksellerle sınırlı parlak bir bant arar. Bant genişliği, kamera izdüşümünden hesaplanan mesafeyle ölçeklenir. İki uygun sınır bulunmazsa merkez listesi boş kalır.

Aynı düz yolda koşul başına 12 karede araç ortadayken boyalı zeminde 28 kesitin 21–22’si kabul edildi, ölçülen medyan merkez 0,45 cm sağdaydı. Araç 50 cm sağdayken 17 kesit kabul edildi ve merkez 49,87 cm solda ölçüldü. Boyasız iki koşulda da 12 karenin tamamında kabul edilen kesit sayısı sıfırdı. [Dört koşulun görüntüleri](robotaxi_sim/test/goruntuler/boya_dogrulama/)

### Virajda tek çizgiden merkez tahmini

İki çizgiden ölçüm alınamayan karelerde algılayıcı tek bir kesintisiz boya izinin eğimini kullanır. Merkez, çizginin yerel normaline doğru boya aralığının yarısı kadar kaydırılır. `paint_spacing_m` varsayılan olarak bu parkurdaki iki boya merkezi arasındaki 3,76 m mesafedir. Yol genişliği değişirse tahmin yanlı olabilir.

`/robotaksi/serit/kaynak` her kare için `cift_cizgi`, `tek_cizgi_tahmini` veya `yok` yayımlar. Yeşil noktalar çift çizgiden ölçümü, mor noktalar tek çizgiden tahmini gösterir. `kapsama` yalnızca çift çizgi bulunan kesitlerin oranını verir. [Viraj karesi](robotaxi_sim/test/goruntuler/viraj_tek_cizgi.png)

### Canlı kamera ile sürüş

Parkur başlangıç konumunda ve algılayıcı çalışırken ayrı terminalde `ros2 run robotaxi_sim kamera_surusu` komutunu verin. Aynı anda yalnız bir sürüş düğümü çalıştırın. Bu düğüm yalnızca `/robotaksi/serit/merkez` noktalarından dönüş komutu hesaplar. Hız 0,55 m/s'dir. En az iki nokta içeren bir mesajın son alınışından 0,45 saniye sonra yeni hedef gelmezse sıfır komut verir. Ctrl+C ile sürüşü durdurabilirsiniz. Duruş çizgisi algılama bu deneyin kapsamı dışındadır.

8 m yarıçaplı sol virajda canlı kamera sürüşü çıkış düzlüğünün ilk 5 metresini tamamladı. En büyük arka aks sapması 23,8 cm ölçüldü. Bitiş komutunu bağımsız test gözlemcisi verdi.

### Viraj yarıçapını değiştirerek deneme

Depo kökünden örnek olarak 6 m yarıçaplı bir dünya üretebilir ve normal başlatıcıyla açabilirsiniz. Bunun için yukarıdaki derleme ve ortam adımlarını tamamlayın.

```bash
python3 robotaxi_sim/tools/parkur.py --radius 6 --output /tmp/robotaksi-6m.sdf
ros2 launch robotaxi_sim test_alani.launch.py world:=/tmp/robotaksi-6m.sdf
```

Sonra ikinci terminalde `ros2 run robotaxi_sim kamera_surusu` çalıştırılır. Bu deney için değişen tek geometri viraj ve ona bağlanan çıkış bölümünün konumudur. Hız, kamera ve kontrolcü ayarları aynıdır. Önceden tanımlı 8 m rotayı kullanan `parkur_surusu` örneği varsayılan dünya içindir.

Sağ viraj üretmek için üretece `--turn right` ekleyin. Açık dünyada sürüşü başlatıp çıkış düzlüğünün beşinci metresinde durduran ölçüm komutu aşağıdadır. Yarıçap ve yönü açık dünyanın değerleriyle eşleştirin. Bu komut kontrolcüyü kendisi başlatır.

```bash
python3 robotaxi_sim/test/kamera_viraj.py --radius 6 --turn left
```

| Canlı kamera sürüşü | Çıkış düzlüğünde 5 m | En büyük arka aks sapması |
|---|---|---:|
| Sol, 6 m | Tamamlandı | 31,7 cm |
| Sol, 8 m | Tamamlandı | 23,8 cm |
| Sol, 12 m | Tamamlandı | 13,2 cm |
| Sağ, 8 m | Tamamlandı | 23,6 cm |

Her satır bir Fortress koşusudur. Kamera sürüşü 0,55 m/s ile aynı ayarlarda çalıştı. Ölçüm gözlemcisi Gazebo konumunu kullandı. Parkurun boya aralığı 3,76 m olarak korundu.

### Kamerayla duruş çizgisine yaklaşma

Güncel paketleri derleyip standart dünyayı başlatın. Başlangıçta duran araç için ayrı terminalde aşağıdaki komutu çalıştırın.

```bash
ros2 run robotaxi_sim kamera_surusu --ros-args -p durus_cizgisinde_dur:=true
```

Algılayıcı görüntüde yol boyunca uzanan 21 örnekleme hattında enine parlak bant arar. En az 16 hatta tutarlı bir yakın kenar bulursa araç merkezinden ileri mesafeyi `/robotaksi/durus_cizgisi/mesafe` üzerinden metre olarak yayımlar. Görüş yoksa değer pozitif sonsuzdur. Ardışık üç uyumlu ölçümden sonra kontrolcü yaklaşmaya geçer. Çizgi kameranın altından çıkınca kalan yolu Ackermann tekerlek odometrisiyle takip eder. Hedef boşluk 20 cm'dir. Durum `/robotaksi/surus/durum` üzerinden izlenebilir.

| Fortress deneyi | Gözlenen sonuç |
|---|---|
| Standart parkur, başlangıçtan sürüş | Sol virajı geçip durdu. Tampon ile çizginin yakın kenarı arasında yaklaşık 19 cm kaldı. |
| Çizgi çıkış düzlüğünde 4 m erkene taşındı, araç çıkış düzlüğünden başlatıldı | Yeni çizginin yaklaşık 17 cm önünde durdu. |
| Çizgi kaldırıldı, araç çıkış düzlüğünden başlatıldı | Önceki çizgi konumunu 0,55 m/s ile geçti. Duruşa yaklaşma kararı oluşmadı. |

Bu koşularda kontrolcü Gazebo'nun gerçek konumuna abone olmadı. Gerçek konumu ayrı gözlemci sonucun ölçülmesinde kullandı. Duruş mesafeleri boylamasına tampon izdüşümü yaklaşımıyla verilmiştir.
