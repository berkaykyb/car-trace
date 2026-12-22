# Araç eşleştirme önizlemesi

Bu yerel önizleme, NiVe1303 geliştirme ayrımındaki gerçek fotoğraflar ve kayıtlı sıralamalarla A, B ve C yöntemlerini karşılaştırır. Beş örnek, başarılı eşleşmeleri ve hataları yan yana gösterir. C yöntemi `grid-01`, tohum 42, adım 300 koşusundan gelir. [Doğrulama sonuçları](../reports/validation.md)

## Açılış ve yeniden üretim

`runs/preview/car-trace.html` dosyasını tarayıcıda aç. Örnek seçici sorguyu ve üç aday listesini birlikte değiştirir. Fotoğrafı büyütmek için üzerine tıkla. Yeşil çerçeve doğru aracı gösterir. Doğru araç ilk beşin dışındaysa başlık tam sırasını verir. Benzerlik değeri kosinüs skorudur.

NiVe1303 arşivi ve doğrulama koşularının ZIP dosyası hazırsa proje kökünden çalıştır.

```sh
uv run --locked python tools/build_validation_preview.py data/raw/NiVe1303.zip path/to/nive1303-v1-validation.zip runs/preview/car-trace.html
```

Komut, doğrulama kataloglarını ve A/B/C tahmin dosyalarının özetlerini kontrol eder. Çıktı önceden varsa yeni bir dosya adı kullan. HTML fotoğrafları içinde taşıdığı için yerel sunucu gerektirmez. Tablo 532 geliştirme sorgusunun ortalamasını gösterir. Beş örnek, tek tek sorguları incelemek için seçildi.

Görüntüler yerel çıktı dizininde tutulur. Protokol, aynı görüntü kodlu adayları eler ve her aracı en benzer karesiyle temsil eder. [Arama sözleşmesi](retrieval.md)
