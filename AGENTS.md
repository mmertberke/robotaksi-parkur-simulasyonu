# Robotaksi Parkur Simülasyonu | Ajan çalışma kuralları

## Mimari ve teknoloji
Eğitim amaçlı, tek araçlı sivil parkur simülasyonu. Ubuntu 22.04, ROS 2 Humble, Gazebo Fortress, `ros_gz` ve `colcon`; simülasyon paketi `robotaxi_sim/` altında. Başlatma, dünya, kontrolcü ve deney tarifleri `README.md` içinde.

## Proje kuralları
Simülatör konumunu kullanan referans koşuları kamera tabanlı deneylerden ayrı etiketle. Koşul, veri kaynağı ve metrikleri kaydet. Bu depoda fiziksel araç doğrulaması varsayma; AUtomotion WS ile birleştirme.

## Devir-teslim
- Codex ana orkestratördür. Claude Code kota dolduğunda veya ağır mimari/PR işlerinde; Antigravity basit, izole arayüz ve test işlerinde kullanılır.
- Yeni oturum veya devralmada `HANDOFF.md` dosyasını ve `git log -n 5` çıktısını incele. Dalı ve çalışma ağacını kontrol et; başkasının değişikliklerini koru.
- Önemli bir adım veya görev bittiğinde `HANDOFF.md` dosyasını en fazla 20 satırda güncelle. Ajanı doğru yaz (Codex çalıştıysa “Son Çalışan Ajan: Codex”), doğrulanmış sonuçları test edilmemiş varsayımlardan ayır, sıradaki tek adımı belirt.
- Görev sonunda anlamlı bir Git commit oluştur veya öner. Kendi görevin dışındaki değişiklikleri commit’e alma.
