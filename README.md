# Car Trace

Car Trace, iki farklı kameradan kaydedilmiş görüntülerde aynı fiziksel aracı bulan bir araç yeniden tanıma (ReID) projesidir. Soldaki kameradan seçtiğin aracın sağdaki kamerada ne zaman göründüğünü Model V2 ile eşleştirir.

Hazır oynatma videoları, takip etiketleri ve eğitilmiş Model V2 ağırlığı (~95 MB) depo içindedir. Klonladıktan sonra ek veri seti indirmen veya FFmpeg kurman gerekmez.

## Hızlı başlangıç

Windows x86-64 veya Linux x86-64 üzerinde Git ve [uv 0.14.0](https://github.com/astral-sh/uv/releases/tag/0.14.0) kurulu olmalıdır. GPU gerekmez.

```sh
git clone https://github.com/berkaykyb/car-trace.git
cd car-trace
uv python install 3.12.16
uv sync --locked --extra demo
uv run --locked --extra demo python app.py --open
```

Tarayıcı kendiliğinden açılmazsa [http://127.0.0.1:7866](http://127.0.0.1:7866) adresine git. Port doluysa `--port 7867` ekleyebilirsin. (`--video` bayrağı isteğe bağlı olarak desteklenir.)

**İlk deneme:** Sol videoyu `00:14,1` civarına getir ve sol alttaki koyu renk aracın kutusuna tıkla. **Geçişi oynat** ile aracın çıkışını ve sağ kameraya girişini izleyebilir, **O ana git** ile sağ kaydı `00:55,7` anına sarabilirsin. Benzerlik skoru yaklaşık **%95,4** görünür.

## Nasıl çalışır?

```mermaid
flowchart LR
    A[Araç kırpmaları] --> B[OpenVINO ile OSNet özellikleri]
    B --> C[Eğitilmiş Model V2 başlığı]
    C --> D[Kosinüs benzerliği]
    D --> E[İkinci kamera adayları]
```

OSNet, her araç görüntüsünü 512 boyutlu bir vektöre dönüştürür. NiVe1303 üzerinde eğitilen V2 başlığı, birbirine benzeyen farklı araçları ayırmak için bu temsili günceller. Demoda çıkıştan 20–65 saniye sonra sağ kameraya giren adaylar karşılaştırılır; skor zayıfsa veya ilk iki aday çok yakınsa kutu gösterilmez. Benzerlik skoru bir olasılık değildir.

| NiVe1303 resmî test (2.887 sorgu, seed 42) | V1 | V2 |
| --- | ---: | ---: |
| Rank-1 · İlk aday doğru | %53,00 | **%63,84** |
| Rank-5 · İlk beş adaydan biri doğru | %82,65 | **%85,94** |

İki kameralı kayıtta 95 doğrulanabilir geçişin 92'sinde doğru araç ilk sıraya konmuştur. Ayrıntılar [sonuç raporunda](reports/rank1-final.md) ve [model seçim raporunda](reports/rank1.md) yer alır.

## Dahil edilen demo dosyaları

| Dosya | İçerik |
| --- | --- |
| `data/demo/roundabouthd/player-v4/camera-1.mp4` & `camera-2.mp4` | RoundaboutHD 10 dakikalık oynatma videoları (MIT) |
| `data/demo/roundabouthd/player-v4/descriptors.npz` & `tracks.json` | Önceden hazırlanmış Model V2 özellikleri ve takip kutuları |
| `data/demo/roundabouthd/camera-01-tracks.txt` & `camera-02-tracks.txt` | Özet doğrulaması için kamera bazlı takip etiketleri |
| `runs/rank1-v2-demo-42/head.pt` & `manifest.json` | Eğitilmiş Model V2 ağırlığı ve üretim manifesti |

Eski fotoğraf kataloğu arayüzü kaldırılmıştır. `pyproject.toml`, `uv.lock` ve `configs/experiments/final.yaml` dosyaları mevcut model ve video manifest özetlerini korumak için değiştirilmemiştir.

## Sıfırdan yeniden üretim (isteğe bağlı)

Ham veri setlerinden model ağırlığını ve `player-v4/` paketini kendin üretmek istersen:

1. `NiVe1303.zip` dosyasını [Mendeley Data](https://data.mendeley.com/datasets/42wv2svztx/1) üzerinden `data/raw/NiVe1303.zip` yoluna koy.
2. [Open Model Zoo OSNet ağırlığını](https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/vehicle-reid-0001/osnet_ain_x1_0_vehicle_reid.onnx) `artifacts/models/osnet_ain_x1_0_vehicle_reid.onnx` yoluna koy.
3. `libx264` destekli FFmpeg kur ve [RoundaboutHD.zip](https://huggingface.co/datasets/yl4300/RoundaboutHD/blob/c359eb9138359a6194e022764fd144c3ef8a2f23/RoundaboutHD.zip) arşivini indirip `tools.import_roundabout` ile içe aktar.

```sh
uv run --locked --extra demo python -m nive validate-data --decode
uv run --locked --extra demo python -m nive verify-encoder
uv run --locked --extra demo python -m nive extract-features --partition train
uv run --locked --extra demo python -m tools.import_roundabout RoundaboutHD.zip
uv run --locked --extra demo python tools/rank1.py --fit-selected --output runs/rank1-v2-demo-42
```

## Ayrıntılar

| Konu | Belge |
| --- | --- |
| Demo kullanımı ve kontroller | [Demo rehberi](docs/demo.md) |
| Kurulum ve kalite kontrolleri | [Geliştirme ortamı](docs/setup.md) |
| Veri, lisanslar ve atıflar | [Kaynak envanteri](docs/sources.md) · [Veri doğrulama](docs/data.md) |
| Eğitim ve değerlendirme | [Eğitim rehberi](docs/training.md) · [Sıralama ve metrikler](docs/retrieval.md) |
| Dosya yapısı | `src/nive/` model ve arama, `ui/` video arayüzü, `tools/` deney ve kurulum komutları, `reports/` ölçüm raporları |
| Teknik tasarım ve geliştirme durumu | [Teknik tasarım](NiVe1303_Teknik_Tasarim.md) · [Proje yol haritası](PROJECT_ROADMAP.md) |
