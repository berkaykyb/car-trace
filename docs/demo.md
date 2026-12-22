# Araç eşleştirme demosu

## Nihai model prototipi

Yerel `runs/final-seed-42/car-trace.html` dosyasını aç. İlk üç resmî sorgu için A, B ve C yöntemlerinin ilk beş adayı gösterilir. Tam katalogda sorgular arasında geçmek için proje kökünden canlı arayüzü çalıştır.

```sh
uv run --locked --extra demo python app.py --archive data/raw/NiVe1303.zip --train-cache artifacts/features/train.npz --test-cache artifacts/features/test.npz --protocol-lock configs/experiments/final.yaml --run runs/final-seed-42
```

[Yerel kataloğu aç](http://127.0.0.1:7860). C yöntemi 703 aracın tamamıyla eğitilen seed 42 ağırlıklarını kullanır. Arayüz sorgu başına sonuç gösterir.

Yerel ağırlık veya test önbelleği eksikse aşağıdaki komutlarla üret. Var olan koşunun üzerine yazılmaz.

```sh
uv run --locked python tools/train_final.py --output runs/final-seed-42
uv run --locked python -m nive extract-features --partition test
```

## Canlı katalog

Katalog, seçilen sorguyu ortak arama koduyla yeniden sıralar. NiVe1303 arşivini, doğrulanmış eğitim özelliklerini ve bir geliştirme koşusunu kullanır. Yerel sunucu `127.0.0.1` adresinde çalışır ve Gradio paylaşımı kapalıdır.

Doğrulama ZIP dosyasındaki `nive1303-v1-validation/grid-01-seed-42-attempt-01` klasörünü `runs/` içine çıkar. Klasörde `training_config.json`, `validation_run.json`, `nive_mlp.pt` ve A/B/C değerlendirme kayıtları bulunmalı. Proje kökünden çalıştır.

```sh
uv run --locked --extra demo python app.py --archive data/raw/NiVe1303.zip --train-cache artifacts/features/train.npz --run runs/nive1303-v1-validation/grid-01-seed-42-attempt-01
```

[Yerel kataloğu aç](http://127.0.0.1:7860). Katalog listesinden sorgu seçebilir, görüntü koduna göre filtreleyebilir veya rastgele bir sorgu açabilirsin. A ve C panelleri başlangıçta görünür. B'yi onay kutusundan aç. **Gerçeği göster** doğru adayı metinle işaretler ve doğru araç ilk beşin dışındaysa gerçek sırasını gösterir. Fotoğraflar tıklayarak veya klavyeyle büyütülebilir.

7860 kullanımda ise komuta `--port 7865` ekle. [Kataloğu 7865 üzerinden aç](http://127.0.0.1:7865).

Koşu özeti için sorgular, galeri, model dönüşümü, koşu kimliği ve kayıtlı metrikler doğrulanır. Metrikler yoksa veya doğrulama başarısız olursa özetin yerine durum mesajı görünür. Model ve katalog girdileri verilmeden açılan demo başlangıç yönergesini gösterir.

## Sunucusuz önizleme

Bu yerel önizleme, NiVe1303 geliştirme ayrımındaki gerçek fotoğraflar ve kayıtlı sıralamalarla A, B ve C yöntemlerini karşılaştırır. Beş örnek, başarılı eşleşmeleri ve hataları yan yana gösterir. C yöntemi `grid-01`, tohum 42, adım 300 koşusundan gelir. [Doğrulama sonuçları](../reports/validation.md)

### Açılış ve yeniden üretim

`runs/preview/car-trace.html` dosyasını tarayıcıda aç. Örnek seçici sorguyu ve üç aday listesini birlikte değiştirir. Fotoğrafı büyütmek için üzerine tıkla. Yeşil çerçeve doğru aracı gösterir. Doğru araç ilk beşin dışındaysa başlık tam sırasını verir. Benzerlik değeri kosinüs skorudur.

NiVe1303 arşivi ve doğrulama koşularının ZIP dosyası hazırsa proje kökünden çalıştır.

```sh
uv run --locked python tools/build_validation_preview.py data/raw/NiVe1303.zip path/to/nive1303-v1-validation.zip runs/preview/car-trace.html
```

Komut, doğrulama kataloglarını ve A/B/C tahmin dosyalarının özetlerini kontrol eder. Çıktı önceden varsa yeni bir dosya adı kullan. HTML fotoğrafları içinde taşıdığı için yerel sunucu gerektirmez. Tablo 532 geliştirme sorgusunun ortalamasını gösterir. Beş örnek, tek tek sorguları incelemek için seçildi.

Görüntüler yerel çıktı dizininde tutulur. Protokol, aynı görüntü kodlu adayları eler ve her aracı en benzer karesiyle temsil eder. [Arama sözleşmesi](retrieval.md)
