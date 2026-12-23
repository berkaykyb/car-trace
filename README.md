# Car Trace

Car Trace, aynı fiziksel aracı farklı açılardan çekilmiş görüntülerde bulan bir araç yeniden tanıma (ReID) projesi. Gece fotoğrafı kataloğunda en benzer beş farklı araç sıralanır. İki kameralı demoda ise soldaki kayıttan seçtiğin aracın sağdaki kayıtta ne zaman göründüğünü inceleyebilirsin.

- [Kurulum ve hızlı kontrol](#kurulum-ve-hızlı-kontrol)
- [İki kameralı demo](#iki-kameralı-demo)
- [Gece fotoğrafı kataloğu](#gece-fotoğrafı-kataloğu)
- [Yöntem ve sonuçlar](#yöntem-ve-sonuçlar)

## Kurulum ve hızlı kontrol

Windows x86-64 veya Linux x86-64 üzerinde Git ve [uv 0.14.0](https://github.com/astral-sh/uv/releases/tag/0.14.0) kur. `git --version` ve `uv --version` ile terminalden erişebildiğini kontrol et. GPU gerekmez.

```sh
git clone https://github.com/berkaykyb/car-trace.git
cd car-trace
uv python install 3.12.16
uv sync --locked --extra demo
uv run --locked --extra demo pytest -m smoke
```

Son komut, veri veya model dosyası indirmeden CPU ortamını sınar. Demo komutlarını klonladığın `car-trace` dizininde çalıştır. Gerçek eşleşmeleri görmek için aşağıdaki ortak girdileri edin.

| İndirilecek dosya | Proje kökünden hedef yol |
| --- | --- |
| [NiVe1303 v1](https://data.mendeley.com/datasets/42wv2svztx/1) · `NiVe1303.zip` (yaklaşık 330 MB) | `data/raw/NiVe1303.zip` |
| [Open Model Zoo OSNet ağırlığı](https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/vehicle-reid-0001/osnet_ain_x1_0_vehicle_reid.onnx) (yaklaşık 9 MB) | `artifacts/models/osnet_ain_x1_0_vehicle_reid.onnx` |

Hedef klasörleri oluştur. NiVe1303 ZIP dosyasını açmadan taşı. Yayıncının toplu indirme ZIP'i de aynı hedefe konabilir.

```sh
uv run --locked --extra demo python -m nive validate-data --decode
uv run --locked --extra demo python -m nive verify-encoder
uv run --locked --extra demo python -m nive extract-features --partition train
```

İlk iki komut arşivi ve OSNet ağırlığını doğrular. Üçüncüsü CPU'da eğitim görüntülerini işleyip `artifacts/features/train.npz` dosyasını üretir. Uyumlu bir önbellek varsa yeniden kullanılır.

## İki kameralı demo

1. `libx264` içeren [FFmpeg](https://ffmpeg.org/download.html) kur ve `ffmpeg -version` komutunun çalıştığını kontrol et.
2. Yayıncının [Aralık 2026 RoundaboutHD sürümünden](https://huggingface.co/datasets/yl4300/RoundaboutHD/blob/c359eb9138359a6194e022764fd144c3ef8a2f23/RoundaboutHD.zip) `RoundaboutHD.zip` dosyasını indir (yaklaşık 8 GB). ZIP'i açmadan proje köküne koy. Kaynak ZIP, çıkarılan iki video ve oynatma önbelleği için en az 12 GB boş alan ayır.
3. Ortak kurulumdan sonra aşağıdaki komutları çalıştır. İlk komut iki kaydı ve etiketlerini `data/demo/roundabouthd/` dizinine çıkarır. İkincisi Model V2 başlığını ve manifestini üretir. Bu iki adımı ilk kurulumda birer kez çalıştır.

   ```sh
   uv run --locked --extra demo python -m tools.import_roundabout RoundaboutHD.zip
   uv run --locked --extra demo python tools/rank1.py --fit-selected --output runs/rank1-v2-demo-42
   uv run --locked --extra demo python app.py --video --open
   ```

İlk açılışta FFmpeg iki videoyu tarayıcı için dönüştürür ve model araç izlerini işler. Sonraki açılışlarda `player-v4/` önbelleği kullanılır. Terminali açık tut ve tarayıcı kendiliğinden açılmazsa [127.0.0.1:7866](http://127.0.0.1:7866) adresine git.

**İlk deneme.** Sol videoyu `00:14,1` civarına sar ve sol alttaki aracın kutusuna tıkla. **Geçişi oynat** ile aracın sol kameradan çıkışını ve sağ kameraya girişini izle. **O ana git** sağ kaydı yaklaşık `00:55,7` anına sarar. [Demo rehberi](docs/demo.md#iki-kameralı-video-demosu)

## Gece fotoğrafı kataloğu

Ortak kurulumdan sonra aşağıdaki komutları çalıştır. Katalog V1'in A, B ve C yöntemlerini gösterir. Eğitimi bir kez çalıştır ve sonraki açılışlarda son komutu kullan.

```sh
uv run --locked --extra demo python -m nive extract-features --partition test
uv run --locked --extra demo python tools/train_final.py --output runs/final-seed-42
uv run --locked --extra demo python app.py --final --open
```

[127.0.0.1:7860](http://127.0.0.1:7860) adresinden bir sorgu seç. **Tüm yöntemler** merkezlemeli OSNet sonucunu da açar. **Doğru eşleşmeyi göster** ile veri setindeki gerçek eşleşmenin fotoğrafını ve sırasını görebilirsin. [Katalog rehberi](docs/demo.md#nihai-model-prototipi)

## Yöntem ve sonuçlar

```mermaid
flowchart LR
    A[Araç görüntüsü] --> B[OpenVINO ile OSNet özellikleri]
    B --> C[Eğitilmiş araç temsil katmanı]
    C --> D[Kosinüs benzerliği]
    D --> E[Fotoğraf galerisi veya ikinci kamera adayları]
```

OSNet, kırpılmış araç görüntüsünü 512 boyutlu bir vektöre dönüştürür. Eğitim bölümünden hesaplanan ortalama ve eğitilen temsil katmanı, benzer görünen farklı araçları ayırt etmeye yardımcı olur. Fotoğraf aramasında sorguyla aynı görüntü kodunu taşıyan kareler elenir ve her araç en yüksek skorlu karesiyle temsil edilir. Video demosu kayıtlı takip kutularını kullanır. Kameralar arası adayları geçiş zamanına göre sınırlar ve skorlar birbirine yakınsa eşleşme göstermeyebilir. Benzerlik skoru bir olasılık değildir.

| NiVe1303 resmî test (2.887 sorgu, seed 42) | V1 | V2 |
| --- | ---: | ---: |
| Rank-1 · İlk aday doğru | %53,00 | **%63,84** |
| Rank-5 · İlk beş adaydan biri doğru | %82,65 | **%85,94** |

Bu ölçüm, doğru aracın galeride bulunduğu kapalı küme protokolüyle yapıldı. İki kamera demosunun sonuçları ayrı raporlanır. [Ölçüm ve yeniden üretim](reports/rank1-final.md) · [Model seçimi](reports/rank1.md)

## Ayrıntılar

| Konu | Belge |
| --- | --- |
| Kurulum, testler ve kalite kontrolleri | [Geliştirme ortamı](docs/setup.md) |
| Veri, lisanslar ve atıflar | [Kaynak envanteri](docs/sources.md) · [Veri doğrulama](docs/data.md) |
| Eğitim ve değerlendirme | [Eğitim rehberi](docs/training.md) · [Sıralama ve metrikler](docs/retrieval.md) |
| Dosya yapısı | `src/nive/` model ve arama, `ui/` tarayıcı arayüzleri, `tools/` deney ve kurulum komutları, `reports/` ölçüm raporları |
| Teknik tasarım ve geliştirme durumu | [Teknik tasarım](NiVe1303_Teknik_Tasarim.md) · [Proje yol haritası](PROJECT_ROADMAP.md) |
