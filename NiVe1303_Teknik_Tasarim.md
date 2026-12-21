# Gece görüntülerinde aynı aracı bulma

**NiVe1303 ile araç yeniden tanıma (Vehicle Re-Identification) · Teknik tasarım · v1.0**

Bir otomobilin gece çekilmiş tek fotoğrafı verildiğinde sistem, farklı görüşlerden çekilmiş fotoğraflar arasında aynı fiziksel aracı arar. Ekranda beş farklı araç adayı ve her adayın sorguya en çok benzeyen fotoğrafı görünür. Arayüz, hazır model ile ek eğitim alan modelin sıralamalarını yan yana gösterir.

**Araştırma sorusu** — Gece görüntülerinden öğrenilen küçük bir sinir ağı, doğru aracı ilk beş aday arasına alma oranını nasıl değiştiriyor? Bu oran artarken ilk sıradaki başarı nasıl değişiyor?

## 1. Kullanım senaryosu ve sınırlar

Örneğin sorgu, beyaz bir otomobilin önden çekilmiş fotoğrafıdır. Galeride benzer gövde rengine sahip yüzlerce araç bulunabilir. Doğru cevap, sorgudaki otomobilin başka bir görüntüsünü içeren araç kaydıdır. Birbirinin aynısı görünen iki farklı otomobil, ölçümde iki farklı kimliktir.

| Kavram | Bu projedeki anlamı |
|---|---|
| Sorgu (*query*) | Aranacak tek aracın kırpılmış görüntüsü |
| Galeri (*gallery*) | Fotoğrafları araç kimliğine göre önceden gruplanmış arşiv |
| Araç kimliği | Veri setindeki anonim klasör numarası. Modele girdi olarak verilmez. |
| Görüntü kodu | Dosya adındaki `N`, `S`, `EN` veya `ES` öneki. Karşılaştırmada filtre olarak kullanılır. |
| Aday | Bir araç kimliği, o aracın en yüksek puanlı fotoğrafı ve kosinüs benzerliği |
| Başarı | Gerçek araç kimliğinin ilk sırada veya ilk beş farklı kimlik arasında bulunması |

Ana test **kapalı küme** varsayımıyla çalışır. Her sorgunun doğru karşılığı galeride vardır. Galeride hiç bulunmayan araçları reddetme, canlı trafik takibi, araç tespiti ve plaka okuma kapsam dışıdır. Model kırpılmış görüntünün bütününü görür. Plaka alanları ayrıca maskelenmediği için görsel olarak bu bölgeden hiç yararlanmadığı ileri sürülemez.

## 2. Ölçülen performans ve tasarım kararı

Aynı 2.887 sorgu ve 11.778 galeri fotoğrafı üzerinde üç yöntem karşılaştırıldı. Her sorguda aynı görüntü kodunu taşıyan tüm galeri kareleri elendi. Kalan fotoğraflar araç kimliğine göre gruplandı. Aşağıdaki değerler bu projede elde edilen sonuçlardır.

| Yöntem | Temsil | İlk sırada doğru | İlk beşte doğru |
|---|---:|---:|---:|
| A · Hazır OSNet | 512 boyut | 1.701 / 2.887 (%58,92) | 2.276 / 2.887 (%78,84) |
| B · OSNet + merkezleme | 512 boyut | **1.722 / 2.887 (%59,65)** | 2.294 / 2.887 (%79,46) |
| C · OSNet + merkezleme + eğitilmiş MLP | 128 boyut | 1.508 / 2.887 (%52,23) | **2.359 / 2.887 (%81,71)** |

**Beş aday gösteren arayüzde C, tek aday karşılaştırmasında B öne çıkıyor.** C, A'ya göre ilk beşte 83 ek isabet sağladı. İlk sıradaki isabet sayısı ise 193 azaldı. B, yalnızca merkezleme işleminin katkısını ayıran kontrol deneyidir. B ile karşılaştırıldığında C, ilk beşte 65 ek isabet sağladı ve ilk sırada 214 isabet kaybetti.

A ve C değerleri mevcut deney defterindeki sonuçlarla doğrulandı. B aynı özellikler ve eğitim ortalaması kullanılarak ayrıca hesaplandı. Sonuçlar tek eğitim koşusuna aittir. Karşılaştırmanın kapsamı bu veri bölümü ve aşağıda tanımlanan arama kuralıdır.

### Görüntü koduna göre ilk beş başarısı

| Sorgu kodu | Sorgu sayısı | A · OSNet | B · Merkezleme | C · MLP |
|---|---:|---:|---:|---:|
| EN | 587 | %90,12 | %89,27 | %82,96 |
| ES | 722 | %85,04 | %85,60 | %83,38 |
| N | 805 | %69,07 | %69,44 | %79,01 |
| S | 773 | %74,64 | %76,71 | %82,02 |

Genel artışın kaynağı N ve S gruplarıdır. EN ve ES gruplarında C daha az isabet sağladı. Bu ayrım, farklı görüntü koşullarını incelemek için yararlıdır. Veriler tek başına farkın ışık, yön veya bulanıklıktan hangisine bağlı olduğunu göstermiyor.

## 3. Veri kümesi ve veri sözleşmesi

[NiVe1303 v1](https://data.mendeley.com/datasets/42wv2svztx/1), gece çekilmiş 31.735 RGB görüntü ve 1.303 farklı araç içerir. Yayıncı sekiz kameradan ve dört görüş yönünden söz eder. Arşivdeki dört önek, fiziksel kamera numarası veya kesin açı bilgisiyle eş tutulmaz.

| Bölüm | Arşiv içindeki yol | Fotoğraf | Farklı araç | İşlev |
|---|---|---:|---:|---|
| Eğitim | `NiVe1303/train/<id>/*.jpg` | 17.070 | 703 | Eğitim ortalaması ve MLP ağırlıkları |
| Sorgu | `NiVe1303/test/query/<id>/*.jpg` | 2.887 | 600 | Aramayı başlatan örnekler |
| Galeri | `NiVe1303/test/gallery/<id>/*.jpg` | 11.778 | 600 | Aramanın yapıldığı arşiv |

Sorgu ve galerideki 600 araç aynıdır. Eğitimdeki 703 kimlik bunlardan tamamen ayrıdır. Her sorgunun galeride farklı görüntü koduna sahip en az bir doğru karşılığı bulunduğu doğrulandı. Bu ayrım, ağın eğitimde görmediği araçlarda sınanmasını sağlar.

### Dosyaların okunması

- [Toplu indirme bağlantısı](https://data.mendeley.com/public-api/zip/42wv2svztx/download/1) dış arşiv döndürür. İçindeki `NiVe1303/NiVe1303.zip` asıl veri arşividir. Tek başına indirilen iç ZIP de aynı okuyucuyla kullanılabilir.
- Okuyucu yalnızca tabloda belirtilen üç dizindeki JPEG dosyalarını işler. `train_MK_PURE` ve `test_MK_PURE` altındaki parça maskeleri bu deneyde kullanılmaz.
- Örnek yol `NiVe1303/test/query/1062/S_210056_1.jpg` için bölüm `query`, kimlik `1062`, görüntü kodu `S` olur. Fotoğraf anahtarı tam göreli yoldur. Yolun geri kalanından zaman veya konum tahmini yapılmaz.
- Katalogdaki her kayıt `image_key`, `split`, `vehicle_id`, `view_code` ve `row_index` alanlarını içerir. Her özellik satırı tam bir katalog kaydına bağlıdır. Kimlikler ardışık kabul edilmez.
- Okunamayan dosya, bilinmeyen görüntü kodu, yinelenen anahtar veya tutarsız bölüm sayısı ölçümü durdurur. Hata iletisinde ilgili yol ve beklenen değer bulunur.

## 4. Sistem mimarisi

Tek bir Python paketi veri hazırlama, model eğitimi, arama ve değerlendirmeyi paylaşır. Her arşiv görüntüsü için OSNet özellikleri bir kez çıkarılır. Eğitim ve sorgu sırasında sabit modelin çıktıları yeniden kullanılabilir. Demo, deney raporunu üreten sıralama işlevini çağırır.

```mermaid
flowchart TD
    A["NiVe1303 arşivi"] --> B["Katalog ve RGB görüntüler"]
    B --> C["Sabit OSNet"]
    C --> D["512 boyutlu özellik deposu"]
    D --> E["703 eğitim aracı"]
    E --> F["Eğitim ortalaması ve MLP"]
    D --> G["Sorgu ve galeri özellikleri"]
    F --> H["A, B ve C dönüşümleri"]
    G --> H
    H --> I["Kod filtresi ve aday sıralaması"]
    I --> J["İlk 5 aday"]
    J --> K["Gradio karşılaştırması"]
    J --> L["Başarı ölçümü ve hata analizi"]
```

| Bileşen | Teknoloji | Sorumluluk |
|---|---|---|
| Veri okuma | Python, `zipfile`, Pillow | Arşiv içeriği, etiketler, RGB dönüşümü |
| Özellik çıkarma | OpenVINO, özgün ONNX modeli | Görüntüyü sabit uzunlukta vektöre dönüştürme |
| Eğitim | PyTorch | Merkezleme, örnekleme, MLP ve denetimli karşılaştırmalı öğrenme |
| Arama | NumPy | Kesin kosinüs araması, kod filtresi, kimliğe göre gruplama |
| Sonuçlar | CSV, JSON, Matplotlib | Sorgu bazında sıralama, özet metrikler ve karşılaştırma görselleri |
| Etkileşim | Yerel Gradio Blocks | Sorgu seçimi, aday inceleme ve gerçek etiketi gösterme |
| Geliştirme | `pyproject.toml`, uv, pytest | Bağımlılık sürümleri ve otomatik kontroller |

11.778 galeri görüntüsü için tek bir matris-vektör çarpımı yeterlidir. Galeri özellikleri bellekte tutulur. Arama sonucu yaklaşık komşu indeksinin ayarlarına bağlı kalmaz. CPU üzerinde çalışan uygulama, model ve veri dosyaları hazırken çevrimdışı kullanılabilir.

## 5. Görüntüden sayısal temsile

### Sabit model

Sistem, Open Model Zoo'daki [vehicle-reid-0001](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html) kaydının araçlar için eğitilmiş [OSNet-AIN x1.0 ONNX ağırlıklarını](https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/vehicle-reid-0001/osnet_ain_x1_0_vehicle_reid.onnx) kullanır. OSNet, farklı ölçeklerdeki görsel bilgiyi ortak bir vektörde toplar. Eğitim sırasında omurganın tüm ağırlıkları sabittir.

| İşlem | Referans deneydeki karşılığı |
|---|---|
| Görüntüyü açma | Pillow ile RGB, kaynak boyut 256 × 256 |
| Yeniden boyutlandırma | 208 × 208, çift doğrusal enterpolasyon |
| Sayısal biçim | `float32`, piksel aralığı 0–255, RGB sırası |
| Tensör | `[1, 3, 208, 208]`, NCHW, bitişik bellek |
| Çıkarım | OpenVINO CPU, özgün ONNX, FP32 |
| Çıktı | Görüntü başına 512 değer, ardından L2 normalizasyonu |

Özgün ONNX modelinin kanal sırası RGB'dir. OpenVINO belgelerindeki BGR bilgisi dönüştürülmüş modele aittir. Referans işlem hattında ek ImageNet normalizasyonu, 255'e bölme veya merkezden kırpma bulunmaz.

### Üç karşılaştırma yöntemi

Her görüntü için OSNet çıktısı $f$ olsun. $n(v)=v/\max(\lVert v\rVert_2,\varepsilon)$ ifadesi, sıfıra bölünmeye karşı alt sınır içeren L2 normalizasyonudur. Referans kodda bu sınır OSNet çıktısında `1e-8`, PyTorch dönüşümlerinde `1e-12` olarak kullanılır. Sıfır veya sonlu olmayan model çıktıları geçersizdir.

| Yöntem | Dönüşüm | Öğrenilen veya hesaplanan bilgi |
|---|---|---|
| A | $x=n(f)$ | Sabit modelin çıktısı |
| B | $u=n(x-\mu)$ | $\mu$, 17.070 normalize eğitim vektörünün aritmetik ortalaması |
| C | $z=n(h_\theta(u))$ | Aynı $\mu$ ile birlikte öğrenilen ağ parametreleri |

Ortalama yalnız eğitim görüntülerinden, fotoğraf başına eşit ağırlıkla hesaplanır. Sorgu ve galeri tarafında aynı ortalama ve model kullanılır. Her yöntemin sorgusu yalnızca kendi temsil uzayındaki galeriyle karşılaştırılır.

### Eğitilebilir ağ (MLP)

| Katman | Girdi → çıktı | Eğitilebilir parametre |
|---|---|---:|
| `Linear(512, 256, bias=False)` | 512 → 256 | 131.072 |
| `BatchNorm1d(256)` | 256 → 256 | 512 |
| `GELU` | 256 → 256 | 0 |
| `Linear(256, 128, bias=False)` | 256 → 128 | 32.768 |
| L2 normalizasyonu | 128 → 128 | 0 |
| **Toplam** | **512 → 128** | **164.352** |

Ağ, görüntülerin birbirleriyle kıyaslanabilmesi için 128 boyutlu bir temsil üretir. Yeni bir araç, aynı ağdan geçirilerek galeriyle kıyaslanabilir.

## 6. Eğitim algoritması

### Örnekleme

Her güncellemede 703 araç arasından tekrarsız 64 kimlik seçilir. Her kimlik için mevcut görüntü kodları karıştırılır ve kodlar arasında sırayla dönülerek dört kare örneklenir. Böylece bir araç için farklı görüşlerin aynı grupta bulunma olasılığı artar. Dörtten az kod bulunduğunda aynı kod tekrar kullanılabilir. Aynı kod içindeki kareler bağımsız örneklendiğinden bir fotoğraf birden fazla kez seçilebilir.

Bir mini yığında 256 görüntü vardır. Her görüntü için aynı araca ait diğer üç örnek pozitif, kalan 252 örnek negatiftir. Görüntünün kendisi karşılaştırma dışında kalır.

### Denetimli karşılaştırmalı kayıp (SupCon)

Amaç, aynı aracın farklı görüntülerini temsil uzayında birbirine yaklaştırmak ve farklı araçları ayırmaktır. Her birim vektörün diğerleriyle iç çarpımı kosinüs benzerliğini verir. Sıcaklık katsayısı $\tau$ benzerlik farklarının kayba etkisini belirler.

$$
\mathcal{L} =
-\frac{1}{B}\sum_{i=1}^{B}\frac{1}{|P(i)|}
\sum_{p\in P(i)}
\log\frac{\exp(z_i^\top z_p/\tau)}
{\sum_{a\ne i}\exp(z_i^\top z_a/\tau)}
$$

Burada $B=256$ ve $P(i)$, örnek $i$ ile aynı araca ait diğer örneklerin kümesidir. PyTorch uygulamasında $256\times256$ benzerlik matrisinin köşegeni maskelenir. Her satıra `log_softmax` uygulanır ve pozitif hücrelerin negatif ortalaması alınır.

| Eğitim ayarı | Referans değer |
|---|---|
| Optimizasyon | AdamW, öğrenme oranı `0.001`, ağırlık çürümesi `0.001` |
| Sıcaklık | `0.07` |
| Güncelleme sayısı | 10 tur × 30 mini yığın = 300 adım |
| Rastgelelik | NumPy `default_rng(42)`, PyTorch `manual_seed(42)` |
| Model seçimi | Sabit 300. adım, erken durdurma yok |
| Model kaydı | `nive_mlp.pt` içinde `mean` ve `state_dict` |
| Çıkarım | `eval()` ve `no_grad()`, kayıtlı BatchNorm istatistikleri |

Bir tur 30 rastgele mini yığından oluşur. Her turda veri kümesinin tamamının bir kez görüldüğü varsayılmaz. Referans koşuda ortalama eğitim kaybı ilk turda 3,1268 ve son turda 1,8631 olarak ölçüldü. Sıralama başarısı ayrıca değerlendirilir.

### Model seçimi ve doğrulama

Bu koşuda ayrı bir doğrulama kümesi kullanılmadı. Yeni ağ yapıları veya eğitim ayarları karşılaştırılırsa 703 eğitim kimliği içinden araç bazında sabit bir doğrulama grubu ayrılır. Ortalama ve ağırlıklar yalnız kalan kimliklerden öğrenilir. Mevcut test sonuçları görüldüğü için sonraki ayar aramalarında aynı test puanına göre seçim yapmak yanlılığa yol açar.

## 7. Arama ve ölçüm protokolü

### Sıralama

1. Seçilen yöntemin sorgu vektörü ile tüm galeri matrisi çarpılır. Satırlar birim uzunlukta olduğundan sonuç kosinüs benzerliğidir.
2. Sorguyla aynı görüntü kodunu taşıyan **bütün** galeri fotoğrafları elenir. Bu işlem doğru ve yanlış adaylara eşit uygulanır.
3. Her araç kimliği için kalan fotoğraflar arasındaki en yüksek puan ve bu puanı alan fotoğraf tutulur.
4. Araçlar azalan puana göre sıralanır. Eşit puanda küçük sayısal kimlik, aynı araç içindeki eşitlikte ilk galeri satırı seçilir.
5. İlk beş farklı araç kimliği döndürülür. Gerçek sorgu kimliği yalnız sonuç oluşturulduktan sonra ölçüm ve görselleştirmede kullanılır.

Araç $v$ için skor, o aracın uygun fotoğrafları arasındaki maksimum benzerliktir.

$$
s(q,v)=\max_{g\in G_v,\ c(g)\ne c(q)} e(q)^\top e(g)
$$

$G_v$ aracın galeri fotoğraflarını, $c$ görüntü kodunu, $e$ seçilen yöntemin normalize temsilini gösterir. Uygun fotoğrafı kalmayan araç listeye girmez. İncelenen arşivde her kod için 600 aracın tamamında en az bir uygun fotoğraf vardır.

**Örnek.** Uygun fotoğraf puanları araç 7 için 0,91 ve 0,88, araç 12 için 0,89 ise ilk iki aday 7 ve 12 olur. Araç 7'nin ikinci fotoğrafı ayrı bir sıra işgal etmez. 0,91 puanı doğrudan %91 doğruluk anlamına gelmez.

### Metrikler

- **Rank-1** doğru kimliğin ilk sırada olduğu sorguların tüm sorgulara oranıdır.
- **Rank-5** doğru kimliğin ilk beş farklı araç arasında olduğu sorguların tüm sorgulara oranıdır. Beş adaylık arayüzün ana metriğidir.
- **Kod bazında başarı** aynı oranların her sorgu kodu için ayrı hesaplanmasıdır. Genel oran, toplam isabet sayısının 2.887'ye bölünmesiyle bulunur.

Her sorgu eşit ağırlık taşır. Aynı araçtan birden çok sorgu bulunabilir. Daha fazla fotoğrafı olan araçların maksimum puan elde etme fırsatı daha yüksektir. Bu nedenle kimlik bazında gruplama ve filtreleme kuralı raporda her puanla birlikte tanımlanır. Sonuçlar farklı galeri protokolleriyle yayımlanmış skorlarla doğrudan kıyaslanmaz.

## 8. Etkileşimli sunum

Yerel Gradio arayüzü, iki yöntemin aynı sorguya verdiği yanıtı tek ekranda gösterir. A ve C başlangıçta görünür. B, merkezlemenin katkısını incelemek için seçilebilir.

| Ekran alanı | Davranış |
|---|---|
| Sorgu | Veri setinden fotoğraf seçimi, rastgele örnek, sabit örnekler ve görüntü kodu |
| Aday satırları | Her yöntemde beş farklı araç, temsilci fotoğraf, sıra, görüntü kodu ve üç ondalıklı benzerlik |
| Gerçeği göster | Doğru adayın üzerine simge ve metin eklenir. İlk beşte yoksa bu durum belirtilir ve ayrı bir gerçek eşleşme gösterilir. |
| Özet | Yöntemlerin tüm testteki Rank-1 ve Rank-5 değerleri, kod bazında isabetler |
| Haricî fotoğraf | Tek araç içeren kırpılmış bir fotoğrafla serbest arama. Koleksiyonda karşılığı olduğu varsayılmaz. |

Haricî yüklemede görüntü kodu bilinmiyorsa tüm galeri kullanılır. Bu modun sonucu yalnız görsel benzerlik sıralamasıdır. Gerçek etiket, doğru/yanlış işareti ve başarı yüzdesi gösterilmez. Sorgu görüntüsü varsayılan olarak diske kaydedilmez.

### Tekrar gösterilebilir iki örnek

| Sorgunun arşiv içindeki yolu | Hazır OSNet | Merkezleme + MLP |
|---|---|---|
| `NiVe1303/test/query/1062/S_210056_1.jpg` | 1062 ilk beşe girmedi | 1062 birinci sırada |
| `NiVe1303/test/query/1/N_200617.jpg` | 1 ilk beşe girmedi | 1 ilk beşe girmedi |

İlk örnek, benzer görünümlü beyaz otomobiller arasında farklı bir görüşten gelen eşleşmeyi gösterir. İkinci örnek, sistemin benzerlik sıralaması üretse de hata yapabileceğini gösterir. İki örnek de sonuçlar görüldükten sonra sunum için seçilmiştir. Genel performans tüm sorgulardan hesaplanır.

## 9. Yazılım bileşenleri ve dosya düzeni

Aşağıdaki yapı, referans deneyi ve etkileşimli uygulamayı aynı Python paketi içinde birleştiren tasarımdır. Referans deneyde özellik çıkarma, ağ eğitimi, sıralama ve örnek görseller doğrulandı. Gradio ekranı, komut satırı ve modül ayrımı uygulama tasarımını tanımlar.

| Yol | Sorumluluk |
|---|---|
| `configs/nive1303.yaml` | Veri yolları, model kimliği, deney parametreleri ve sıralama kuralı |
| `src/nive/data.py` | Arşiv okuma, görüntü kataloğu ve bölüm kontrolleri |
| `src/nive/encoder.py` | Ortak RGB ön işleme, OSNet çıkarımı, önbellek doğrulaması |
| `src/nive/model.py` | A, B, C dönüşümleri, MLP tanımı, ağırlık yükleme |
| `src/nive/training.py` | Kimlik dengeli örnekleme, SupCon, AdamW ve model kaydı |
| `src/nive/retrieval.py` | Kod filtresi, kosinüs benzerliği ve kimlik başına en iyi sonuç |
| `src/nive/evaluation.py` | Gerçek etiketlere göre puanlama, gruplama ve raporlar |
| `src/nive/cli.py` | Veri, özellik, eğitim ve ölçüm işlemlerinin komut satırı arayüzü |
| `app.py` | Gradio ekranı ve oturum durumu |
| `tests/` | Veri, dönüşüm, örnekleme, arama ve metrik testleri |
| `data/`, `artifacts/`, `runs/` | Sırasıyla yerel veri, model/özellik dosyaları ve koşu çıktıları |

### Arama işlevinin sözleşmesi

`search(query_vector, gallery_index, view_code, k=5)` sıralı bir aday listesi döndürür. Sorgu kimliği bu işlevin parametreleri arasında yer almaz. Galeri indeksi aynı yöntemle üretilmiş vektörleri ve her satırın katalog kaydını taşır. Sorgu ile indeksin yöntem kimliği ve boyutu eşleşmelidir.

| Aday alanı | Tür | Anlamı |
|---|---|---|
| `rank` | Tamsayı | 1'den başlayan sıra |
| `vehicle_id` | Tamsayı | Galerideki anonim kimlik |
| `image_key` | Metin | En yüksek puanlı uygun fotoğrafın göreli yolu |
| `view_code` | Metin | Dönen fotoğrafın görüntü kodu |
| `similarity` | Ondalık sayı | Yuvarlanmamış kosinüs puanı. Yuvarlama yalnız ekranda yapılır. |

### Saklama ve yeniden üretilebilirlik

- **Özellikler.** `train.npz` ve `test.npz` içinde `X` ham OSNet matrisini, `names` aynı sıradaki göreli yolları taşır. Matrisler `[17070, 512]` ve `[14665, 512]` boyutundadır. FP32 ham matrisler toplam yaklaşık 62 MiB yer kaplar.
- **Sıralama.** Referans okuyucu görüntüleri arşivdeki sırayla alıp bölüm ve araç bazında gruplar. Her grup içindeki yollar, eğitim ve test için ayrı başlatılan `default_rng(42)` ile karıştırılır. Gruplardan dönüşümlü olarak birer kare alınır. Eşzamansız çalışan model, her sonucu o görüntünün kayıtlı satır numarasına yazar.
- **Önbellek.** Veri ve ağırlık dosyalarının özetleri, ön işleme ayarları ve sıralı görüntü anahtarları özellik dosyalarıyla birlikte saklanır. Bunlardan biri değişirse etkilenen özellikler yeniden hesaplanır. MLP ağırlıkları değiştiğinde yalnız C galeri temsilleri yenilenir.
- **Koşu çıktıları.** Her deney dizini yapılandırma, bağımlılık sürümleri, `loss.csv`, `metrics.json`, `predictions.csv` ve örnek görselleri içerir. Tahmin kayıtları sorgu anahtarını, yöntem adını ve sıralı aday alanlarını saklar. Gerçek etiketler yalnız değerlendirme katmanında eklenir.
- **Çalışma ortamı.** Ölçüm ortamı Python 3.12.16, PyTorch 2.8.0 CPU, OpenVINO 2026.5.1, NumPy 2.3.5 ve Pillow 13.0.0 kullandı. Bağımlılık kilidi ve rastgelelik tohumu deney kaydının parçasıdır. Kod deposunda ham veri ve büyük türetilmiş dosyalar tutulmaz.

| Dosya | Doğrulanmış bütünlük özeti |
|---|---|
| İç `NiVe1303.zip` · SHA-256 | `98b98075cff50055a7577d64633eeb6f21678deba12e79d6bf198c73a507c954` |
| Özgün ONNX · SHA-384 | `0515ce72f653c39780d5b87dfed7255d396dd2b1e8b6e91fbaacdfad1da189166343157273c02f3b0fede3050ef7abb7` |

## 10. Doğruluk ve hata davranışı

| Durum | Beklenen davranış |
|---|---|
| Eğitim ve testte ortak kimlik | Hangi kimliklerin çakıştığı gösterilir ve deney geçersiz sayılır. |
| Farklı kodlu doğru eşleşme yok | Veri kontrolü kapsama sorununu raporlar. Sorgu sessizce paydadan çıkarılmaz. |
| Yanlış kanal sırası veya uyumsuz önbellek | Girdi biçimi ve önbellek bilgisi doğrulanmadan ölçüm başlamaz. |
| Geçersiz vektör ya da yanlış boyut | Sıralama durur. İlgili görüntü ve yöntem belirtilir. |
| Aynı aracın birden çok yüksek puanlı fotoğrafı | Listede tek aday ve en yüksek puanlı uygun fotoğraf kalır. |
| Kimlik veya görüntü kodu filtresi | Sorgu etiketi değişse de adaylar değişmez. Elenen kod hiçbir sonuçta görünmez. |
| Beşten az uygun kimlik | Mevcut adaylar döner ve sayı belirtilir. Eksik sıra başka fotoğrafla doldurulmaz. |
| Yeniden yüklenen model | Aynı veri ve ortamda kayıt öncesi ve sonrası vektörler sayısal tolerans içinde eşleşir. |
| Arayüz ve rapor karşılaştırması | Aynı sorgu, yöntem ve filtre için aday kimlikleri, sıraları ve temsilci fotoğraflar aynıdır. |

Projenin bilimsel çıktısı, başarı ve hata örnekleriyle desteklenen karşılaştırmadır. Özellikle aynı marka, model ve renge sahip araçlardaki kesin başarı veya gündüz performansı bu ölçümlerden çıkarılamaz.

## Kaynaklar

1. Ruozheng Li (2026). [NiVe1303, sürüm 1](https://doi.org/10.17632/42wv2svztx.1). Mendeley Data, CC BY 4.0. Veri ayrımı ve gece görüntüleri.
2. Open Model Zoo. [vehicle-reid-0001 model kartı](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html) ve [ONNX dosyası için özgün kayıt](https://github.com/openvinotoolkit/open_model_zoo/blob/master/models/public/vehicle-reid-0001/model.yml). Girdi, çıktı ve ağırlık bilgileri.
3. Zhou ve diğerleri (2019). [Omni-Scale Feature Learning for Person Re-Identification](https://arxiv.org/abs/1905.00953). OSNet mimarisinin temeli.
4. Khosla ve diğerleri (2020). [Supervised Contrastive Learning](https://arxiv.org/abs/2004.11362). Birden fazla pozitif örnekle denetimli karşılaştırmalı öğrenme.
5. Yerel deney kaydı, `NiVe1303_Arac_Eslestirme.ipynb`. A ve C yöntemlerinin yapılandırması ve örnek sorguları. B kontrolü aynı önbellek ve kayıtlı eğitim ortalamasından hesaplandı.
