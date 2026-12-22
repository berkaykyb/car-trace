# NiVe1303 doğrulama deney planı

Amaç, gece görüntülerinden öğrenen C yönteminin ayarlarını resmî eğitim bölümünden ayrılan doğrulama araçlarıyla seçmek. Model seçimi bu bölümde biter. Resmî gece testi ve DN-348 iki yönlü dış değerlendirmesi son aşamalarda ayrı yürütülür. [Ana deney kararı](../decisions/0002-protocol.md)

## Veri ayrımı

- Resmî NiVe1303 arşivi doğrulandıktan sonra sabit OSNet ile eğitim önbelleği üret. Aynı arşiv, ön işleme, kodlayıcı profili, sıralı katalog ve eğitim özelliklerini bütün hücrelerde kullan. [Veri kabulü](../data.md)
- Resmî eğitimdeki 703 araçtan 140'ını ayırmak için `--split-seed 42 --validation-ids 140` kullan. Kalan 563 araç `fit` kümesini oluşturur. Ortalama yalnız `fit` görüntülerinden hesaplanır. Aynı doğrulama sorgu ve galerisi her koşuda kullanılır.
- Sorgu ile doğru galeri fotoğrafının görüntü kodu farklı olmalıdır. Tek kodlu doğrulama araçları galeride dikkat dağıtıcı olarak kalabilir. Sorgu, galeri ve fit özetlerini her koşu başlamadan karşılaştır. Kimlik kesişimi veya uygun pozitif eksiği varsa koşuyu durdur. [Sıralama kuralları](../retrieval.md)

## Izgara ve ortak ayarlar

| Öncelik / hücre | Öğrenme oranı | SupCon sıcaklığı | Eğitim tohumları |
|---|---:|---:|---|
| 1 / grid-01 | 0.001 | 0.07 | 42, 73, 101 |
| 2 / grid-02 | 0.001 | 0.10 | 42, 73, 101 |
| 3 / grid-03 | 0.0003 | 0.07 | 42, 73, 101 |
| 4 / grid-04 | 0.0003 | 0.10 | 42, 73, 101 |

Toplam 12 seçim koşusu planlanır. `grid-01` ve seed 42, geliştirme ayrımındaki referans ayarlarıdır. Bütün hücreler merkezlenmiş 512 boyutlu OSNet özellikleri, 512 → 256 → 128 MLP ve AdamW kullanır. AdamW ağırlık çürümesi 0.001'dir. Referans örnekleyici her adımda 64 araçtan dörder kare seçer. CPU koşusunda iki iş parçacığı ve deterministik kip kullanılır. Etkin PyTorch ve bağımlılık sürümleri koşuyla kaydedilir.

Her koşu 300 optimizer güncellemesi yapar. Her adımda kayıp, gradyan normu ve tekrarlanan kare sayısı kaydedilir. Her 30 adımda doğrulama Rank-1, Rank-5 ve MRR ölçülür. Eğriler tanı içindir. Seçime yalnız 300. adımın sonuçları girer ve erken durdurma uygulanmaz.

Çalıştırılabilir ızgara [grid.yaml](../../configs/experiments/grid.yaml) içinde tutulur. Önce depo kökünden `plan-validation` çalıştır. Komut doğrulanmış eğitim girdilerinden bir plan dosyası üretir ve her hücre–tohum çifti için ayrı bir kimlik ayırır. Örnekteki ikinci komut planın ilk koşusunu başlatır.

```sh
uv run --locked python -m nive plan-validation --output runs/validation-plan.json
uv run --locked python -m nive train-dev --plan runs/validation-plan.json --run-id grid-01-seed-42 --learning-rate 0.001 --temperature 0.07 --seed 42 --split-seed 42 --validation-ids 140 --steps 300 --validation-every 30 --threads 2 --output runs/grid-01-seed-42-attempt-01
```

Bütün ızgarayı sırayla yürütmek için kayıtlı planı ve yeni bir çıktı dizinini ver.

```sh
uv run --locked python -m nive run-validation --plan runs/validation-plan.json --output runs/validation-grid
```

Her denemenin kayıp ve doğrulama verisi kendi dizininde, çıkış kodu ve varsa hata nedeni üst dizindeki `*-status.json` dosyasında saklanır. `grid_summary.json` tamamlanan toplu çalışmayı özetler. Bir koşu başarısız olduğunda diğerleri yürütülür ve toplu komut hata koduyla çıkar. Kesintiye uğrayan denemeler `130` koduyla kaydedilir. Tekrar için yeni deneme diziniyle tek koşu komutunu kullan.

## Seçim sırası

Her hücre için üç tohumun 300. adımdaki sonuçlarını birlikte kullan. Rank-5 ve Rank-1, sorgu başına eşit ağırlıklı oranlardır. Karşılaştırmayı yuvarlanmamış değerlerle bu sırada yap.

1. Üç tohumun ortalama Rank-5 değeri daha yüksek olan hücre.
2. Rank-5 ortalaması eşitse ortalama Rank-1 değeri daha yüksek olan hücre.
3. İkisi de eşitse Rank-5 örnek standart sapması daha düşük olan hücre. Payda `n − 1` olur.
4. Eşitlik sürerse tablodaki öncelik sırası.

Seçim bir hücreye uygulanır. Üç tohumun tamamı raporlanır. MRR ve C−B Rank-5 farkı yorum için saklanır. Seçilen hücrede doğrusal başlık, merkezlemesiz MLP ve tekrarsız örnekleme ayrı ayrı denenir. Her kontrol aynı üç tohumu kullanır. Bu 9 kontrolle plan toplam 21 C eğitimi içerir. Kontrol sonuçları ızgara seçimini yeniden açmaz. [Teknik değerlendirme](../../TEKNIK_DEGERLENDIRME.md)

## Geçerli koşu ve yeniden deneme

- Koşu başlamadan kaynak commit, bağımlılık kilidi, arşiv, kodlayıcı, önbellek, fit, sorgu ve galeri özetlerini, hücreyi, tohumu, cihazı ve etkin ayarları kaydet. Kimlik veya girdi özeti uyuşmazsa eğitim başlatılmaz.
- Planlama ve planlı eğitim aynı commit üzerinde çalışır. `src/nive`, `pyproject.toml` ve `uv.lock` üzerindeki yerel değişiklikler önce commit'e alınır. Deneme dizini `<run-id>-attempt-NN` biçimindedir ve daha önce kullanılmamış olmalıdır. Planlı eğitim doğrulamadan sonra `validation_run.json` dosyasına plan özetini ve etkin girdileri yazar.
- Başarılı koşuda çıkış kodu sıfırdır. Adım geçmişi 1–300 aralığını, doğrulama kaydı 30–300 aralığındaki on ölçümü kapsar. Kayıp ve gradyan değerleri sonlu olmalıdır. Son ağırlıklar, etkin yapılandırma, eşleşen sorgu ve galeri manifesti, tahminler ve yeniden hesaplanabilir metrikler birlikte bulunur.
- Kesinti, sıfırdan farklı çıkış, eksik çıktı veya uyuşmayan özet geçersiz deneme olarak kaydedilir. Deneme dizini, nedeni ve çıkış kodu korunur. Aynı ayar ve tohumla yeni dizinde yeniden başlatılır veya doğrulanmış sürdürme kaydıyla 300. adıma tamamlanır. [Kesintiden devam](../training.md#kesintiden-devam)
- Bir hücrenin üç geçerli tohumu yoksa ızgara seçimi bekler. Eksik puanlar tahmin edilmez ve tohum değiştirilmez. Bütçe daralırsa plan ilk ölçümden önce sürümlenir. Ölçüm başladıktan sonra veri, tarif veya kapsam değişirse eski denemeler ayrı tutulur ve yeni protokol sürümü kaydedilir.

Seçilen hücre, referans ayarları ve A/B denetimleri F14.09'da nihai reçeteye taşınır. F15, kilitli son eğitimi tüm resmî eğitim bölümünde sıfırdan yapar ve test ölçümünü açar. [Nihai test giriş kilidi](../decisions/0007-final-evaluation.md)
