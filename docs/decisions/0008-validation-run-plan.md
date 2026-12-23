# Doğrulama ızgarası ve koşu kimlikleri

[Doğrulama protokolü](../protocol/validation.md) aynı fit, sorgu ve galeri üzerinde dört ayarı ve üç eğitim tohumunu karşılaştırır. Her koşunun aynı veri ve kaynak sürümüne bağlı olduğunu eğitim başlamadan doğrulamak gerekir.

- **Seçenekler.** Elden atanan dizin adları ve CLI parametreleri, hücre veya tohum karışıklığının sonradan bulunmasına yol açabilir. Makinece okunabilir ızgaradan türetilen kimlikler ve dondurulmuş bir girdi kaydı eğitimden önce karşılaştırılabilir.
- **Uygulama.** `plan-validation`, sıra numarası ve tohumdan `grid-NN-seed-S` kimliklerini üretir. Plan arşivi, özellik matrisini, kodlayıcı profilini, fit/sorgu/galeri özetlerini, grid dosyasını, çalışma ortamını ve kaynak commit ile bağımlılık kilidini birbirine bağlar. Planlı `train-dev` güncel girdileri planla karşılaştırır ve hücre ayarlarını doğrular.
- **Sonuç.** Çıktı dizini oluşturulmadan önce farklı girdiler ve yanlış koşu ayarları reddedilir. Başlayan deneme, `validation_run.json` ile plan özetine bağlanır. Her yeni deneme pozitif ve benzersiz bir numara taşır.
- **Yürütme.** `run-validation` dondurulmuş planı tek seferde doğrular ve her tarifi ayrı bir deneme dizininde sırayla yürütür. Tamamlanan koşuların kayıp ve doğrulama adımları denetlenir, çıkış durumları ayrı JSON dosyalarına yazılır. Böylece bir koşunun hatası diğer koşuların sonucunu gizlemez. Sonradan tekil yeniden deneme için mevcut `train-dev` akışı kullanılır.
- **Onay.** Deney ayarları [doğrulama planına](../protocol/validation.md) dayanır. Model seçimine yalnız geçerli koşular ve gerçek NiVe1303 ölçümleri girer.

Tek araç seçimi için sonraki [Rank-1 deneyi](0012-rank1-validation.md) bu seçimin geçmişini korur.
