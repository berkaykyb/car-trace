# Doğrulama ızgarası ve koşu kimlikleri

[Doğrulama protokolü](../protocol/validation.md) aynı fit, sorgu ve galeri üzerinde dört ayarı ve üç eğitim tohumunu karşılaştırır. Her koşunun aynı veri ve kaynak sürümüne bağlı olduğunu eğitim başlamadan doğrulamak gerekir.

- **Seçenekler.** Elden atanan dizin adları ve CLI parametreleri, hücre veya tohum karışıklığının sonradan bulunmasına yol açabilir. Makinece okunabilir ızgaradan türetilen kimlikler ve dondurulmuş bir girdi kaydı eğitimden önce karşılaştırılabilir.
- **Uygulama.** `plan-validation`, sıra numarası ve tohumdan `grid-NN-seed-S` kimliklerini üretir. Plan arşivi, özellik matrisini, kodlayıcı profilini, fit/sorgu/galeri özetlerini, grid dosyasını, çalışma ortamını ve kaynak commit ile bağımlılık kilidini birbirine bağlar. Planlı `train-dev` güncel girdileri planla karşılaştırır ve hücre ayarlarını doğrular.
- **Sonuç.** Çıktı dizini oluşturulmadan önce farklı girdiler ve yanlış koşu ayarları reddedilir. Başlayan deneme, `validation_run.json` ile plan özetine bağlanır. Her yeni deneme pozitif ve benzersiz bir numara taşır.
- **Onay.** Deney ayarları [doğrulama planına](../protocol/validation.md) dayanır. Bütün ızgaranın yürütülmesi, çıkış durumlarının toplanması ve gerçek metrikler F14.03 kapsamında ele alınır.
