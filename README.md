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

### Yerel konum kestirimi

`lokalizasyon` düğümü başlangıç pozunu (0, 0, 0) kabul eder. Arka aksın aldığı yolu Ackermann tekerlek odometrisinden, yön değişimini gövde jiroskobunun z ekseninden alır. Sonucu araç gövdesi referansında `/robotaksi/lokalizasyon/odom` konusuna yayımlar. Bu yerel ölü hesaplama örneği mutlak harita konumu ve kalibre edilmiş kovaryans sağlamaz. Sürüş kontrolcüsü bu kestirimden bağımsız çalışır.

Standart parkurda ölçüm düğümünü **sürüşü başlatmadan önce** ayrı terminalde çalıştırın. Sonra kamera ile duruş modunu başlatın. Gözlemci eşleşen simülasyon zamanlarında konum ve yön hatasını hesaplar.

```bash
python3 robotaxi_sim/test/odometri_kiyas.py --ros-args -p tahmin:=/robotaksi/lokalizasyon/odom
```

Tekerlek odometrisini ayrıca ölçmek için başka terminalde aynı komutu `-p tahmin:=/model/robotaksi/odometry` ile çalıştırın. Gözlemci bu yolun başlangıca göre arka aks hareketini gövde merkezine taşır. Sapmalı IMU deney dünyasını aşağıdaki komutla üretebilirsiniz. Dünya başlatıcısına üretilen dosyayı `world:=/tmp/robotaksi-imu.sdf` ile verin.

```bash
python3 robotaxi_sim/tools/parkur.py --gyro-mean 0.0015 --gyro-stddev 0.01 --output /tmp/robotaksi-imu.sdf
```

### Modüler test alanı

Ana halka; park ve manevra alanı, şehir içi kavşaklar ve tünelli yol takip bölümüne bağlanır. Dünya dosyası ile asfalt ve boya modelleri pakete dahildir. Normal derlemeden sonra ayrı dünyayı aşağıdaki komutla açabilirsiniz.

```bash
ros2 launch robotaxi_sim test_alani.launch.py world:="$(ros2 pkg prefix --share robotaxi_sim)/worlds/moduler_alan.sdf"
```

[Üstten yerleşim planı](robotaxi_sim/docs/moduler_alan.png). Aracı başka bir modülden başlatmak için kaynak dizinde örneğin `python3 robotaxi_sim/tools/moduler_alan.py --start paralel_park` çalıştırın. Üreteç Shapely 2.1+ ve GEOS 3.10+ kullanır. Yazdırılan dünya dosyasını başlatıcıya `world:=` ile verin. Tüm başlangıçlar `--help` çıktısında bulunur. Yol yüzeyinde ortak düz zemin fiziği, dönel kavşak adalarında ve tünel yapısında çarpışma geometrisi kullanılır.

Ana halka iki yönlüdür. Toplam 7 m yol genişliği her yön için 3,5 m şeride ayrılır. Kesikli orta çizgi kavşak girişlerinde açılır. Araç ana halkada doğuya bakan sağ şeridin ortasında başlar.

Doğu halkası 17 m uzatılmıştır. Kesikli ayırıcılar kavşak ağızları arasında tam parçalar halinde yerleştirilir. Dönel kavşaklarda iki şerit saat yönünün tersine akar; halkadaki oklar sağdan trafik yönünü gösterir. Dar geçit ortak kullanım için orta çizgisizdir. İz kaybı deneyi için ayrılan boşluk korunur.

### Engelli kampüs ve doğu otoparkı

Batıdaki 10 manevra cebine ek olarak doğuda iki girişli, iki sıra halinde 24 dik park cebi vardır. Dolu cep senaryosunda doğuda 9 araç ve 15 boş cep bulunur. Standart dünya boş park alanlarıyla açılır. Bütün engelleri görmek için başlatıcıya `world:="$(ros2 pkg prefix --share robotaxi_sim)/worlds/moduler_alan_tum_senaryolar.sdf"` verin.

Üreteçte `--scenarios park_araci koniler yaya karsi_arac dolu_cepler tunel_isigi` seçeneklerinden istediklerinizi seçin. Park aracı doğu otoparkının güney girişinde yer alır. Yaya senaryosu bağımsızdır. Koniler doğu halkasında geçici bir koridor oluşturur. Tünel modülü üç yerel sıcak ışık kaynağı ekler.

Yaya ve karşı araç komut verilene kadar bekler. Simülatörle aynı Gazebo Transport bölümünde `ign topic -t /senaryo/yaya/hiz -m ignition.msgs.Double -p 'data: 1'` komutu yayayı yürütür. Karşı aracın konusu `/senaryo/karsi_arac/hiz` şeklindedir. Hız m/s cinsindendir. Sıfır hareketi durdurur; negatif değer modeli başlangıca geri götürür. Hareket iki uçtan mekanik olarak sınırlıdır.

### Geyik testi ve çukur yol

`geyik_testi` kuzey düzlüğünde 24 koniyle üç adet 2,5 m genişliğinde koridor oluşturur. Doğu yönünde girişten sonra merkez 3,5 m sola kayar ve son koridorda başlangıç şeridine döner. Bu alan eğitim amaçlı çift şerit değişimi içindir; standart uygunluğu veya hız derecelendirmesi yapılmamıştır.

`cukur_yol` güney düzlüğünde sağ, sol ve tekrar sağ tekerlek izine üç kademeli çukur ekler. Gazebo'da 5 cm yarıçaplı ölçüm küreleriyle tabanlar düz zemine göre 6, 10 ve 14 cm aşağıda doğrulandı. Aracın bu bölümlerdeki dinamik performansı ayrıca ölçülmelidir.

İki alan da tüm senaryolar dünyasında hazırdır. Yalnızca bu ikisini açmak ve aracı geyik testi girişine almak için kaynak dizinde:
```bash
python3 robotaxi_sim/tools/moduler_alan.py --start geyik_testi --scenarios geyik_testi cukur_yol
ros2 launch robotaxi_sim test_alani.launch.py world:="$PWD/robotaxi_sim/worlds/moduler_geyik_testi_cukur_yol_geyik_testi.sdf"
```
Çukur yolu başlangıcı için `--start cukur_yol` kullanın ve üretecin yazdırdığı dosyayı açın.

Yaya geçidi levhasının ön yüzü E wndy’nin [Lüleburgaz-Yaya geçidi.JPG](https://commons.wikimedia.org/wiki/File:L%C3%BCleburgaz-Yaya_ge%C3%A7idi.JPG) fotoğrafından kırpılmış ve perspektifi düzeltilmiştir. Kaynak fotoğraf ve türetilen kaplama [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/) lisanslıdır.

### Yeşil ışıkta dolu kavşak ve otoparktan geri çıkış

`trafik_isigi` doğu yönündeki kavşak yaklaşımına üç renkli sinyal ve hareketli bir çapraz trafik aracı ekler. `geri_cikis` doğu otoparkındaki bir aracı koridora geri çıkarır. İkisini de içeren yeni açılmış dünyada, başka bir sürüş düğümü çalışmıyorken `python3 robotaxi_sim/test/kampus_davranis.py` komutuyla deneyi başlatın. Test aracı başlangıç noktalarına yerleştirir ve hız komutunu kendisi verir.

Bu deneyde ışık ve engel durumları Gazebo nesne konumlarından okunur. Kamera veya LiDAR algısı, yaklaşan bir nesnenin hız tahmini ve gerçek sürüş FSM’si ayrı doğrulama gerektirir.
