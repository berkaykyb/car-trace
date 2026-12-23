# Araç eşleştirme demosu

## İki kameralı video demosu

İlk kurulumda [README'deki ortak kurulumu ve iki kameralı demo adımlarını](../README.md#iki-kameralı-demo) tamamla. Hazır bir kurulumda proje kökünden aşağıdaki komutu çalıştır. [Video demosu](http://127.0.0.1:7866) açılır.

```sh
uv run --locked --extra demo python app.py --video --open
```

Sol panel kaynak kayıttaki Kamera 02, sağ panel kaynak kayıttaki Kamera 01 görüntüsünü oynatır. İkisi de 10 dakikadır. Sol oynatıcının zaman çubuğunu 00:14,1 civarına getir. İnce yeşil çerçeve içindeki araca tıkla. **Geçişi oynat** sol araç görüntüden çıkana kadar oynatır ve sağ kaydı modelin seçtiği adayın girişinden hemen önce başlatır. Her videoyu ayrı oynatabilir, duraklatabilir ve zaman çubuğundan sarabilirsin.

Fare tekerleği imlecin çevresini 5× büyütebilir. Yakınlaştırınca görüntüyü sürükle. Ölçek düğmesi ilk görünüme döner. İki oynatıcıda da beş saniye geri/ileri sarma, hız ve tam ekran kontrolleri var.

Seçimden sonra kameraların altındaki kart yaklaşık üç saniye boyunca geçişi canlandırır. **O ana git** sağ videoyu adayın ilk göründüğü karede durdurur. Örnekte 00:55,7 ve %95,4 görünür. Yüzde, görsel benzerliği ifade eder. [Arayüz kararı](decisions/0014-video-interface.md)

Demonun veri klasörü `data/demo/roundabouthd/`. `tools.import_roundabout` aşağıdaki dosyaları doğrudan yayıncı ZIP'inden çıkarır. Daha önce elle hazırladığın bir veri klasörün varsa içeriğini bu tabloyla kontrol edebilirsin. [RoundaboutHD dosya yapısı](https://github.com/siri-rouser/RoundaboutHD#dataset-contents)

| Arşivdeki yol | `data/demo/roundabouthd/` içindeki dosya |
| --- | --- |
| `imagesc001/video.mp4` | `camera-01.mp4` |
| `imagesc002/video.mp4` | `camera-02.mp4` |
| `imagesc001/SCT/SCT_GT.txt` | `camera-01-tracks.txt` |
| `imagesc002/SCT/SCT_GT.txt` | `camera-02-tracks.txt` |
| `Multi_CAM_Ground_Turth.txt` | `Multi_CAM_Ground_Turth.txt` (video değerlendirmesi için) |

Doğrulanan [Aralık 2026 arşivi](https://huggingface.co/datasets/yl4300/RoundaboutHD/blob/c359eb9138359a6194e022764fd144c3ef8a2f23/RoundaboutHD.zip) 8.075.397.921 bayt. Yayıncının SHA-256 değeri `5ee8b3d46ad71e1623d83042c55e590200d33a569021adb91bc97a3db1c9b6e7`. İçe aktarma, çıkarılan dosyaları ZIP'in CRC kayıtlarına göre doğrular.

İlk çalıştırmada FFmpeg tam kayıtları tarayıcıda oynanabilir biçime dönüştürür. Model özellikleri ve videolar `player-v4/` altında yeniden kullanılır. 7866 kullanımda ise komuta `--port 7867` ekleyebilirsin.

Kutular her kameranın kendi takip etiketlerinden gelir. Model V2, çıkıştan 20–65 saniye sonra diğer kameraya giren araçları karşılaştırır. Zayıf veya birbirine çok yakın sonuçlarda kutu göstermez. [Eşleştirme kuralları](decisions/0013-video-v2.md)

Video için `runs/rank1-v2-demo-42/head.pt` ve aynı klasördeki `manifest.json` gerekir. Ağırlığı üretme komutu [Model V2 raporunda](../reports/rank1.md#demo-ağırlığı) yer alır. Windows'ta hazır sanal ortam ile `.venv\Scripts\python.exe app.py --video --open` çalışır. Fotoğraf kataloğundaki `--final` seçeneği V1 deneylerini açar.

## Nihai model prototipi

Proje kökünde aşağıdaki komutu çalıştır. Tarayıcı [127.0.0.1:7860](http://127.0.0.1:7860) adresinde açılır. Terminali açık tut.

```sh
uv run --locked --extra demo python app.py --final --open
```

Windows'ta mevcut sanal ortamı kullanmak için `.venv/Scripts/python.exe app.py --final --open` çalıştırabilirsin. HTML, CSS, JavaScript ve sunucu `ui/` dizininde. `app.py` başlatıcıdır.

Soldan bir sorgu veya hazır örnek seç. **Tüm yöntemler** B'yi de ekler. **Doğru eşleşmeyi göster**, veri setinde sorguyla aynı araç kimliğini taşıyan farklı kodlu bir galeri fotoğrafını açar. Doğru araç ilk beş adayın dışındaysa tam sırası da görünür. Resmî ölçüm dosyaları doğrulandığında Rank‑1 ve Rank‑5 tablosu sonuçların altında açılır. Seed 42 ağırlıkları `runs/final-seed-42/` içindedir.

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

[Yerel kataloğu aç](http://127.0.0.1:7860). Katalog listesinden sorgu seçebilir, görüntü koduna göre filtreleyebilir veya rastgele bir sorgu açabilirsin. A ve C panelleri başlangıçta görünür. B'yi **Tüm yöntemler** seçeneğiyle açabilirsin. Fotoğraflar tıklayarak veya klavyeyle büyütülebilir.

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
