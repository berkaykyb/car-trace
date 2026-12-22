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

Doğrulama geçişleri çıkarım kipinde çalışır ve BatchNorm istatistiklerini korur. Eğitim sonraki güncellemede eğitim kipinde devam eder. Nihai eğitim için `train_full_projection` tüm resmî eğitim satırlarından ortalamayı yeniden çıkarır, projeksiyonu sıfırdan eğitir ve doğrulama çağrısı yapmaz. Bu yordam kilitli nihai koşuya F15'te bağlanır.

| Çıktı | İçerik |
|---|---|
| `split.json` ve `fit_center.pt` | Ayrık fotoğraf listeleri, özetler ve eğitim ortalaması |
| `A/`, `B/`, `C/` | Aynı sorgu ve galeride adaylar, tam sıralar ve metrikler |
| `loss.csv`, `validation.csv`, `training_config.json` | Adım bazında kayıp, gradyan, doğrulama ve CPU ayarları |
| `nive_mlp.pt` | Projeksiyon ağı, ortalama ve eğitim kaynağı bilgisi. Yükleyici tensörleri ve kaynak/ortalama uyumunu denetler. |
| `resume.pt` | Tamamlanan adım, AdamW momentleri, model, NumPy ve PyTorch rastgelelik durumları ve adım geçmişi |
| `development.json` | Koşunun tamamlandığını ve hangi yöntemlerin karşılaştırıldığını gösteren özet |

Resmî NiVe1303 arşivi edinilene kadar bu komutların uçtan uca doğrulaması sentetik arşiv ve özelliklerle sınırlı. Gerçek veri başarı sonuçları henüz üretilmedi.

## Kesintiden devam

Eğitim varsayılan olarak her 30 adımda ve son adımda `resume.pt` dosyasını atomik olarak günceller. Kesilen koşudan devam ederken toplam hedef adımı, yeni çıktı dizinini ve eski sürdürme dosyasını belirt.

```sh
uv run --locked python -m nive train-dev --steps 300 --resume runs/projection-dev/resume.pt --output runs/projection-dev-resumed
```

Toplam adım hedefi uzatılabilir. Model seçenekleri, öğrenme ayarları, tohumlar, iş parçacığı sayısı, doğrulama aralığı ve veri kimliği önceki koşuyla eşleşmelidir. Kaydetme aralığı `--checkpoint-every` ile ayarlanabilir. `nive_mlp.pt` çıkarım içindir. Bir kesintiden sonra son tamamlanmış kayıttaki adım ve geçmiş kullanılır.

## Küçük grupta öğrenme kontrolü

```sh
uv run --locked python -m nive check-learning --identities 4 --steps 40
```

Komut geliştirme ayrımının yalnız `fit` bölümünden araç başına iki farklı görüntü kodu seçer. Varsayılan koşu dört araçtan seçilen sekiz görüntüyü 40 adım boyunca kullanır. JSON özetinin `run_kind` alanı `fit_learning_check` olur. İlk ve son adımda güncelleme öncesi kayıplar, eşit olasılıklı eşleşmenin kaybı, grup özeti ve etkin ayarlar yazılır. Son kayıp hem ilk kayıptan hem eşit olasılıklı eşleşmenin kaybından küçük olmalıdır. Görüntü ve araç sayısı yetersizse veya bu koşul sağlanmazsa komut hata kodu döndürür. Bu tanı akışı Rank-1 veya Rank-5 üretmez. [Ölçüt ve veri sınırı](decisions/0006-training-check.md)
