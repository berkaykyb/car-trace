# Aday sıralaması ve metrikler

Arama, normalize edilmiş sorgu ve galeri vektörlerini yalnız aynı yöntem ve dönüşüm kimliğinde karşılaştırır. NiVe1303'te sorguyla aynı görüntü kodunu taşıyan bütün galeri kareleri elenir. Bir araçtan birden fazla uygun kare kalırsa skoru en yüksek olan kare temsilci olur.

Eşit araç skorunda küçük sayısal kimlik önce gelir. Aynı araca ait eşit fotoğraf skorunda ilk galeri satırı seçilir. Aday listesi en fazla beş farklı araç içerir. Değerlendirme için `k=None` ile tam liste alınır. Galerinin fiziksel sırası eşit kareler için kullanılan sıradır.

Gerçek sorgu kimliği, arama tamamlandıktan sonra değerlendirme modülüne verilir. Bu modül Rank-1, Rank-5, ortalama ters sıra (MRR), CMC eğrisi ve görüntü kodu kırılımlarını hesaplar. Araç başına eşit ağırlıklı oran da sorgu başına ağırlıklı orandan ayrı verilir. Sıra kaydı eksikse, aynı sorgu iki kez geldiyse veya doğru araç tam listede yoksa ölçüm durur.

Testlerde aynı kodun elenmesi, tekrar eden araçların birleştirilmesi, sayısal kimlik eşitliği ve NumPy sonucunun bağımsız arama döngüsüyle uyumu doğrulanır. Resmî ONNX ağırlığıyla sentetik görüntülerden sıralama ve özet üretildi. NiVe1303 deneyinin gerçek Rank-1 ve Rank-5 değerleri tam arşiv ve eğitim koşusu tamamlandığında üretilecek.

## Sorgu ve değerlendirme komutu

`evaluate` aynı sorgu ve galeri üzerinde A, B veya C yöntemini çalıştırır. Geliştirme bölümünde daha önce eğittiğin C ağını `--checkpoint` ile yeniden yükleyebilirsin. `--query-key` tek bir katalog sorgusunun ilk beş adayını gösterir. `--output` bütün sorguları puanlayıp yeni bir koşu dizini yazar.

```sh
uv run --locked python -m nive evaluate --method A --output runs/development-a
uv run --locked python -m nive evaluate --method C --checkpoint runs/projection-dev/nive_mlp.pt --output runs/development-c
uv run --locked python -m nive evaluate --method B --query-key '<split.json içindeki query_keys girdisi>'
```

Nihai test için F14'te onaylanan protokol kilidi gerekir. Komut kilitteki arşiv, eğitim önbelleği, eğitim satırları, sorgular ve galeri özetleri eşleşince test önbelleğini açar. C yönteminin mimarisi, merkezleme seçimi ve eğitim adımı da kilitle eşleşmelidir. Resmî kilit ve gerçek test koşusu F14 ve F15 aşamalarında oluşturulur. [Nihai değerlendirme kararı](decisions/0007-final-evaluation.md)

## Koşu dosyaları ve yeniden hesaplama

Değerlendirme kaydı dört dosya üretir.

| Dosya | İçerik |
|---|---|
| `ranks.csv` | Her sorgunun gerçek araç sırası ve uygun toplam aday sayısı |
| `predictions.csv` | İlk beş araç, temsilci fotoğrafı ve benzerlik skoru |
| `metrics.json` | Kaydetme sırasında hesaplanan ölçüm özeti |
| `manifest.json` | Koşu, protokol, galeri ve yöntem kimlikleri, beklenen sorgular ve CSV özetleri |

Geçerli bir koşu dizini çalışma dizini adıyla aynı kimliği taşır ve tamamlanma manifesti en son yayımlanır. `report-run` CSV dosya özetlerini denetler ve metrikleri tam sıralardan yeniden hesaplar.

```sh
uv run --locked python -m nive report-run runs/<candidate>
uv run --locked python -m nive report-run runs/<candidate> --against runs/<reference>
```

İkinci komutun farkı aday eksi referans olarak hesaplanır. Koşuların sorgu, galeri ve protokol kimlikleri eşleşmelidir. Rank-1 ve Rank-5 için iyileşen, düşen, iki koşuda isabet eden ve iki koşuda kaçan sorgular ayrı sayılır. %95 bootstrap aralığı oluşturulurken bir aracın bütün sorguları birlikte yeniden örneklenir. Varsayılan `--bootstrap 2000 --seed 42`; dilersen `--protocol` ile beklenen protokolü de zorunlu tutabilirsin.
