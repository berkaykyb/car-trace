# Car Trace • Teknik değerlendirme ve deney tasarımı

**İnceleme tabanı** [NiVe1303 teknik tasarımı v1.0](NiVe1303_Teknik_Tasarim.md) · **Nitelik** Bağımsız mühendislik önerisi · **Tarih** 21 Aralık 2026

Bu metin karar gerekçelerini ve önerilen mimariyi açıklar. Onaylanan değişiklikler ileride karar kayıtlarına girer. Görevler, sahipler, engeller ve ilerleme yalnız [proje yol haritasında](PROJECT_ROADMAP.md), kalıcı çalışma kuralları [AGENTS.md](AGENTS.md) içindedir. Talepteki `Car_Trace_Teknik_Tasarim.md` adı ile çalışma alanındaki fiziksel dosya adı farklıdır. İnceleme yukarıdaki bağlantının gösterdiği belgeyi esas alır.

## 1. Mühendislik kararı

**İki kişilik ders projesi için yapılabilir.** En iyi yatırım, sabit bir araç kodlayıcısından çıkarılan özellikler üzerinde küçük bir ağı eğitmek ve aynı sorgularda neyin kazanılıp kaybedildiğini ölçmek. Tek bir RGB kırpımından, farklı görüntü kodları arasından beş **farklı araç** bulmak ürün hedefi. Karar destek ekranında yanlış aracı ilk sıraya taşımanın bedeli de var. Bu nedenle Rank-5 birincil, Rank-1 zorunlu eşlik eden ölçüt olmalı.

| Karar | Öneri ve gerekçe | Hangi kanıt kararı değiştirir? |
|---|---|---|
| Omurga | Özgün araç ONNX dosyası, sabit OSNet-AIN, OpenVINO CPU. Önbellek sıcaklık ve ağ karşılaştırmalarını ucuzlatır. | Model girdisi doğrulanamazsa ölçüm durur. İkinci yürütücü ancak uyumluluk sorunu ya da sayısal denetim için eklenir. |
| Öğrenme | A, B ve C korunur. B, merkezlemenin düşük maliyetli kontrolüdür. C için doğrusal 128 boyutlu kontrol ve merkezlemesiz MLP eklenir. | Ders rubriği görüntüden uçtan uca öğrenme gerektiriyorsa kapsam kararı yeniden açılır. Dondurulmuş ONNX üzerinden geri yayılım beklenmez. |
| Deney | Referans tarifi, model seçimi ve kilitli son ölçüm ayrı tutulur. | Eski defter ve manifest bulunursa bilinmeyen uygulama ayrıntıları karşılaştırılır. Sonuçlara bakıp tarifi düzeltmek geçerli doğrulama sağlamaz. |
| Ürün | NumPy ile kesin arama, tek sıralama kodu, yerel Gradio. A ve C başlangıçta, B seçilebilir. | Haricî yüklemede dosya yaşam döngüsü doğrulanamazsa yalnız katalog demosu güvenle açılır. |
| Bilimsel iddia | Katkı, gece verisinde öğrenilmiş sıkıştırmanın etkisini güçlü kontrollere karşı ölçmek ve hata dağılımını açığa çıkarmak. | Daha yüksek tek bir oran, yeni mimari veya alanlar arası genelleme iddiasına yetmez. |

**Kanıt sınırı.** Tasarımın 1–10. bölümleri, tabloları ve kaynakçası incelendi. İnceleme anında yalnız bu belge vardı. Defter, bağımlılık kilidi, arşiv, ağırlıklar, kayıtlı ortalama, tahminler ve koşu kayıtları mevcut değildi. Yayıncı beyanını, model kaydını ve tablolardaki aritmetiği denetlemek mümkün. Görüntü içeriği, arşiv özet değeri, model kalitesi ve hız ancak sonraki gerçek çalıştırmalarda doğrulanabilir. Aşağıdaki sayılar ya kaynağı belirtilmiş referanslardır ya da açık boyut hesaplarıdır.

## 2. Referans sonuçlarının denetimi

[Tasarım §2 ve §6](NiVe1303_Teknik_Tasarim.md) tek koşu bildiriyor. Payda 2.887. Sayımlardan tekrar hesaplanan yüzdeler belge ile tutarlı.

| Yöntem | Rank-1 isabeti | Rank-5 isabeti | İlk sırayı kaçırıp 2–5 arasına giren |
|---|---:|---:|---:|
| A · OSNet | 1.701 (%58,92) | 2.276 (%78,84) | 575 |
| B · merkezleme | 1.722 (%59,65) | 2.294 (%79,46) | 572 |
| C · MLP | 1.508 (%52,23) | 2.359 (%81,71) | 851 |

- B−A farkı ilk sırada +21, ilk beşte +18. Bu kadar ucuz bir kontrolü atlamak öğrenmenin payını olduğundan büyük gösterebilir.
- C−A farkı ilk sırada −193, ilk beşte +83. C−B farkı sırasıyla **−214 (−7,41 yüzde puan)** ve **+65 (+2,25 yüzde puan)**. B ile C karşılaştırması katmanları, boyutu ve eğitimi birlikte değiştiriyor.
- Bunlar net farklar. C'nin B'nin kaç hatasını düzelttiği ve kaç doğruyu bozduğu ayrı ayrı bilinmiyor. Bunun için eşleşmiş sorgu çıktıları gerekir. Örneğin +65 sonucu tek başına 65 düzeltme anlamı taşımaz.
- Kod yüzdeleri ve örnek sayılarıyla tutarlı tam sayı isabetler aşağıda. Yuvarlanmış yüzdelerden çıkarılan bu değerler yalnız aritmetik denetim içindir.

| Sorgu kodu | n | A ilk 5 | B ilk 5 | C ilk 5 | C−B |
|---|---:|---:|---:|---:|---:|
| EN | 587 | 529 | 524 | 487 | −37 |
| ES | 722 | 614 | 618 | 602 | −16 |
| N | 805 | 556 | 559 | 636 | +77 |
| S | 773 | 577 | 593 | 634 | +41 |
| Toplam | 2.887 | 2.276 | 2.294 | 2.359 | +65 |

N ve S'deki toplam +118, EN ve ES'deki −53'ü örtüyor. Örnek bileşimi değişirse avantaj küçülebilir. Kodların fiziksel anlamı doğrulanmadan aydınlatma ya da ön/arka açı hakkında nedensel sonuç kurulamaz. Bildirilen kayıp düşüşü (3,1268 → 1,8631) optimizasyonla uyumlu. Tek başına yeni kimliklerde öğrenme kanıtı sağlamaz. İki örnek sorgu sunum için seçilmiş. Hiçbir sayı, sıra veya örnek sonucu yazılımda beklenen çıktı olarak sabitlenmemeli.

## 3. Veri, etiket ve protokol

[Ruozheng Li, NiVe1303 v1, Mendeley Data](https://data.mendeley.com/datasets/42wv2svztx/1) gece yol kameralarından 31.735 RGB kare, 1.303 araç, sekiz kamera ve dört yön bildiriyor. 256 × 256 görüntülerde parlama, hareket bulanıklığı ve bölgesel karanlık bekleniyor. Araç kimliği, kamera ve zaman etiketi tanımlanmış. Parça maskelerinin 1.000 örneği elle, kalanı modelle işaretli. Maske yolunu ilk deney dışında bırakmak doğru. Ek etiket gürültüsü ve farklı girdi maliyeti doğurur.

| Alt küme | Yayıncıdaki sayı | Yerelde sınanacak koşul |
|---|---:|---|
| train | 17.070 kare / 703 kimlik | Test ile kesişim boş. Eğitim içi geliştirme ayrımı kimlik seviyesinde. |
| test/query | 2.887 kare | Her sorguda filtre sonrası en az bir doğru galeri görüntüsü. |
| test/gallery | 11.778 kare | Testte toplam 600 kimlik. Query ve gallery kimlik kümelerinin eşitliği ve her kod için 600 uygun kimlik ayrıca sınanır. |

**Yayıncı ile yerel sözleşmenin sınırı.** Kart, DukeMTMC4ReID düzenine atıf yapıyor. Projedeki tüm aynı kodlu fotoğrafları eleme ve kimlik başına maksimum kuralı ayrıca tanımlanmış. Örneğin [Torchreid değerlendirme kodu](https://github.com/KaiyangZhou/deep-person-reid/blob/master/torchreid/metrics/rank.py) Market1501 yolunda sorguyla hem kimliği hem kamerası aynı kayıtları çıkarır ve fotoğraf sıralar. Bu kod doğrudan takılırsa başka bir soru ölçülür. Çalışmanın adı raporda **NiVe1303 v1, aynı kod hariç, kimlik başına maksimum, kapalı küme** olarak geçmeli. Dört önek fiziksel kamera kimliği kabul edilmez. Kamera ayrıklığı iddiası için ayrıca kanıt gerekir.

### Veri kabulü ve EDA

1. DOI, sürüm, indirme kaynağı, boyut ve iç ZIP SHA-256 değerini kaydet. Tasarım §9'daki değer yerel referanstır. Doğrudan iç ZIP ile toplu ZIP içindeki `NiVe1303/NiVe1303.zip` aynı mantıksal kataloğu vermeli. Uyuşmazlıkta otomatik olarak yeni özeti kabul etme.
2. [Python zipfile](https://docs.python.org/3.12/library/zipfile.html) üzerinden izinli üç yolun JPEG üyelerini akışla oku. Mutlak yol, üst dizin, yinelenen normalize yol, beklenmeyen iç arşiv, şüpheli boyut/üye sayısı, CRC ve decode hatalarını reddet. Sınırsız açma yapma. Maske dizinlerini bilerek hariç tut. Kaynak sınırlarını gerçek arşiv kataloğu ve pilotla yapılandır.
3. Katalog alanları `image_key, split, vehicle_id, view_code, row_index`. Göreli POSIX yolu anahtar, kimlik sayısal ve seyrek olabilir. Baştaki sıfırlardan kaynaklanan kimlik birleşmesini denetle. Öneki ilk alt çizgiden tam ayır. `EN` ile `N` birleşmesin. Yön, zaman veya kimliği piksel dışı model özelliği olarak geçirme.
4. Bölüm, kimlik, kod ve kimlik × kod dağılımlarını, kodu az araçları, aynı fotoğrafın örneklenme olasılığını ve filtre sonrası galeri büyüklüklerini raporla. Dosya ve çözülmüş piksel özetleriyle birebir kopyaları, algısal özet ve gözden geçirmeyle olası yakın kopyaları incele. Özellikle train–test, fit–val, query–gallery ve farklı etiketli aynı içerikleri ayır. Şüpheli çift otomatik silinmez. Etiket çelişkisi çözülmeden resmî ölçüm yapılmaz.
5. Karanlık piksel oranı, doygunluk ve keskinlik göstergelerini geliştirme görüntülerinde kod bazında incele. Bunlar gürültülü vekil ölçülerdir. Eşikleri eğitim tarafında sabitle. Test üzerinde seçim öncesi yalnız yapısal ve bütünlük kontrolleri yap. İçerik analizi ve görsel seçimi son ölçümden sonra gelir.
6. Yayıncı plaka ve yüzlerin ayırt edilemediğini bildiriyor. Tüm pikseller modele girdiğinden plaka, arka plan veya zaman dizisi ipucu kullanımı dışlanamaz. Haricî fotoğraflarda aynı gizlilik varsayımı kurulamaz. Paylaşılabilir örneklerin hassas alanlarını yayından önce ayrıca denetle.

### Literatürün karara etkisi

- [OSNet, Zhou vd.](https://arxiv.org/abs/1905.00953) farklı ölçeklerin birleştirilmesini, [OSNet-AIN çalışması](https://arxiv.org/abs/1910.06827) alanlar arası temsillerde normalizasyonu inceler. İkisi de kişi ReID kökenli. Araca özel ağırlık için kanıt [Open Model Zoo araç modeli](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html). Karttaki VeRi-776 skorunu NiVe hedefi yapmak hatalı olur. Ön eğitim verisinin tam kapsamı belgelenmedikçe örtüşmenin kesin olarak dışlandığı söylenemez.
- [Li vd., CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Day-Night_Cross-domain_Vehicle_Re-identification_CVPR_2024_paper.pdf) ve [DN-ReID kodu](https://github.com/chenjingong/DN-ReID) gece parlamasını ve gündüz–gece geçişini çalışıyor. Burada yalnız gece RGB verisi var. DN yaklaşımı ikinci alan deneyi için yararlı, ilk protokol için gereksiz bir veri ve eğitim yükü.
- [Transformer-based vehicle re-identification with view information, 2025](https://www.nature.com/articles/s41598-025-24392-y) bakış bilgisini yerel özelliklerle kullanıyor. Bu proje için önce kod kırılımlarını ölçmek daha savunulabilir. Doğrulanmamış önekleri açı etiketi yaparak ağa vermek dağılım kısayolu oluşturabilir.
- [Ben Mabrouk vd., 2026 ön baskısı](https://arxiv.org/abs/2606.01981) benzer marka, model ve renkte araçların ayrımlar arasında bulunması ile genelleme sorununu tartışıyor. Bunu NiVe'de kanıtlanmış bir sızıntı olarak yorumlamıyoruz. Kimlik ayrıklığının marka/model ayrıklığını sağlamadığını raporlamak ve elle incelenmiş zor negatifleri göstermek için gerekçe sunuyor.

## 4. Önerilen teknoloji seti ve mimari

| Katman | Tercih | Alternatif ve karar gerekçesi |
|---|---|---|
| Çalışma ortamı | CPython 3.12, `uv`, `pyproject.toml`, `uv.lock` | Öğrenciler için aynı dilde deney ve demo. pip + elle sabitlenen liste platforma özel CPU kaynaklarını izlemeyi zorlaştırır. Conda veya Docker ancak yerel sistem bağımlılığı sorun olursa değerlendirilir. |
| Veri | `pathlib`, `zipfile`, Pillow, NumPy, standart CSV/JSON | OpenCV video için güçlü, burada ikinci renk ve yeniden boyutlandırma yolu parite riskini artırır. Pandas ve veritabanı bu ölçekte zorunlu değil. |
| Çıkarım | OpenVINO CPU + özgün ONNX | ONNX Runtime alternatif doğrulayıcı. İkinci motoru sürekli taşımak sayısal ve dağıtım matrisi maliyeti getirir. Açık ağırlıklarla PyTorch omurga ancak fine-tuning ayrı deney olursa anlamlı. |
| Öğrenme | PyTorch CPU, kendi sampler, MLP ve SupCon uygulamamız | TensorFlow'a geçiş ölçüm avantajı getirmiyor. Hazır ReID çerçevelerinin kamera ve galeri varsayımlarını uyarlamanın maliyeti küçük eğitim döngüsünden yüksek. |
| Arama | NumPy FP32 kesin iç çarpım, gruplanmış maksimum | FAISS Flat ikinci bir kesin motor olabilir. Yaklaşık indeks filtre sonrası gerçek ilk beşi kaçırabilir. Ölçülmüş darboğaz çıkmadan ekleme. |
| Arayüz | Yerel Gradio Blocks, salt okunur galeri | Streamlit de uygun. Blocks sorgu, iki panel ve gerçeği açma olaylarını doğrudan bağlar. FastAPI + ayrı istemci dağıtım ve güvenlik yükü getirir. |
| Deney ve kalite | YAML + güvenli yükleme + tipli doğrulama, argparse, logging, Matplotlib, pytest, Ruff, mypy, GitHub Actions | İki öğrenci için izlenebilir dosyalar yeterli. Dağıtık eğitim, MLflow sunucusu, bulut depolama ve kuyruk hizmeti çekirdek kapsamın dışında. |

**Sürüm kararı.** Önce referansın sürüm kümesini izole bir çözümleme adayı olarak değerlendir. [Python 3.12.16](https://www.python.org/downloads/release/python-31216/) kaynak dağıtımı sunuyor. Windows kurucusu varsayma. [uv yönetimli Python](https://docs.astral.sh/uv/guides/install-python/) için yama sürümü bulunabilirliğini sınamak gerekir. [PyTorch 2.8.0](https://pypi.org/project/torch/2.8.0/), [OpenVINO 2026.5.1](https://pypi.org/project/openvino/2026.5.1/), [NumPy 2.3.5](https://pypi.org/project/numpy/2.3.5/) ve [Pillow 13.0.0](https://pypi.org/project/pillow/13.0.0/) yayın kayıtları mevcut. Bu, birlikte kurulum testi sayılmaz. [CPU paketi kaynağını](https://docs.astral.sh/uv/guides/integration/pytorch/) yalnız ilgili paket ve platforma bağla. GUI ve geliştirme bağımlılıklarını ayır. [Kilit denetimi](https://docs.astral.sh/uv/concepts/projects/sync/) ile temiz Windows ve Linux x86-64 kurulumu, bağımlılık güvenlik incelemesi, gerçek ONNX duman testi ve ileri/geri geçiş sonrası sürümleri kabul et. Sapma varsa sürüm farkını raporla. Kaynağı bilinen güvenlik sorunu olan sürümü sırf eşleşme için dağıtma.

### Katmanlar ve veri akışı

```mermaid
flowchart TD
    D["Sürümlü ZIP"] --> V["Katalog ve bütünlük"]
    V --> P["Fit ve doğrulama kimlikleri"]
    V --> I["JPEG → RGB → tensör"]
    O["Doğrulanmış ONNX"] --> E["Sabit OSNet-AIN"]
    I --> E
    E --> X["Ham X ve sıralı anahtarlar"]
    P --> T["Yalnız fit ile ortalama ve MLP"]
    X --> T
    T --> H["A / B / C dönüşümleri"]
    X --> H
    H --> G["Yönteme bağlı galeri indeksi"]
    H --> Q["Sorgu vektörü ve kodu"]
    G --> S["Ortak kesin sıralama"]
    Q --> S
    S --> R["Sıralı kimlikler ve temsilciler"]
    R --> M["Değerlendirme"]
    Y["Gerçek sorgu etiketi"] --> M
    M --> B["Koşu özeti ve grafikler"]
    R --> U["Yerel demo"]
    B --> U
```

Şema ortak akışı gösterir. Geliştirme sırasında galeri ve sorgu yalnız validation içinden gelir. Son ölçümde T, kilitli reçeteyle tüm train üzerinde yeniden hesaplanır. Test özellikleri öğrenme API'sine girmez. Haricî resim yalnız sorgu yolundan aynı I, E ve H işlemlerini kullanır. Sıralamadan sonra demo isteğe bağlı olarak etiketi açar.

| Önerilen yol | Sorumluluk ve sınır |
|---|---|
| `configs/nive1303.yaml`, `configs/experiments/*.yaml`, `src/nive/config.py` | Veri sürümü, çözümlenmiş bağıl yollar, cihaz, seed, model, filtre ve çalışma modu. Varsayılan → seçilmiş deney → izinli CLI seçenekleri. Bilinmeyen anahtar ve geçersiz aralık hata. Makineye özel yol ve sırlar yayımlanmaz. |
| `src/nive/data.py`, `splits.py` | Salt okunur katalog, eğitim ve doğrulama manifestleri. `row_index` hangi matrise ait olduğu ile birlikte anlamlıdır. |
| `src/nive/encoder.py`, `cache.py` | Tek ön işleme ve çıkarım yolu. İkinci modül içerik doğrulaması ve atomik yazmayı üstlenir. Ağ mimarisini bilmez. |
| `src/nive/transforms.py`, `model.py` | Vektör normalizasyonu, fit ortalaması ve A/B/C dönüşümleri ilk dosyada, eğitilebilir başlıklar ikincide. Bu sınır kontrol modelleri ve öğrenme kodunun paralel geliştirilmesini sağlar. |
| `src/nive/training.py`, `checkpoint.py` | Örnekleme, kayıp ve optimizasyon ile güvenli saklama. Sampler ve kayıp bağımsız test edilir. Büyürse ayrı dosyalara taşınır. |
| `src/nive/retrieval.py`, `evaluation.py`, `reporting.py` | Etiketsiz arama, eşleşme ve metrikler, kayıtlı sonuçlardan çizimler. Değerlendirme eğitim başlatamaz. |
| `src/nive/runs.py`, `cli.py`, `app.py` | Koşu kimliği ve dosya yaşam döngüsü, komut yönlendirme, Gradio oturumları. CLI ve UI aynı fonksiyonları çağırır. |
| `tests/{unit,integration,e2e}/`, `tests/fixtures/` | Sentetik verilerle hızlı kontroller. Gerçek veri yalnız açıkça etkinleştirilen yerel kabul testinde. |
| `data/`, `artifacts/`, `runs/` | Yerel ham veri, yeniden üretilebilir model/özellikler ve değişmez koşu dizinleri. Git dışında. |
| `docs/decisions/`, `docs/protocol/`, `reports/`, `.github/` | Karar gerekçeleri, kilitli deney tanımı, paylaşılabilir özetler, kontrol iş akışı ve PR şablonu. |

`nive` paket adını korumak tasarımla uyumlu. Car Trace uygulama adı olarak kalır. Deney çekirdeği arayüzü içe aktarmaz. Veri yapıları için küçük tipli kayıtlar ve saf fonksiyonlar yeterli. Cihaz ve dosya erişimi sınırlarında bağımlılık parametreyle verilir. Uygulama geneline yayılan sınıf hiyerarşisi veya servis katmanı gerekmiyor.

### Özellik sözleşmesi ve önbellek

[Model kartı](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html) özgün model için RGB, dönüştürülmüş sürüm için BGR, girişte `[1,3,208,208]` ve çıkışta `[1,512]` tanımlar. [Yayımlanan model kaydındaki](https://github.com/openvinotoolkit/open_model_zoo/blob/master/models/public/vehicle-reid-0001/model.yml) 8.836.743 baytlık ONNX dosyasının SHA-384 değeri tasarım §9 ile aynı. Bu karşılaştırma dosyanın bizzat indirildiği anlamına gelmez. [Open Model Zoo bakım modunda](https://github.com/openvinotoolkit/open_model_zoo). URL, lisans metni, hash ve sürümü kaydet. Farklı bir ağı sessizce kullanma.

- Referans yolu Pillow RGB → bilinear 208 × 208 → kesintisiz FP32 NCHW, 0–255. Ek kırpma, /255 veya ImageNet normalizasyonu yok. Kart renk ve biçimi doğrular. Ölçek için ONNX giriş operatörlerini ve varsa defterden sabit bir giriş/çıktı çiftini denetle. Renk desenli sentetik görüntüyle kanal, değer ve eksenleri sına. Çıkışın 512 elemanlı olması tek başına doğrulama sağlamaz.
- [OpenVINO CPU belgesi](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/cpu-device.html) uygun donanımda varsayılan performans modunun daha düşük hassasiyet seçebildiğini açıklıyor. CPU ve `f32` çıkarım tercihini açıkça ayarla. Derlenen modelin bildirdiği tercih, sürüm ve CPU özelliklerini kaydet. Hassasiyeti yalnız giriş türünden çıkarma.
- Referans satır sırasını koru. ZIP sırası, bölüm ve sayısal araç grupları, train/test için ayrı `default_rng(42)`, grup içi karıştırma ve dönüşümlü çekme. Grup dolaşım sırası ile query/gallery birleşimi belgede yeterince kesin değil. Özgün `names` yoksa belirlenen sıralamayı sürümle, birebir yeniden üretim iddiasını sınırlı tut. Asenkron sonuçları anahtarla eşleşen ayrılmış satıra kopyala. Her satır tam bir kez yazılır.
- `train.npz` ve `test.npz` içindeki `X` **L2 öncesi** FP32, `names` aynı sıradaki Unicode anahtar dizisi. Beklenen matrisler `[17070,512]` ve `[14665,512]`. Testte bölümleri isim veya katalogla ayır. Ofset tahmin etme. [NumPy yükleme](https://numpy.org/doc/stable/reference/generated/numpy.load.html) sırasında `allow_pickle=False` kullan.
- Ham önbellek anahtarı iç ZIP, model, önişleme sürümü, sayısal çalışma profili, çıkarıcı kod sürümü ve sıralı anahtarların özetini içerir. Dosya boyutu, içerik özeti, tür, şekil, sonluluk, norm ve satır eşleştirmesini tekrar doğrula. Geçici dosyadan aynı dosya sisteminde atomik değiştir, manifesti en son yayımla. Tek yazıcı, tamamlanmış dosyalar için çok okuyucu. Kesintide yarım sonucu reddet.
- Galeri anahtarı ayrıca bölüm, galeri anahtar sırası, yöntem, dönüşüm sürümü ve boyuta bağlanır. B ve C için ortalama özeti, C için checkpoint özeti de gerekir. Ortalama değişirse B ve C, MLP değişirse yalnız C, piksel işlemi değişirse tüm ilgili türevler geçersizdir. Yeni filtre sıralama sonuçlarını geçersiz kılar. Filtrelenmemiş temel matrisi yeniden çıkarmak gerekmez.

### Koşu ve hata sözleşmesi

`runs/<run_id>/` tek yazarlı ve sürümlüdür. `manifest.json` içinde Git SHA, temiz çalışma ağacı bilgisi, komut, platform, Python, kilit özeti, backend, iş parçacıkları, seed'ler, veri/model/split/cache kimlikleri, yöntem ve protokol yer alır. `config.yaml` etkin ayarları taşır. Eğitimde `loss.csv` ve doğrulama eğrileri, ölçümde `predictions.csv`, `ranks.csv` ve `metrics.json`, analizde `figures/` üretilir. Yöntem, seed, run ve sorgu anahtarıyla birleştir. Önce tamamlık ve dosya özetlerini denetle, sonra başarı işareti yaz. Eksik dosyalardan tablo üretme.

Çıkarım kaydı `mean` ve `state_dict` yanında BatchNorm tamponları, mimari kimliği, dönüşüm ve kaynak özetleri ile gelir. Eğitimi sürdürmek için ayrı kayıtta AdamW durumu, tamamlanan adım, NumPy üreteci ve PyTorch RNG saklanır. Kaldığı yerden devam ile kesintisiz koşuyu aynı ortamda karşılaştır. [PyTorch serileştirme kılavuzu](https://docs.pytorch.org/docs/2.8/notes/serialization.html) doğrultusunda yalnız güvenilir kaynaktan, beklenen şema/özet/boyutla, CPU'ya ve `weights_only=True` ile yükle. Bu seçenek tek başına güvenlik garantisi vermez.

Hata kaydı aşama, run, güvenli göreli anahtar, beklenen/görülen değer ve düzeltme önerisini taşır. Başarısız CLI sıfır dışı çıkış verir. Hatalı giriş UI'da oturuma özel mesaj üretir. Bütünlük hatası ölçümü durdurur. Geçici I/O kesintisi için sınırlı yeniden deneme uygundur. Bozuk dosyayı sıfır vektörle değiştirmek sonucu bozar.

## 5. Öğrenme ve bilimsel protokol

### Model denetimi

$n(v)=v/\max(\lVert v\rVert_2,\varepsilon)$. Uygulamada normalizasyondan önce sonluluğu ve sıfıra yakın normu denetle, sonrasında birim normu doğrula. OSNet için referans alt sınır $10^{-8}$, sonraki PyTorch dönüşümleri için $10^{-12}$. Hata durumunda görüntü ve dönüşümü belirt.

| Yöntem | Hesap | Öğrenilen bilgi |
|---|---|---|
| A | $x=n(f)$ | Hazır ve dondurulmuş araç OSNet-AIN. Öğrenci tarafından eğitilen parametre yok. |
| B | $u=n(x-\mu)$ | $\mu$ yalnız fit içindeki **normalize** vektörlerin görüntü ağırlıklı ortalaması. Sınıf ortalaması kullanılmaz. |
| C | $z=n(h_\theta(u))$ | Öğrencilerin kurup eğiteceği projeksiyon başlığı, BatchNorm istatistikleri ve B ile aynı ortalama. |

C içinde bias'sız Linear 512→256, BatchNorm1d(256), GELU, bias'sız Linear 256→128 ve L2 var. $512\times256+2\times256+256\times128=164\,352$ eğitilebilir parametre. Hareketli ortalama ve varyans tamponları bu sayıya girmez. Eğitimde `train()`, doğrulama ve çıkarımda `eval()` ile gradyan kapalı. Doğrulama bitince eğitim kipine dön. BatchNorm'u test üzerinde güncellemek etiket olmadan da sızıntıdır.

**Örnekleme.** Referansta her adım 64 farklı kimlik × 4 kare. Kodları kimlik içinde karıştırıp dönüşümlü kullan. Aynı koddaki bağımsız çekim aynı kareyi tekrarlayabilir. 3 pozitif **konum** her zaman üç farklı fotoğraf sağlamaz. Diğer 252 konum negatif. Sınıf ağırlığı dengelenirken karelerin maruz kalma sıklığı değişir. Tekrarlı anahtar ve farklı kodlu pozitif oranını ölç. İyileştirme deneyinde aynı kod havuzu tükenene kadar tekrarsız çek, zorunlu tekrarı ayrıca say. Referans davranışını sessizce değiştirme.

**Kayıp.** [Khosla vd., SupCon](https://arxiv.org/abs/2004.11362) birden fazla pozitifi kullanmaya uygun. $P(i)$ aynı kimlikli diğer konumlar, $s_{ij}=z_i^\top z_j/\tau$ olsun.

$$
L=\frac{1}{B}\sum_i\left[\log\sum_{a\ne i}\exp(s_{ia})-\frac{1}{|P(i)|}\sum_{p\in P(i)}s_{ip}\right]
$$

Bu ifade tasarımdaki pozitif başına log olasılık ortalamasına eşdeğer. Köşegeni paydadan önce maskele. Kararlı `logsumexp` veya `log_softmax` kullan. Pozitifleri indeksle seçmek `0 × -inf` kaynaklı NaN'ı önler. Pozitifsiz satır bu örnekleyicide yapı hatasıdır. Eşit logitlerde beklenen kayıp $\log(B-1)$, test için iyi bir analitik kontrol. [SupContrast kodundaki](https://github.com/HobbitLong/SupContrast/blob/master/losses.py) `temperature/base_temperature` çarpanı farklı sıcaklıklarda gradyan ölçeğini değiştirir. Bu projede yukarıdaki formülü koru.

**Optimizasyon.** [AdamW](https://arxiv.org/abs/1711.05101) ile ağırlık çürümesini adaptif gradyandan ayırmak küçük projeksiyon için makul bir başlangıç. Referans LR 0,001, weight decay 0,001, $\tau=0{,}07$, seed 42, 30 adımlık 10 kayıt aralığı, son adım 300. Toplam 76.800 çekim tekrarlıdır. Her aralık tam veri geçişi sayılmaz. [PyTorch varsayılanları](https://docs.pytorch.org/docs/2.8/generated/torch.optim.AdamW.html) dahil betalar, epsilon, BatchNorm parametrelerine decay uygulanıp uygulanmadığı ve matris türlerini açıkça kaydet. Özgün gruplar bilinmiyorsa tüm eğitilebilir parametreler tek grup önerisi bir varsayımdır. İlk karşılaştırmada scheduler ve erken durdurma yok.

| Alternatif | Öğrenme sorusu ve maliyet | Karar |
|---|---|---|
| Batch-hard triplet | [Hermans vd.](https://arxiv.org/abs/1703.07737) en güç pozitif ve negatif üzerinden sıralamayı hedefler. Yanlış etiket ve aykırılara hassas, margin seçimi gerekir. | SupCon sonrası, hatalı pozitifler incelenirse ayrı uzantı. |
| Kimlik cross-entropy veya angular margin | Fit kimlikleri için sınıflandırma kolay izlenir. Görülmeyen kimlikte sınıf çıktısı kullanılamaz, embedding kalitesi ayrıca ölçülür. | Aynı sorgu protokolünde ileride kayıp kontrolü olabilir. |
| PCA-128 | Fit verisinden etiketsiz sıkıştırma. Varyans koruma kimlik ayrımını garanti etmez. | İkincil sıkıştırma kontrolü. Çekirdek planda aynı kayıpla doğrusal başlık daha doğrudan karşılaştırma sunar. |
| SGD + momentum / omurga ince ayarı | SGD yeni LR ve adım bütçesi gerektirir. Omurga güncellenirse önbellek geçerliliği biter, aktivasyon belleği ve overfitting riski büyür. | Küçük eğitim kümesinde ilk kaynak yatırımı kontrollere ve tekrara. |

### Araştırma soruları ve önceden belirlenmiş karşılaştırmalar

Aşağıdaki protokol onaya sunulan bir öneridir. Yeni koşuların sonuçları görülmeden sabitlenir. Daha önce görülen test tablosunun esin verdiği hipotezler **keşifsel** olarak açıklanır.

| Soru | Karşılaştırma | Yorum sınırı |
|---|---|---|
| Merkezleme yararlı mı? | B−A, aynı 512 boyut | Küresel yön düzeltmesinin net etkisi. |
| Öğrenilmiş başlık beş adayda fayda sağlıyor mu? | Birincil C−B Rank-5, yanında Rank-1 ve MRR. C−A ürün karşılaştırması. | Hipotez Rank-5 artışı. Rank-1 kaybı varsa ayrı göster. Genel üstünlük ilan etme. |
| Doğrusal projeksiyon yeterli mi? | C ile bias'sız 512→128 + L2, aynı u, sampler, seed, kayıp ve adım | Fark gizli blok ve kapasitenin ortak etkisi. Yalnız GELU'ya atfedilemez. |
| C için merkezleme gerekli mi? | C ile h(x) + L2, aynı başlık ve rastgelelik | Öğrenmeden önceki merkezleme ve yeniden normalizasyonun etkisi. |
| Pozitif tekrarları sonucu değiştiriyor mu? | C ile havuz tükenene kadar tekrarsız C | Tekrar oranı ve kod dağılımı birlikte raporlanır. |
| Hangi gruplar kazanıyor? | Kod, araç başına ortalama, uygun galeri büyüklüğü ve önceden sabit kalite dilimleri | Alt gruplar keşifseldir. Görüş kodu bir neden sayılmaz. |

### Ayrım, seçim ve değerlendirme sırası

1. **Referans hattı.** Orijinal A/B/C tarifi ve seed 42 sabit tutulur. Tam train ile tekrar ve test puanlaması yalnız son ölçüm paketinde çalışır. Özgün dosyalar olmadan sonuç eşitliği garanti edilemez. Fark inceleme sırası veri, satır dizisi, piksel dönüşümü, çıkarım, ortalama, örnekleme, BN ve eşitlik kuralıdır.
2. **Geliştirme ayrımı.** Yalnız 703 train kimliğini sayısal sırala, bağımsız `default_rng(42)` ile permütasyonun ilk 140'ını validation, kalan 563'ünü fit yap. Anahtar listesini ve özetini kaydet. Yakın kopya denetimi bu sınırda da geçerli. Fit yetersiz kalır veya sızıntı bulunursa sonuç görmeden protokolü sürümle.
3. **Validation sorgu ve galeri.** Her çok kodlu validation kimliğinde kodları ve anahtarları sırala. Ayrı sabit RNG ile her dolu koddan bir kareyi galeriye ayır. Kalanlardan kod başına en çok bir kareyi sorgu seç, diğerlerini galeriye kat. Hiç artan kare yoksa ilk kodun tek karesini sorguya taşı, başka kod galeride kalmalı. Tek kodlu kimlikleri yalnız dikkat dağıtıcı galeri olarak tut. Sorgusuz kimlikleri, nedenlerini, kod başına paydaları, farklı kodlu pozitifleri ve uygun aday sayılarını raporla. Herhangi bir sorgu için doğru yoksa dur. Bu küçük galerinin mutlak oranı testle kıyaslanmaz.
4. **Arama uzayı.** Fit üzerinden tek ortalama. Validation yalnız ileri geçiş. Önerilen küçük ızgara LR ∈ {0,001, 0,0003} × sıcaklık ∈ {0,07, 0,10}. Her hücre için sabit seed'ler {42, 73, 101}, aynı 300 adım ve decay. Her 30 adımda loss, gradyan normu ve validation Rank-1/5 kaydı. Eğriler tanı amaçlı, aday seçimi yalnız 300. adımda. Kayıp azalırken doğrulama bozuluyorsa aşırı uyum olarak tartış. Daha kısa eğitim yeni bir plan gerektirir.
5. **Seçim kuralı.** Üç seed üzerinden ortalama validation Rank-5 en yüksek olan C tarifini seç. Eşitlikte ortalama Rank-1, sonra daha düşük Rank-5 standart sapması, son olarak önceden kaydedilmiş ızgara sırası. En iyi seed seçilmez. Kontrolleri seçilen C ayarlarıyla aynı üç seed üzerinde çalıştır. Kontrol sonuçları yeni seçim turu açmaz. 12 arama + 9 kontrol = 21 geliştirme eğitimi. Bütçe yetmezse ilk ölçümden önce arama kapsamını daraltıp gerekçeyi kaydet.
6. **Kilitleme.** Manifest, kod sürümü, veri, filtre, eşitlik, metrikler, ayarlar, seed listesi ve rapor şemasını ikinci geliştirici kontrol eder. Bu noktaya kadar yeni test performansı hesaplanmaz. Son paket A, B, referans C ve seçilen C'nin üç seed'ini içerir. Ablasyonların alanı validation olarak işaretlenir. Aynı tarif ve seed çakışırsa tek koşuya iki etiket bağla.
7. **Nihai koşu.** Ortalama ve eğitilebilir ağırlıkları 703 kimlikle sıfırdan yeniden oluştur. Validation BN/optimizer durumunu taşıma. Tüm kilitli yöntemleri aynı test protokolünde tek planlı değerlendirme seti olarak çalıştır. Demo için seçilen reçetenin önceden belirlenmiş 42 seed'ini kullan. Ekrandaki tek koşu ve rapordaki çoklu seed ortalamasını ayır. Önemli hata varsa geçersiz koşuyu ve düzeltmeyi sakla, yeni protokol sürümünü gerekçelendir. Test izlendikten sonra seçilen iyileştirmeler için bağımsız veri gerekir.

**Deneylerin devri.** Nihai reçeteyi içeren birleştirilmiş commit'i deney kaynağı olarak sabitle. Kendi SHA'sını aynı commit içine yazmaya çalışma. Ölçüm çıktısı bu SHA'yı ve protokol dosyasının özetini sonradan kaydeder. İkinci geliştirici, güncel belgeler ilerlemiş olsa da aynı kaynak sürümünden izole bir ortamda tekrar çalıştırabilir. Depodaki paylaşılabilir sonuç manifesti her yöntem için tarif, veri özeti, kaynak SHA, seed, koşu kimliği, tahmin özeti ve yeniden üretim komutunu içerir.

**Yorumlama kuralı.** C−B için Rank-5 farkının aralığı sıfırı içeriyorsa yön konusunda belirsizliği açıkça yaz. Aralığın tamamı pozitif olsa bile Rank-1 kaybını aynı tabloda göster. Sonuç ürünün beş aday senaryosuyla sınırlıdır. Tek sonuç isteyen kullanıcı için aynı karşılaştırma farklı bir yöntemi destekleyebilir. Çok sayıda alt gruptan seçilen en yüksek kazanımı birincil hipotezin kanıtı olarak sunma.

### Sıralama ve metriklerin matematiği

`search(query_vector, gallery_index, view_code, k=5)` sorgunun gerçek kimliğini almaz. `query_vector` tipli taşıyıcısında yöntem ve dönüşüm özeti bulunmalı. A ve B aynı boyutta olduğundan yalnız boyut kontrolü yetersiz. Rol ve kaynak uyuşmazlığı, NaN, sıfır norm, geçersiz kod ve pozitif olmayan k reddedilir. Bilinmeyen kod yalnız açık haricî modda filtresiz arama demektir.

$$
s(q,v)=\max_{g:\,\mathrm{id}(g)=v,\,c(g)\ne c(q)} e(q)^\top e(g)
$$

Önce aynı koddaki **tüm** kareleri ele. Kalanlarda aynı kimliğin en iyi karesini seç, eşitlikte en küçük galeri satırı. Uygun karesi olmayan kimliği atla. Araçları ham skor azalan, sayısal kimlik artan sırala. En fazla k farklı kimlik döndür. Aday `rank, vehicle_id, image_key, view_code, similarity` taşır. Üç haneye yuvarlama yalnız ekranda. Önce en iyi beş fotoğrafı kesmek kimlik kaybettirir. Kayan nokta toleransını sıralama kuralına katma. Platformlar arası çok yakın skor farklarını ayrıca raporla.

Değerlendirme aynı sıralayıcıdan tüm uygun kimlikleri ister. Gerçek sıra $r_q$ bu listeden, adayları ürettikten sonra bulunur. UI ilk beşi alır. `predictions.csv` ilk beş ve temsilcileri, `ranks.csv` tam listedeki gerçek sırayı ve aday sayısını saklar. Gizli doğruluk etiketi aramanın girdi nesnesine girmez.

$$
\mathrm{Rank}@k=\frac{1}{Q}\sum_{q=1}^{Q}\mathbf{1}[r_q\le k],
\qquad
\mathrm{MRR}=\frac{1}{Q}\sum_{q=1}^{Q}\frac{1}{r_q}
$$

- CMC, k boyunca Rank@k eğrisidir. Kimlik başına tek ilgili sonuç kaldığından tam listede AP = 1/r ve mAP = MRR. Fotoğraf düzeyi çok pozitifli mAP ile karıştırma. İlk beşten tam MRR türetme.
- Ana oran isabet toplamı / tüm sorgular. İkinci özet her aracın kendi isabet oranlarının eşit ağırlıklı ortalaması. Her kod için n, pay ve oran ver. Kod ortalamalarının basit ortalaması genel oranı vermez.
- Yöntemleri aynı sorgu anahtarlarında eşleştir. Her k için ikisi de doğru, yalnız B, yalnız C, ikisi de yanlış sayılarını ver. Toplam Q, tek taraflı fark net kazançla tutarlı olmalı. Gerçek kimliği bulunmayan sorguyu sessizce dışarıda bırakma.
- Belirsizlik için aynı araçtan gelen tüm sorguları birlikte tutan eşleşmiş bootstrap önerilir. Sabit galeri koşulunda sorgu kimliklerini yerine koyarak 10.000 kez örnekle. Aynı çekimi iki yönteme uygula, tekrarlanan araçların tüm satırlarını çokluklarıyla say. Her çekimde sorgu ağırlıklı oran farkını hesapla, %2,5 ve %97,5 yüzdeliklerini raporla. Seçilen C'nin ortalama etkisi için her çekimde aynı kimliklerle seed farklarını ortala. Seed başına sonuç ve örnek standart sapmasını ayrıca göster. Üç seed'i üç kat bağımsız test verisi sayma. Bu aralık yeni kamera veya galeri belirsizliğini kapsamaz.
- Başarı, gerileme ve iki yöntemin de kaçırdığı örnekleri sabit kuralla seç. İlk iki skor farkı, gerçek sıra, kod, uygun kare sayısı ve gözle görülen parlamayı kaydet. Galeride fazla karesi olan araçların maksimum alma avantajını validation üzerinde kod ve kimlik başına kare sayısını sınırlayarak ayrıca incele. Protokolü ana tablodan ayır.

## 6. Maliyet, ürün ve yayın koşulları

### Kapasite hesabı

FP32 için eleman başına 4 bayt ve 1 MiB = $2^{20}$ bayt. Bunlar alt düzey boyut hesaplarıdır. Süre veya tepe RAM ölçümü değildir.

| Kalem | Hesap | Sonuç |
|---|---|---:|
| Tüm ham özellikler | 31.735 × 512 × 4 | 61,98 MiB |
| Bir A veya B galerisi | 11.778 × 512 × 4 | 23,00 MiB |
| C galerisi | 11.778 × 128 × 4 | 5,75 MiB |
| MLP parametreleri | 164.352 × 4 | 0,63 MiB |
| Parametre, gradyan ve iki AdamW momenti | 4 × 164.352 × 4 | 2,51 MiB + tamponlar |
| SupCon skorları | 256 × 256 × 4 | 0,25 MiB + geri yayılım |
| Tüm test skorları, tek yöntem | 2.887 × 11.778 × 4 | 129,71 MiB |
| 128 sorguluk skor bloğu | 128 × 11.778 × 4 | 5,75 MiB |
| Tüm RGB görüntüleri açılırsa | 31.735 × 256 × 256 × 3 bayt | 5,81 GiB |

Karttaki 2,643 GFLOP/kare üzerinden tam çıkarım teorik olarak yaklaşık 83,9 TFLOP. 300 adımlık C eğitimi 76.800 özellik çekimi gerektirir. Tek sorguda A/B için 6.030.336, C için 1.507.584 çarpım terimi vardır. C'nin galeri belleği dörtte bire iner. Bu, uçtan uca dört kat hız vaadi sağlamaz. Kod filtresi, temsilci seçimi, JPEG çözme ve UI süresi de ölçülmeli.

**Başlangıç hedefi** 64 bit çok çekirdekli CPU, 8 GiB RAM sınıfı bir bilgisayar, yerel disk. GPU zorunluluğu öngörülmüyor. Bu bir asgari sistem garantisi sayılamaz. Disk gereksinimini arşivler, uv ortamı, geçici kopyalar, çıktı ve güvenli yazma payı üzerinden ölç. OneDrive benzeri eşitleme alanlarında büyük dosyaları ve geçici yüklemeleri eşitlenmeyen yapılandırılabilir yerel köke yönlendir. `.gitignore` bulut eşitlemesini engellemez.

**Ölçüm düzeni.** Sabit örnek sırası ve donanımda soğuk başlangıç, ısınma ve tekrarlı sıcak çalışmayı ayır. Kare/s, önbellek isabeti, tepe RSS, disk, eğitim adımı maliyeti ve sorgu p50/p95 raporla. Sentetik doğruluk referansı ve validation sonuçlarıyla eşlik denetimi yap. Sıralamaları değiştiren optimizasyonu aynı koşu adıyla sunma. Önce akışla decode, sınırlı kuyruk, derlenmiş modelin tekrar kullanımı ve bloklu matris çarpımı. BLAS, OpenVINO ve PyTorch iş parçacıklarının birbirini aşırı yüklemesini profille. Yaklaşık arama, kuantizasyon ve ikinci model sunucusu ölçüme bağlı uzantılar.

### Demo davranışı

- Aynı sorgu üstte, altında yönteme göre iki hizalı beşli satır. Araç, kod, sıra ve benzerlik her kartta okunur. Yöntem adı, koşu kimliği ve uygulanan filtre görünür. Benzerlik olasılık olarak sunulmaz.
- Katalog seçimi, tekrarlanabilir rastgele sorgu ve gerçek koşudan seçilmiş örnekler bulunur. Gerçeği açınca işaret ve metin birlikte kullanılır. İlk beş kaçırıldığında doğru aracı ayrı alanda ve gerçek sırasıyla göster. Sorgu değişince önceki sonuç ve etiket temizlenir. Yükleniyor, boş sonuç, eksik model ve geçersiz resim durumlarını tasarla.
- Haricî mod yalnız tek kırpılmış araç için görsel benzerlik sağlar. Kod bilinmiyorsa filtre yok. Etiket, başarı oranı, doğruluk rozeti ve galeride kesin bulunma iddiası yok. Bu fotoğraflar değerlendirmeye, kalıcı önbelleğe veya eğitim verisine katılmaz.
- [Gradio dosya erişimi](https://gradio.app/guides/file-access) ve [kaynak temizliği](https://gradio.app/guides/resource-cleanup) yüklemelerin disk önbelleğine girebildiğini gösteriyor. Tasarımdaki diske yazmama vaadi varsayılan bileşenle doğrulanmış sayılmaz. Varsayılan katalog modu yükleme uç noktası açmasın. Geçici yazmaya izin verilirse ayrı, eşitlenmeyen ve erişimi sınırlı dizin, görünür uyarı, süreli temizlik, kapanış ve sonraki açılışta artık kontrolü önerilir. Sıfır disk yazımı zorunluysa bellekte işlenen yol geçici dosya izleme testiyle kanıtlanana kadar haricî mod kapalı kalır.
- Yalnız loopback, paylaşım tüneli kapalı, geniş dizin sunumu yok. Tür ve içerik, bayt ve çözülmüş piksel sınırı, EXIF temizliği, güvenli yeniden kodlama ve iki oturumun ayrıklığı test edilir. [Pillow Image belgesi](https://pillow.readthedocs.io/en/stable/reference/Image.html) ile uyumlu olarak aşırı büyüklük uyarıları bastırılmaz. Fotoğraf, mutlak dosya yolu ve EXIF loglanmaz.

## 7. Riskler ve doğrulama kararları

| Öncelik | Risk ve erken belirti | Önlem ve kabul kanıtı |
|---|---|---|
| Kritik | Train/test veya fit/val kesişimi, içerik kopyası, yanlış etiket | Kimlik ve içerik raporu, şüpheli çiftlerin incelemesi. Açık çelişkide koşu geçersiz. |
| Kritik | Teste göre model seçimi, tüm veriyle ortalama/BN | Ayrı veri girişleri ve kilitli protokol. Test verisini değiştirince fit ortalaması ve eğitim çıktısı değişmemeli. |
| Kritik | Yanlış satır, kanal, ölçek veya sessiz önbellek | Sentetik renk testi, sabit giriş karşılaştırması, karışık sıra ve bozuk manifest testleri. |
| Kritik | Haricî yüklemenin kalması, veri ve lisans ihlali | Dosya izi, kapalı paylaşım, oturum testi, kaynak ve yayın kontrolü. Başarısızlıkta ilgili yayın durur. |
| Yüksek | Gerçek kimlikle filtreleme veya fotoğraf düzeyinde ilk beş | Sorgu etiketi değişmezlik testi, eşitlik ve tekrar örnekleri, bağımsız basit sıralayıcı ile karşılaştırma. |
| Yüksek | Aşırı uyum, tekrarlı pozitif, seed oynaklığı | Eğitim ve doğrulama eğrileri, üç seed, doğrusal kontrol ve farklı kodlu pozitif oranı. |
| Yüksek | Aynı boyutlu A/B karışması, yanlış checkpoint | Yöntem ve kaynak kimliği, şekil denetimi, yükleme öncesi/sonrası vektör ve sıralama paritesi. |
| Yüksek | Referans defteri yok, donanım farkı | Özgün kanıt bulunursa özetini kaydet. [PyTorch yeniden üretilebilirlik notuna](https://docs.pytorch.org/docs/2.8/notes/randomness.html) uygun olarak aynı ortamda tekrarı ve platformlar arası toleransı ayrı doğrula. |
| Orta | Fazla galeri karesi, tek konum, dengesiz kodlar | Mikro/makro metrikler, kapsama raporu ve kontrollü galeri analizi. Yeni şehir, gündüz veya açık küme iddiası kurma. |
| Orta | Öğrenci makineleri, Git çakışması ve eski doküman | Temiz kurulum, küçük PR, tek görev sahipliği, ana dalda yeniden sayım ve ikinci kişinin uçtan uca tekrarı. |

### Kararların kaydı ve teslim kanıtı

Önce dersin öğrenme koşulu, önerilen ayrım ve deney bütçesi, haricî fotoğraf saklama politikası ve dağıtım lisansı onaylanmalı. Veri atfında Ruozheng Li, NiVe1303 v1, [DOI](https://doi.org/10.17632/42wv2svztx.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ve görüntüde yapılan değişiklikler belirtilir. Özgün model kartındaki MIT bildirimi ve indirilen kaynağın lisansı ayrıca doğrulanır. Proje kodu lisansı ekibin kararıdır.

Teslim kanıtı temiz kurulumdan üretilen manifest, model özeti, ham tahminlerden yeniden hesaplanabilen tablolar, eğitim/validation grafikleri, hata analizi, hız ölçümü ve ikinci makine doğrulamasıdır. Özel dosyaları depoya koymadan yeniden üretim komutları ve paylaşılabilir özetler yayımlanır. Bilimsel başarı ölçütü doğru protokol ve açıklanabilir sonuçtur. Referans oranlarını geçmek teslim şartı yapılmamalı.
