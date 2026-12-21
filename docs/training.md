# A, B ve C yöntemlerini doğrulama

A ve B aynı sabit OSNet özelliklerini kullanır. A her vektörü birim uzunluğa getirir. B önce aynı normalizasyonu yapar, sonra yalnız eğitim için seçilen araçların ortalamasını çıkarıp tekrar normalizasyon uygular. C, bu temsillerin üzerine eğitilen 512 → 256 → 128 boyutlu MLP'yi ekler.

NiVe1303'ün eğitim araçları kimlik bazında bölünür. Varsayılan ayrım 563 eğitim ve 140 doğrulama kimliğidir. Doğrulama sorgusu ile galerideki gerçek eşleşme farklı görüntü kodlarından gelir. Tek kodlu doğrulama araçları galeride dikkat dağıtıcı olarak kalabilir. Resmî test görüntüleri model seçimine ve eğitim ortalamasına katılmaz.

Arşiv doğrulandıktan sonra eğitim önbelleğini hazırla ve geliştirme koşusunu başlat.

```sh
uv run --locked python -m nive extract-features --partition train
uv run --locked python -m nive run-baselines --output runs/baselines-dev
uv run --locked python -m nive train-dev --output runs/projection-dev
```

Varsayılan C koşusu AdamW ile 300 güncelleme yapar. Her güncellemede 64 farklı araçtan dörder görüntü seçilir. Doğrulama, eğitimden ayrı kimliklerle ve 30 adımda bir yapılır. Karşılaştırma kontrolleri için `--linear`, `--no-center` ve `--avoid-repeat` seçenekleri bulunur. Parametre, filtre veya model seçimi bu geliştirme sonuçlarıyla yapılır. Gece → gündüz ve gündüz → gece değerlendirmeleri ayrı aşamada kalır.

| Çıktı | İçerik |
|---|---|
| `split.json` ve `fit_center.pt` | Ayrık fotoğraf listeleri, özetler ve eğitim ortalaması |
| `A/`, `B/`, `C/` | Aynı sorgu ve galeride adaylar, tam sıralar ve metrikler |
| `loss.csv`, `validation.csv`, `training_config.json` | Adım bazında kayıp, gradyan, doğrulama ve CPU ayarları |
| `nive_mlp.pt` | Projeksiyon ağı, ortalama ve eğitim kaynağı bilgisi. Yükleyici tensörleri ve kaynak/ortalama uyumunu denetler. |
| `development.json` | Koşunun tamamlandığını ve hangi yöntemlerin karşılaştırıldığını gösteren özet |

Resmî NiVe1303 arşivi edinilene kadar bu komutların uçtan uca doğrulaması sentetik arşiv ve özelliklerle sınırlı. Gerçek veri başarı sonuçları henüz üretilmedi.
