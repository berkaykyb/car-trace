# Car Trace • Proje yol haritası

## Güncel durum

**İki kameralı prototip hazır.** Arayüz `ui/` klasöründe. Temiz klonda veri edinimi, ağırlık üretimi ve iki demonun başlatılması için [README'deki kurulum adımlarını](README.md#kurulum-ve-hızlı-kontrol) izle.

| Sıra | Prototip işi | Durum |
|---|---|---|
| 1 | Model V2 | [F15.09](#f15) tamamlandı. [Doğrulamada](reports/rank1.md) Rank-1 %74,31'den %80,89'a yükseldi. Seed 42 ağırlığı hazır. |
| 2 | Video V2 | [F15.10](#f15) tamamlandı. Model iki kayıt arasında 95 doğrulanabilir geçişin 92'sinde doğru aracı ilk sıraya koydu. |
| 3 | Son değerlendirme | [F15.11](#f15) tamamlandı. Resmî Rank-1 %53,00'dan %63,84'e yükseldi. [Sunum örnekleri ve sonuçlar](reports/rank1-final.md) |

Prototipin kabulü için bir nihai checkpoint, açılan yerel arayüz ve gerçek aday çıktısı yeterli. Seed 73/101 karşılaştırması, haricî yükleme, DN-348, optimizasyon, geniş test matrisi ve yayın paketi gerektiğinde ele alınır. Kilitli reçete ve deney kayıtları korunur. Yeni oturumda bu tabloyu ve üzerinde çalışılan görevin kaynaklarını incelemek yeterlidir. Ayrıntılı fazlar geçmiş kararları ve sonraki seçenekleri saklar.

<details>
<summary>Ayrıntılı fazlar, görev takibi ve kanıt geçmişi</summary>

**Ayrıntılı planın tamamlanma oranı %55,61**

| Gösterge | Değer |
|---|---:|
| Toplam faz | 23 |
| Tamamlanan faz | 8 |
| Toplam görev | 196 |
| Tamamlanan görev | 109 |
| Devam eden görev | 0 |
| Bekleyen görev | 86 |
| Engellenmiş görev | 1 |
| Ön koşulları sağlanmış, sahipsiz görev | 7 |
| Aktif fazlar | F02 |

**Prototip durumu** Model V2, iki kameradaki gösterim ve seed 42 son ölçümü tamamlandı. Sunum için [doğru ve yanlış eşleşme örnekleri](reports/rank1-final.md#sınıfta-gösterim) hazır.

**Devam eden işler** Çalışılan görev yok.

**Son çalışmalar** [F18.14](#f18) ile temiz klon kurulumu belgelendi. Windows'ta arşiv doğrulamasından başlayarak özellikler ve ağırlıklar yeniden üretildi. Video demosu 00:55,7'deki eşleşmeyi döndürdü ve fotoğraf kataloğu gerçek adayları gösterdi.

**Bilinen sorunlar ve teknik borçlar** Video kaydındaki kutular hazır etiketlerden geliyor. Sağ kamerada daha önce görülen araçlar için ileri zaman aralığı yanlış öneri üretebiliyor. Özgün deney defteri, MLP ağırlıkları ve ham tahminler bulunmuyor.

## Nasıl takip edilir?

Bu dosya görev ve durum için tek kaynaktır. [Teknik değerlendirme](TEKNIK_DEGERLENDIRME.md) önerilerin nedenlerini açıklar. Önemli tasarım değişiklikleri F01 kararlarına kadar öneri niteliğindedir. Yol haritası iş kapsamı ve bağımlılık sırasına dayanır. Her fazdaki dosyalar hedef yolları gösterir. Ortak testler, bu dosya ve gerekiyorsa karar kaydı her değişiklikte kapsam içindedir.

| Satır biçimi | Anlamı |
|---|---|
| İşaretsiz kutu | Bekliyor. Ön koşulu açık olan görevler de bu gruptadır. |
| İşaretsiz kutu ve `[DEVAM]` | Tek sahibi var ve çalışılıyor. |
| İşaretsiz kutu ve `[ENGEL]` | Somut bir engel ilerlemeyi durdurmuş. Neden ve çözüm koşulu kayıtlı. |
| İşaretli kutu | Uygulandı, test edildi ve kabul kanıtı kaydedildi. Aktif etiket taşımıyor. |

- Yalnız `- [ ] Fnn.nn — …` veya `- [x] Fnn.nn — …` biçimindeki gerçek görev satırlarını say. Etiketi gerekiyorsa uzun çizgiden hemen sonra yaz. Başlıklar, tablolar, alt fazlar ve geçmiş satırları sayılmaz.
- **İlerleme** = 100 × tamamlanan görev / toplam görev. Yalnız sunumda iki basamağa yuvarla. Dört durumun toplamı görev sayısına eşit olmalı. Hazır görevler bekleyenlerin alt kümesidir. Aktif faz en az bir DEVAM veya ENGEL kaydı içeren fazdır.
- **Bağımlılık** fazın bütün ön koşullarını ve satırın sonundaki “Önce” listesini birlikte gerektirir. “Önce” yoksa yalnız faz ön koşulu geçerli. Satır sırası ek bağımlılık oluşturmaz. Aynı dosyaya yazan işler ayrıca sıralanır. Tüm görevler zorunludur. Bir faz ancak bütün kutuları kapalı, DoD karşılanmış ve faz kabul kaydı girilmişse sayılır.
- Yeni göreve fazdaki en büyük numaradan sonraki kimliği ver. Görevleri taşısan bile eski kimlikleri değiştirme, silme veya yeniden kullanma. Kapsam değişiminde gerekçeyi ve eski/yeni kapsamı geçmişe işle. Yapılmamış işi kapatma. Yeniden açılan görevin önceki kanıtını koru ve etkilenen fazların kabulünü yeniden incele.

### Sahiplik ve engeller

| Görev | GitHub sahibi | Dal | PR | Paylaşılan dosya veya engel | Sonraki adım / açılma koşulu |
|---|---|---|---|---|---|
| F02.05 | berkaykyb | `main` | — | Private depo ve `origin/main` hazır. İkinci geliştiricinin hesabı belirtilmedi. | Hesap adını teyit et, ardından depo erişimini doğrula. |

Durum etiketi görev satırında kalır. Burada yalnız aktif veya engellenmiş işlerin devir bilgisi tutulur. İlk Git tabanını tek kişi başlatır. Ortak main oluşana kadar aynı görevi iki kişinin üstlenmemesi için ilk sahipliğin tek paylaşılan kopyada kayda geçmesi gerekir. Sonrasında [AGENTS.md](AGENTS.md) içindeki yerel commit akışını uygula.

### Devir ve kanıt geçmişi

| Kayıt | Görev veya faz | Sahip ve dal | Değişiklik ve kanıt | Açık kalan |
|---|---|---|---|---|
| Başlangıç | Planlama | Atama yok | Referans incelemesi ve yönetim belgeleri. Uygulama testi yapılmadı. | Ön koşulsuz işler yukarıda. |
| İlk yerel kayıt | F01.01, F01.02, F01.03 | Yerel `main` | [Kapsam](docs/decisions/0001-scope.md) ve [kaynak envanteri](docs/sources.md). Fiziksel kaynak ve haricî lisans kayıtları kontrol edildi. | Ders rubriği ve ekip kapsam teyidi. |
| İlk yerel kayıt | F02.01, F02.02, F02.03, F02.04 | Yerel `main` | `git init --initial-branch=main`, `git check-ignore`, `git check-attr` ve `git diff --cached --check`. [README](README.md) ve başlangıç dosyaları ilk commit'te. | F02.05 için ortak GitHub erişimi. |
| GitHub bağlantısı | F02.05 | berkaykyb / `main` | `3f3b7aa` GitHub'a gönderildi. `git ls-remote` ile uzak dal eşleşti. | İkinci geliştiricinin depo erişimi. |
| Gece ve gündüz kapsamı | F01.08 | Yerel çalışma | [Karar kaydı](docs/decisions/0005-day-night.md) CVPR makalesindeki iki veri adayını karşılaştırıyor. Sorgu ve galeri yönleri F23'te ayrı ölçülecek. | F23.01 arşiv içeriği, boyut ve koşul doğrulaması. |
| DN-348 erişim ön kontrolü | F23.01 | Yerel çalışma | [Yazarların Drive dosya sayfası](https://drive.google.com/file/d/1I7khNI6upkvZqJmhygQ2CQUlHzLGFEFO/view) HTTP 200 döndü. | ZIP'in kendisi ve kullanım koşulları kontrol edilecek. |
| Ana kapsam teyidi | F01.04, F01.05 | Yerel çalışma | Kullanıcı gece → gece ana deneyini ve iki yönlü dış test sınırını teyit etti. [Ölçüm kararında](docs/decisions/0002-protocol.md) test sızıntısını engelleyen ayrım kayıtlı. | Haricî yükleme politikası. |
| CPU ortamı | F03.01–F03.05 | `main` | `ab4ce5e`. `uv lock --check`, `ruff format --check`, `ruff check`, `mypy src` ve Windows'ta dört pytest testi geçti. `uv audit --locked` iki hedefte bilinen açık raporlamadı. | PR kontrolünün zorunlu oluşu F03.07 kapsamında. |
| İki sistemde CI | F03.06 | `main` | `ab4ce5e` için [CPU checks](https://github.com/berkaykyb/car-trace/actions/runs/50901603064) Windows 2022 ve Ubuntu 24.04 üzerinde başarılı. | Yol haritası otomatik doğrulaması F03.08 kapsamında. |
| NiVe1303 okuyucusu | F05.02–F05.07, F05.09 | `feat/nive1303-feature-pipeline` | İç/dış sentetik ZIP, JPEG ve CRC testleri, kimlik ayrımı, sorgu kapsamı ve CLI dönüş kodu geçti. [Veri sözleşmesi](docs/data.md) | Tam yayıncı arşivi ve veri sayımı. |
| OSNet faz kabulü | F07.01–F07.07 | `feat/nive1303-feature-pipeline` | Resmî ONNX boyutu ve SHA-384 eşleşti. `verify-encoder` ile CPU FP32, 512 eleman, sonlu norm ve iki tekrarda sıfır fark doğrulandı. [Model notları](docs/models.md) | Önceki deney vektörüyle parite için özgün çıktı gerekiyor. |
| Kesin arama faz kabulü | F09.01–F09.08 | `feat/nive1303-feature-pipeline` | NumPy sıralaması, bağımsız döngüyle 25 sentetik galeride eşleşti. Aynı kod eleme, temsili fotoğraf, eşit skor ve sorgu etiketi ayrımı sınandı. [Arama sözleşmesi](docs/retrieval.md) | Gerçek galeri ile çalıştırma tam veri kabulünü bekliyor. |
| Sıra metrikleri | F10.01, F10.03, F10.04 | `feat/nive1303-feature-pipeline` | Tam sıradan Rank-1/5, MRR, CMC, mikro, makro ve kod bazlı özetler hesaplandı. Yerel test paketi ve gerçek ONNX ile sentetik akış çalıştı. | CSV kayıtları, koşu karşılaştırması ve gerçek ölçüm. |
| Değerlendirme faz kabulü | F10.02, F10.05–F10.09 | `feat/nive1303-feature-pipeline` | CSV turları, manifest bütünlüğü, koşu/protokol/galeri uyumu, eşleşmiş metrikler ve araç kümeli bootstrap test edildi. [Raporlama sözleşmesi](docs/retrieval.md) | NiVe1303 ile gerçek sonuçlar için veri kabulü bekleniyor. |
| Özellik önbelleği | F08.01–F08.04, F08.06, F08.09 | `feat/nive1303-feature-pipeline` | Önce/sonra sıra, yanlış arşiv ve profil, kesik NPZ, değişen matris, yeniden kullanım ve çıkarımsız doğrulama testleri geçti. [Önbellek sözleşmesi](docs/models.md) | Tam NiVe1303 üretimi ve eşzamansız parite. |
| A/B temsilleri | F11.01–F11.05 | `feat/nive1303-feature-pipeline` | Birim norm, yalnız fit ortalaması, elle hesaplı merkezleme ve yöntemli galeri kimliği sentetik veride doğrulandı. | Gerçek validation deneyleri. |
| MLP ve SupCon faz kabulü | F12.01–F12.08 | `feat/nive1303-feature-pipeline` | Parametre sayısı 164.352, 64 × 4 parti maskesi, analitik SupCon, doğrusal ve tekrarsız kontroller, sabit seed ve yalnız MLP güncellemesi doğrulandı. | Gerçek NiVe1303 eğitimi F13 ve sonrasına bağlı. |
| Geliştirme eğitimi | F13.01–F13.04, F13.06 | `feat/nive1303-feature-pipeline` | Sentetik ZIP ve eğitim önbelleğiyle CLI, AdamW, A/B/C raporu ve tensör checkpoint yüklemesi geçti. [Eğitim rehberi](docs/training.md) | Nihai eğitim kipi, kesintiden devam ve gerçek veri kabulü. |
| Kesintiden devam | F13.07, F13.08 | `feat/nive1303-feature-pipeline` | Sentetik CLI koşusunda üçüncü adımdan beşinci adıma devam, kesintisiz beş adımla birebir aynı. Değiştirilmiş sıcaklıkla devam isteği reddedildi. [Sürdürme komutu](docs/training.md#kesintiden-devam) | Kilitli nihai eğitim kipi ve gerçek NiVe1303 koşusu. |
| Eşzamansız çıkarım | F08.05 | `feat/nive1303-feature-pipeline` | Yerel OpenVINO kuyruk testi karışık sırada satır eşleşmesini doğruladı. Resmî ONNX ile dokuz sentetik görüntüde tekil ve eşzamansız çıkarım arasında en büyük fark 0. | Tam veri üzerindeki performans ve cache üretimi. |
| Görev paylaşımı | F13.05, F13.09 | emiralpilhan / `docs/f13-05-09-coordination` | `92f4908` tabanında `PROJECT_ROADMAP.md` güncellendi. `git diff --check` ve yol haritası denetimi geçti. 186 görevin 74'ü tamamlandı. | Birleşimden sonra güncel `main` üzerinden `feat/f13-training-checks` dalını aç. |
| Görev devri | F13.05, F13.09 | emiralpilhan → berkaykyb | [PR #2](https://github.com/berkaykyb/car-trace/pull/2) ile yapılan atamanın son güvenli tabanı `927c3e9`. Eski planlanan `feat/f13-training-checks` dalı ve uygulama PR’ı GitHub’da bulunmadı. `PROJECT_ROADMAP.md` için görev, bağımlılık, sahiplik, yerel bağlantı ve `git diff --check` denetimleri geçti. | Uygulama ve kabul kontrollerini güncel `main` tabanından yürüt. Yayımlanmamış çalışma ulaşırsa önce mevcut değişikliklerle karşılaştır. |
| Geliştirme ve tam eğitim kipleri | F13.05 | berkaykyb / `feat/f13-training-checks` | [PR #3](https://github.com/berkaykyb/car-trace/pull/3) ile devralındı. `uv run --locked pytest` ile 47 test geçti. Doğrulama 30. ve 31. adımlarda BatchNorm tamponlarını ve eğitim kipini korudu. Tam eğitim yalnız gradyanlı ileri geçiş yaptı ve sorgu satırını reddetti. [Eğitim rehberi](docs/training.md) | Tam eğitim yordamının kilitli koşuya bağlanması F15 kapsamında. |
| Küçük grup öğrenme kontrolü | F13.09 | berkaykyb / `feat/f13-training-checks` | `uv run --locked pytest` ile 49 test geçti. `check-learning` sentetik fit grubunda kaybı düşürdü. Doğrulama özellikleri değişince sonuç sabit kaldı. Yalnız görüntü kodunu ayıran özellikler ve yetersiz araç sayısı reddedildi. [Kontrol kararı](docs/decisions/0006-training-check.md) | Resmî arşiv ve eğitim önbelleği hazır olduğunda tanı çalıştırılabilir. |
| Ortak değerlendirme rezervasyonu | F13.10 | berkaykyb / `feat/f13-10-evaluation` | F13.05 ve F13.09 [PR #4](https://github.com/berkaykyb/car-trace/pull/4) ile `a30f4e1` tabanına alındı. GitHub Windows ve Ubuntu kontrolleri geçti. | Geliştirme çıktısıyla pariteyi, geçerli kilitle sentetik testi ve kilitsiz testin erken reddini sına. |
| Eğitim fazı kabulü | F13.10, F13 | berkaykyb / `feat/f13-10-evaluation` | [PR #5](https://github.com/berkaykyb/car-trace/pull/5) ile sahiplik alındı. `uv run --locked pytest` ile 50 test geçti. A/B/C aday kayıtları ve metrikleri geliştirme çıktısıyla eşleşti. Doğru kilit sentetik testi açtı. Kilitsiz ve yanlış galeri özetli istekler önbellekten önce, yanlış C adımı çıktıdan önce reddedildi. [Kilit sözleşmesi](docs/decisions/0007-final-evaluation.md) | Doğrulama deney planı F14.01. Resmî kilit ve test sonucu F14/F15 aşamalarında üretilecek. |
| Doğrulama deney planı | F14.01 | berkaykyb / `docs/f14-01-validation-plan` | [PR #7](https://github.com/berkaykyb/car-trace/pull/7) ile sahiplik alındı. [Plan](docs/protocol/validation.md) dört hücreyi, üç tohumu, 300 adımı, eşitlik sırasını ve yeniden deneme kurallarını tanımlar. Örnek komut CLI ayrıştırıcısıyla doğrulandı. Yol haritası bağlantıları, bağımlılıkları, sahipliği ve sayımları kontrol edildi. | F14.02'de benzersiz koşu kimliklerini ve başlangıç kontrollerini hazırla. Gerçek ölçüm için NiVe1303 eğitim önbelleği gerekiyor. |
| Doğrulama koşu planı ve giriş denetimi | F14.02 | berkaykyb / `feat/f14-02-validation-runs` | [PR #9](https://github.com/berkaykyb/car-trace/pull/9) ile sahiplik alındı. `uv run --locked pytest` ile 52 test geçti. Varsayılan ızgara 12 benzersiz kimlik üretti. Sentetik CLI eğitimi tamamlandı. Yanlış tohum, değişen eğitim önbelleği ve değişen fit/sorgu/galeri özetleri çıktıdan önce reddedildi. [Koşu kaydı kararı](docs/decisions/0008-validation-run-plan.md) | F14.03'te bütün ızgarayı yürüt ve deneme çıkış durumlarını ilişkilendir. Gerçek eğitim için resmî arşiv gerekiyor. |
| Toplu ızgara hazırlığı | F14.03 | berkaykyb / `feat/f14-03-validation-grid` | `uv run --locked pytest` ile 52 test geçti. Sentetik ızgarada üç koşu tamamlandı ve bir kontrollü hata kaydedildi. Geçersiz plan ve mevcut çıktı dizini reddedildi. [Komut ve kayıt biçimi](docs/protocol/validation.md) | Resmî arşiv ve eğitim önbelleği hazır olduğunda gerçek kayıp ve doğrulama eğrilerini üret. |
| NiVe1303 v1 faz kabulü | F05.01, F05.08, F05 | berkaykyb / `fix/nive1303-archive-acceptance` | `uv run --locked python -m nive validate-data --decode` ile yayıncı SHA-256 özeti ve 31.735 JPEG geçti. Bölüm adetleri 17.070 / 2.887 / 11.778, kimlik adetleri 703 / 600 / 600. Eğitim-test kesişimi ve uygun pozitifi eksik sorgu sayısı sıfır. Arşivdeki 95 galeri yan dosyası sayılarak dışlandı. [Yan dosya kararı](docs/decisions/0009-nive1303-upload-sidecars.md) | Gerçek eğitim önbelleği ve doğrulama koşuları. |
| İlk birebir kopya denetimi | F06.02, F14.03 | berkaykyb / `fix/nive1303-archive-acceptance` | Yerel `runs/nive1303-v1-acceptance/exact-duplicates.json` kaydında 31.735 JPEG ve çözülen RGB piksel özeti karşılaştırıldı. Birebir aynı görüntü bulunmadı. Geliştirme ayrımı 563 fit ve 140 validation aracından, doğrulama 532 sorgu ve 2.928 galeri görüntüsünden oluştu. | F06.02 kapsamında yakın kopya adaylarını ayrı denetle. |
| Gerçek eğitim özellikleri | F08.07, F14.03 | berkaykyb / `fix/nive1303-archive-acceptance` | `extract-features --partition train --requests 4` ve `verify-features --partition train` geçti. OpenVINO CPU ile 17.070 × 512 FP32 özellik üretildi. Matris özeti `73f3a5017d48c252c7fba1b86f63f5ef1d791a75d4c79d4624bea22d4c426a0d`. | Doğrulama koşusunu eğitim önbelleğiyle yürüt. Resmî test özellikleri F08.07 kapsamında ayrı üretilecek. |
| İlk gerçek doğrulama koşusu | F14.03 | berkaykyb / `fix/nive1303-archive-acceptance` | `plan-validation` ve `train-dev` ile `6cd7247` kaynak commit'inde 300 adım ve 10 doğrulama ölçümü tamamlandı. Yerel kayıt `runs/nive1303-v1-validation/grid-01-seed-42-attempt-01`. Plan özeti `b209f6d7b2d98477108250184159b90b050a86ba34d03b1a77a430945c56e0bc`. `report-run` ile 532 sorguda C−B Rank-5 farkı +2,26 yüzde puan, Rank-1 farkı −2,82 yüzde puan olarak doğrulandı. | Bu ilk tohumdur. Kalan 11 deney koşusunu tamamla, sonra F14.04 seçim kuralını uygula. |
| Doğrulama ızgarasının karşılaştırılması | F14.04 | emiralpilhan / `docs/f14-04-validation-results` | `75ab962` tabanında [doğrulama raporu](reports/validation.md) ve yol haritası güncellendi. Python ile ZIP içindeki 12 koşunun plan ve manifest özetleri, 300 adımlı kayıp geçmişi, on doğrulama kaydı ve 300. adım metriklerinin ham sıralarla eşleşmesi doğrulandı. Rank-5 eşitliği ortalama Rank-1 ile çözüldü ve `grid-01` seçildi. Bağlantılar, görev sayımları ve `git diff --check` geçti. | Seçilen ayarı F14.05–F14.07 kontrol deneylerinde kullan. |
| Doğrusal başlık kontrolü | F14.05 | emiralpilhan / `feat/f14-05-linear-control` | [PR #13](https://github.com/berkaykyb/car-trace/pull/13) sonrası `f8dac2a` tabanında özgün eğitim önbelleği doğrulandı. Doğrusal plan özeti `2cc9bae19a899b852c19ebd863c6847979caf29f2911fe8e86dcb15c2b4dc002`. Üç tohumun her birinde 300 eğitim adımı ve 10 doğrulama kaydı denetlendi. Son metrikler ham sıralarla eşleşti. [Doğrulama raporu](reports/validation.md) ve yol haritası kontrolleri geçti. | F14.06 merkezlemesiz MLP kontrolünü seçilen ayar ve aynı üç tohumla çalıştır. |
| Merkezlemesiz MLP kontrolü | F14.06 | emiralpilhan / `feat/f14-06-no-center-control` | [PR #14](https://github.com/berkaykyb/car-trace/pull/14) sonrası `9dc8ca2` tabanında üç koşu tamamlandı. Kontrol planı özeti `120d7c93b67aeabcff2bbce9cf4a1bdde1623318b22728669cea3fdb249cb8d5`. Yalnızca `center_inputs` değişti. 300 adım, on doğrulama kaydı, son sıralamalar, [rapor](reports/validation.md#merkezlemesiz-mlp--f1406) ve yol haritası doğrulandı. | F14.07 tekrarsız örnekleme kontrolünü `grid-01` ayarları ve aynı üç tohumla çalıştır. |
| Yerel commit ve doğrulama akışı | F02.06, F02.07, F03.06–F03.08 | emiralpilhan / yerel main | e2bd23b tabanında zorunlu PR akışı ve Windows/Ubuntu GitHub Actions matrisi kaldırıldı. Kurulumdaki yerel kontroller korundu. Açık görevlerin kapsamı yeni yerel akışa uyarlandı. | Yerel belge örneği ve yol haritası denetim aracı. |
| Tekrarsız örnekleme kontrolü | F14.07 | emiralpilhan / yerel main | `f794aaa` tabanında yalnızca `avoid_repeat` değiştirildi. Plan özeti `0a9785f416667873ee9ec2ae40634fc853c2033c53ab6c5f8d7f964e05293fcc`. Üç koşunun adım kayıtları, son metrikleri, zorunlu tekrarları ve farklı kodlu pozitif oranları doğrulandı. [Doğrulama raporu](reports/validation.md#tekrarsız-örnekleme--f1407) | F14.08 kapsamında kontrol sonuçlarını ve galeri büyüklüğüne duyarlılığı birlikte incele. |
| Galeri büyüklüğü duyarlılığı | F14.08 | emiralpilhan / yerel main | 5aa291f tabanında 532 sorgu ve dört galeri boyutu karşılaştırıldı. 14 tam galeri sıralamasında yeniden hesaplanan doğru araç sıraları kayıtlarla eşleşti. Üç küçük galeri örneği mevcut arama yordamıyla ayrıca sınandı. [Doğrulama raporu](reports/validation.md#galeri-büyüklüğü-duyarlılığı--f1408) | F14.09 için seçimi ve nihai tarifi doğrula. |
| Nihai tarif hazırlığı | F14.09 | emiralpilhan / yerel main | fc9358f tabanında tarif taslağı (`configs/experiments/final.draft.yaml`, sonraki temizlikte kaldırıldı) hazırlandı. 17.070 eğitim satırı, 703 kimlik, özgün eğitim önbelleği, kaynak ağacı ve bağımlılık kilidi doğrulandı. | İkinci geliştirici incelemesinden sonra nihai kilidi oluştur. |
| Görsel doğrulama önizlemesi | F18 önizleme | emiralpilhan / yerel main | F14 kayıtlarından seçilen beş sorguda gerçek A/B/C adayları yerel HTML'de gösterildi. 532 sorgunun metrikleri kayıtlarla doğrulandı. [Önizleme rehberi](docs/demo.md) | Gösterimdeki örnekleri incele ve sonraki demo kontrollerini buna göre önceliklendir. |
| Canlı katalog fazı kabulü | F18.01–F18.07, F18 | emiralpilhan / yerel main | Yerel Gradio kataloğu `grid-01-seed-42-attempt-01` ağırlıklarıyla 532 sorguda çalıştı. 1.596 gerçek sıra ve 7.980 aday kaydı raporlarla eşleşti. `uv run --locked --extra demo pytest` ile 57 test geçti. Chrome'da örnek seçimi, kod filtresi, klavye, dar ekran, iki oturum ve geciken yanıt doğrulandı. Sentetik iki aday ve boş galeri durumları da tarayıcıda sınandı. [Açılış ve veri kaynakları](docs/demo.md) | F14.09 incelemesinden sonra F15, ardından kilitli koşularla F19 entegrasyonu. |
| Nihai reçete ve faz kabulü | F14.09, F14 | İkinci geliştirici onayı / yerel `main` | 12 doğrulama koşusunun kayıtları planla eşleşti. `grid-01` ve `grid-02` Rank-5'te 1.539 isabetle eşitlendi, Rank-1'de 1.186'ya karşı 1.177 ile `grid-01` seçildi. Kullanıcı eğitim için 42, 73 ve 101, demo için 42 tohumunu onayladı. Referans C, aynı tarifle eğitilecek seçili C’nin 42 tohumunu kullanır. Taslağın kaynak ağacı doğrulama koşularıyla eşleşti. Nihai reçeteye taban olarak güncel `main` (`8f337d0`) ve onun kaynak ağacı yazıldı. `read_test_protocol` ve `verify_inputs` resmî arşiv, özellik matrisi ve sıralı kataloglarla geçti. Kilit SHA-256 `32b9b79451dcd2458bfaf165ec081c0ca7266e33f5734d258ee9b4b44c679d3b`. `.venv/Scripts/python.exe -m pytest tests/test_assessment.py tests/test_validation_plan.py tests/test_cache.py tests/test_data.py` ile 20 test geçti. [Nihai reçete](configs/experiments/final.yaml) · [Doğrulama raporu](reports/validation.md) · [Kilit sözleşmesi](docs/decisions/0007-final-evaluation.md) | F15.01 reçeteyi içeren temiz commit'i sabitler. Nihai eğitim ve test puanlaması F15 kapsamındadır. |
| Okul prototipi | F08.07, F15.01–F15.03 | Yerel `main` | Kullanıcı önceliği nihai model ve görülebilir çıktıya verdi. `cdbb087` kaynağında `python tools/train_final.py --output runs/final-seed-42` ile 17.070 satır ve 703 araçtan 300 adımlık seed 42 checkpoint'i üretildi. Koşu özeti ve kayıp eğrisi yerel `runs/final-seed-42/` dizininde. `python -m nive extract-features --partition test` 14.665 × 512 özellik üretti. İlk üç resmî sorguda C’nin doğru aracı 33., 1. ve 2. sırada bulundu. Kilit, biçim, lint ve tip kontrolleri geçti. `python -m pytest -q -p no:cacheprovider` ile 57 test geçti. [Arayüz ve çalıştırma](docs/demo.md#nihai-model-prototipi) | Örnek çıktı incelemesi ve gerekirse kısa test raporu. |
| Prototipin resmî test ölçümü | F15.06–F15.08, seed 42 kapsamı | Yerel `main` | `a43e4df` tabanında `python -m nive evaluate --partition test --protocol-lock configs/experiments/final.yaml` ile A, B ve seed 42 C aynı 2.887 sorgu ve 11.778 galeri görüntüsünde ölçüldü. Yerel kayıtlar `runs/final-seed-42/official-A`, `official-B` ve `official-C`. Rank-1 / Rank-5 isabetleri A için 1.701 / 2.276, B için 1.722 / 2.294, C için 1.530 / 2.386. Üç koşunun 43.305 aday kaydında sıralar, galeri üyeliği, farklı kod filtresi, farklı araçlar ve ilk beş isabetleri doğrulandı. `python -m nive report-run runs/final-seed-42/official-C --against runs/final-seed-42/official-B` ile Rank-5 farkı +3,19, Rank-1 farkı −6,65 yüzde puan. | Diğer tohumlar ve tam F15 kabulü açık. |
| Arayüz düzeni ve faz kabulü | F18.08, F18 | Yerel `main` | `ec7c251` tabanında arayüz `ui/` dizinine taşındı. `app.py --final` ile açılan katalogda iki yerel oturumdan gerçek sorgular ve doğrulanmış resmî metrikler kontrol edildi. Penceresiz Chrome testinde 1.440 ve 390 piksel genişlikte sorgu, kod filtresi, örnek seçimi, yöntem görünümü, isabet işareti ve fotoğraf büyütme çalıştı. Kilit, Ruff, mypy ve 57 pytest testi geçti. [Arayüz kararı](docs/decisions/0010-browser-ui.md) · [Başlatma](docs/demo.md#nihai-model-prototipi) | Sunum örneklerini seç. |
| Gerçek galeri fotoğrafı | F18.09, F18 | Yerel `main` | `04209dc` tabanında doğru eşleşme kartı ve yöntem açıklaması eklendi. İlk iki resmî sorguda doğru araç kimliği ve farklı görüntü kodu HTTP üzerinden doğrulandı. İlk sorguda C doğru aracı 33. sıraya koymasına rağmen referans fotoğrafı gösterildi. Arayüz mantığı kartı başlangıçta gizledi, düğmeyle açıp kapattı ve sorgu değişiminde sıfırladı. Kilit, Ruff, mypy ve 57 pytest testi geçti. [Demo](docs/demo.md#nihai-model-prototipi) | Sunum örneklerini seç. |
| İki kameralı video gösterimi | F18.10, F18 | Yerel `main` | `09028b8` tabanında yerel kesitler kaynak videolardan üretildi. Kamera 1 ve 2'de 3 ve 7 araç izi hazırlandı. C modeli birinci kamerada 00:19,9'da seçilen gümüş aracın karşılığını ikinci kamerada 0,9824 kosinüs benzerliğiyle ilk sıraya koydu. Etiket, doğrulama için sonradan karşılaştırıldı. HTTP kısmi video okuması ve penceresiz Chrome'da seçim, sarma, duraklatma, kamera geçişi, ikinci kutu ve 390 piksel yerleşimi geçti. Kilit, Ruff, mypy ve 57 pytest testi geçti. [Video demosu](docs/demo.md#iki-kameralı-video-demosu) · [Karar](docs/decisions/0011-recorded-camera-demo.md) | Sunum akışını prova et. |
| Tam kayıt ve geniş araç seçimi | F18.11, F18 | Yerel `main` | `2b7b0fe` tabanında kaynak Kamera 02 sola, kaynak Kamera 01 sağa alındı. İki 600 saniyelik kayıtta ayrı takip etiketlerinden 244 ve 262 araç izi işlendi. Örnek araç solda 00:14,1'de seçildi ve C modeli 00:55,7'de sağdaki doğru aracı ilk sıraya koydu. Modelin sonucu ortak araç etiketiyle sonradan doğrulandı. HTTP kısmi video okuması ve penceresiz Chrome'da kutu kenarından seçim, sarma, sol görüntüden çıkışta otomatik geçiş ve 390 piksel yerleşimi geçti. Kilit, Ruff, mypy ve 57 pytest testi geçti. [Video demosu](docs/demo.md#iki-kameralı-video-demosu) | Sunum akışını prova et. |
| Elle demo doğrulaması | F18.11 | Kullanıcı / yerel `main` | Kullanıcı `cab6272` sürümünü sol ve sağ yönden gelen araçlarla denedi ve her iki yönde de eşleşmenin çalıştığını bildirdi. [Video demosu](docs/demo.md#iki-kameralı-video-demosu) | Sunum akışını prova et. |
| Tek araç önceliği | F15.09 | Yerel `main` | `4fa773f` üzerine kullanıcı onayıyla prototip akışı Model V2, Video V2 ve son değerlendirme olarak sadeleştirildi. V1 korunuyor. [Karar](docs/decisions/0012-rank1-validation.md) ve [ayarlar](configs/experiments/rank1.yaml) · `tools/rank1.py` için sentetik parite, ayrım ve zor eşleştirme dahil 62 test geçti. `uv lock --check`, Ruff, `mypy src tools/rank1.py`, CLI yardımı ve yol haritası denetimi geçti. | Temiz kaynak sürümüyle 14 tarifi karşılaştır. |
| Model V2 seçimi | F15.09 | Yerel `main` | `d8dd5f9` ile [42 gerçek koşu](reports/rank1.md) tamamlandı. `runs/rank1-v2-01/summary.json` içindeki 14 aday için Rank-1 ve Rank-5 yeniden sayıldı. 1.596 V1 sırası birebir eşleşti. [Seçim](configs/experiments/rank1.selected.yaml) sabitlendi. Demo ağırlığını ayrı üretme işi Video V2 hazırlığından Model V2 sonuna alındı. `uv lock --check`, Ruff, `mypy src tools/rank1.py`, CLI yardımı ve 63 yerel test geçti. | Temiz kaynak sürümüyle `--fit-selected` çalıştır. |
| Model V2 ağırlığı | F15.09 | Yerel `main` | `ea3547d` ile `uv run --locked --extra demo python tools/rank1.py --fit-selected --output runs/rank1-v2-demo-42` geçti. 703 araç, 17.070 görüntü, 300 sonlu kayıp. Yeniden yüklemede bütün satırlar aynı çıktıyı verdi. Ağırlık, özet ve [rapor](reports/rank1.md) sayıları bağımsız kontrol edildi. Yol haritası ve bağlantılar doğrulandı. V1, resmî test ve video paketi korundu. | F15.10 ile video eşleştirmesini ölç. |
| Video V2 | F15.10 | Yerel `main` | `324eb59` tabanında [V2 geçişi](docs/decisions/0013-video-v2.md) ve [oynatıcı](docs/demo.md) güncellendi. `python -m tools.evaluate_video --output runs/video-v2-01` ile 244 izde 96 öneri, 90 doğru, 4 yanlış ve 2 doğrulanamayan sonuç. Tüm HTTP yanıtları, Chrome'da 00:14,1 → 00:55,7, geri/ileri sarma, zayıf sonuç, sıfırlama ve 390 piksel genişlik geçti. `uv lock --check`, Ruff, mypy ve 69 pytest testi geçti. | Resmî sorguları değerlendir. |
| Son değerlendirme | F15.11 | Yerel `main` | `37dd240` tabanında `python -m tools.evaluate_v2 --output runs/official-v2-42` ile kilitli V2 ve seed 42 için Rank-1 %63,84 ve Rank-5 %85,94. İlk beş adaydan isabetler yeniden sayıldı. `uv lock --check`, Ruff, mypy, 69 pytest testi, bağlantılar ve görev sayımı geçti. [Rapor ve sunum](reports/rank1-final.md) | Üç adımlı prototip tamamlandı. Geniş deney planı ayrı izleniyor. |
| Kamera arayüzü ve F18 kabulü | F18.12 | Yerel `main` | `c989cd3` tabanında [oynatıcı](docs/demo.md) ve [karar](docs/decisions/0014-video-interface.md). Yerel Chrome ile `app.py --video` üzerinde 320, 390, 800, 1366 ve 1440 piksel görünüm, tekerlek, sürükleme, hız, tam ekran, sarma, harita, eski sonuç iptali ve hareket azaltma doğrulandı. Tarama 3,1 sn. Örnekte %95,4 ve 00:55,7'de doğru kutu, düşük benzerlikte %42,7 ve kapalı geçiş eylemleri görüldü. Önceki F18 kabulü korundu. | Sunumda örnek geçişi kullan. |
| Tek ekranlı demo ve F18 kabulü | F18.13 | Yerel `main` | `cd36186` tabanında üst menü, harita sayfası ve sürüm yazısı kaldırıldı. Chrome'da örnek düğmesi 00:14,1’e, sonuç düğmesi 00:55,7’ye gitti. Doğru araç kutusu ve 320 ile 390 pikselde yatay taşma olmadığı doğrulandı. | Demoyu aynı komutla aç. |
| Temiz klon kurulumu ve F18 kabulü | F18.14 | berkaykyb / `main` | `80fdb8f` tabanında [README](README.md), [demo rehberi](docs/demo.md) ve [RoundaboutHD içe aktarma komutu](tools/import_roundabout.py). Windows temiz klonunda `uv sync --locked --extra demo` ve dört duman testi geçti. `validate-data --decode` ile 31.735 görüntü, `verify-encoder` ile OSNet, yeni train/test önbellekleri ve V1/V2 eğitimi doğrulandı. Video ZIP dizin kaydı beş yerel girdinin boyut ve CRC değerleriyle eşleşti. Bu girdilerle hazırlanan video 00:55,7 ve 0,954 benzerlik döndürdü, kısmi video isteği HTTP 206 verdi. Fotoğraf kataloğu Chrome'da gerçek adayları gösterdi. Kilit, Ruff, mypy ve 69 pytest testi geçti. | İkinci platform ve bağımsız tekrar F20.07 ile F21.02 kapsamında. |

Her devirde tabloya satır ekle. PR veya önceki commit, değişen yol, çalıştırılan kontrol ve sonucu, varsa run/manifest ve karar bağlantısını yaz. Aynı kanıtı paylaşan görevler kimlikleri tek tek belirtilerek gruplanabilir. Yerel bir dosya yolu tek başına diğer kişi için kanıt sayılmaz. Gizli dosya yerine paylaşılabilir özet ve üretim yolunu kaydet. Kapanan sahiplik satırını geçmişe aktar. Faz kapanışında DoD kanıtını ayrıca belirt. Bu tablo ve aşağıdaki faz dizini yeni iş listesi oluşturmaz.

## Faz dizini

Ana akış, doğrulama için bağımsız kimlik ayrımı hazırlandıktan sonra kontrol yöntemlerini ve öğrenilmiş başlığı birleştirir. Sunum iskeleti F10'dan sonra sentetik örneklerle başlayabilir. Uygulama, ölçüm ve rapor için tek bir sıralayıcı kullanılır.

| Faz | Çalışma | Ön koşul | Görev |
|---|---|---|---:|
| [F01](#f01) | Kapsam ve teknik kararlar | Yok | 8 |
| [F02](#f02) | Git deposu ve ekip altyapısı | Yok | 7 |
| [F03](#f03) | Taşınabilir ortam ve kalite kontrolleri | F02.04 | 8 |
| [F04](#f04) | Paket sınırları ve çalışma sözleşmeleri | [F01](#f01), [F03](#f03) | 8 |
| [F05](#f05) | NiVe1303 edinimi ve veri bütünlüğü | F01.03, F03.06 | 9 |
| [F06](#f06) | EDA ve sızıntısız geliştirme ayrımı | [F05](#f05) | 8 |
| [F07](#f07) | Görüntü işleme ve sabit kodlayıcı | F03.06 | 7 |
| [F08](#f08) | Toplu özellik çıkarımı ve önbellek | F05.04, F05.08, F07.06 | 9 |
| [F09](#f09) | Kesin arama ve aday sıralaması | F03.06, F05.03 | 8 |
| [F10](#f10) | Değerlendirme ve tahmin kayıtları | [F09](#f09) | 9 |
| [F11](#f11) | A ve B kontrol yöntemleri | F09.01, F06.08, F10.09 | 7 |
| [F12](#f12) | Öğrencilerin eğiteceği metrik öğrenme modeli | F03.06, F05.03 | 8 |
| [F13](#f13) | Eğitim döngüsü ve checkpoint yönetimi | F11.05, F12.08, F10.09 | 10 |
| [F14](#f14) | Validation deneyleri, ablasyon ve protokol kilidi | [F13](#f13) | 9 |
| [F15](#f15) | Tam train eğitimi ve son ölçüm | [F14](#f14) | 11 |
| [F16](#f16) | Bilimsel çözümleme ve hata incelemesi | [F15](#f15) | 8 |
| [F17](#f17) | Performans ve kaynak doğrulaması | [F15](#f15) | 7 |
| [F18](#f18) | Katalog demosu ve kullanıcı deneyimi | [F10](#f10) | 14 |
| [F19](#f19) | Gerçek demo, haricî fotoğraf ve mahremiyet | [F15](#f15), [F18](#f18) | 9 |
| [F20](#f20) | Uçtan uca kabul ve kod kalitesi | [F16](#f16), [F17](#f17), [F19](#f19) | 9 |
| [F21](#f21) | GitHub belgeleri, akademik rapor ve sunum | [F20](#f20) | 9 |
| [F22](#f22) | Son kalite kontrolü ve teslim | [F21](#f21) | 8 |
| [F23](#f23) | Gece ve gündüz fotoğraflarında iki yönlü değerlendirme | Görev bazında | 6 |

```mermaid
flowchart LR
    F02 -.-> F03
    F01 --> F04
    F03 --> F04
    F01 -.-> F05
    F03 -.-> F05
    F05 --> F06
    F03 -.-> F07
    F05 -.-> F08
    F07 -.-> F08
    F03 -.-> F09
    F05 -.-> F09
    F09 --> F10
    F06 -.-> F11
    F09 -.-> F11
    F10 -.-> F11
    F03 -.-> F12
    F05 -.-> F12
    F11 -.-> F13
    F12 -.-> F13
    F10 -.-> F13
    F13 --> F14
    F14 --> F15
    F15 --> F16
    F15 --> F17
    F10 --> F18
    F15 --> F19
    F18 --> F19
    F16 --> F20
    F17 --> F20
    F19 --> F20
    F20 --> F21
    F21 --> F22
    F01 -.-> F23
    F05 -.-> F23
    F10 -.-> F23
    F15 -.-> F23
```

### Kapsamın sınırı

Ayrı bir API sunucusu, dağıtık eğitim, yaklaşık arama, canlı takip, plaka okuma ve açık küme reddi çekirdek teslime dahil değildir. Mevcut galeride kesin arama doğrulanabilir ve yeterince küçüktür. F23'teki dış deney, erişilebilir ve uygun kullanım koşullarına sahip bir test kümesi gerektirir. Çekirdek NiVe1303 teslimi bu deneyden bağımsız çalışır. Kesik çizgiler F23'ün görev bazındaki bağımlılıklarını gösterir.

<a id="f01"></a>
## F01 · Kapsam ve teknik kararlar

| Alan | Açıklama |
|---|---|
| Amaç | Dersin öğrenme hedefini ölçülebilir bir araç arama problemine bağlamak. |
| Kapsam | Ürün sınırı, deney sorusu, veri ve yayın izinleri, tasarım değişiklikleri. |
| Teknik yaklaşım | Referans ile önerileri madde bazında ayır. Karar kaydında seçenek, gerekçe, sonuç, onay ve geri dönüş koşulu bulunsun. |
| Ön koşullar | Yok |
| Teknolojiler | Markdown, ADR, DOI, model kartı |
| Dosyalar | `docs/decisions/0001-scope.md`, `docs/decisions/0002-protocol.md`, `docs/decisions/0003-privacy.md`, `docs/sources.md`, `docs/decisions/0004-stack.md`, `docs/decisions/0005-day-night.md` |
| Paralel işler | F02 başlayabilir. İlk geliştirici ders kapsamını, diğeri kaynakları inceleyebilir. |
| Riskler | Dondurulmuş omurga ders şartını karşılamayabilir. Eksik defter tam tekrarı sınırlayabilir. |
| Beklenen çıktı | Kabul edilen kapsam ve kanıta dayalı karar kayıtları. |
| Test ve doğrulama | Referansın her bölümünü karar veya korunacak davranışla eşleştir. İkinci kişi açık soruları kontrol etsin. |
| Tamamlanma kriteri (DoD) | Çekirdek kapsam, öğrenci katkısı, deney ve gizlilik kararları kayıtlı. Onaysız değişiklikler temel çizgiye girmemiş. |

### F01 / A · Hedef ve kanıt sınırı

- [x] F01.01 — Dersin öğrenme ve teslim ölçütlerini çıkar. Rubrik yoksa eldeki şartları ve MLP yaklaşımının yeterliliğine ilişkin varsayımı açıkça kaydet.
- [x] F01.02 — Kaynak envanterinde defter, kilit, ağırlık ve eski tahminlerin erişim durumunu ve eksiklerin etkisini belirt. Referans dosya adını netleştir.
- [x] F01.03 — Veri, ön eğitimli model, öğrenci kodu ve yayın görselleri için ayrı lisans ve atıf tablosu hazırla.
- [x] F01.04 — Sorgu, filtre, kapalı küme ve kapsam dışı kullanım örneklerini ekipçe karara bağla. *Önce F01.01, F01.02.*

### F01 / B · Onay ve değişiklik sınırları

- [x] F01.05 — Birincil C−B karşılaştırmasını, Rank-1 eşlik ölçütünü ve test erişim kuralını karar kaydına geçir. *Önce F01.04.*
- [ ] F01.06 — Haricî yükleme için izin verilen saklama biçimini ve yayın koşullarını kullanıcıyla netleştirip kaydet. *Önce F01.03, F01.04.*
- [ ] F01.07 — Teknoloji setini ve mimari önerileri karar kaydında kabul, ret veya erteleme gerekçeleriyle sonuçlandır. Etkilenen görevleri kimliklerini koruyarak güncelle. *Önce F01.05, F01.06.*
- [x] F01.08 — Gece sorgusu ve gündüz galerisi için etiketli veri adaylarını birincil kaynakla karşılaştır. İlk adayı ve seçim gerekçesini kapsam kararına kaydet. *Önce F01.02.*

<a id="f02"></a>
## F02 · Git deposu ve ekip altyapısı

| Alan | Açıklama |
|---|---|
| Amaç | İki kişinin aynı ana daldan birbirinin işini devralabilmesini sağlamak. |
| Kapsam | Yerel Git, GitHub, dışlama kuralları ve görev kayıtları. |
| Teknik yaklaşım | Önce mevcut kökü ve olası uzaktaki geçmişi incele. İlk kayıt yalnız güvenli dosyaları içersin. Yayın ve uzak depo işlemleri verilen yetki sınırında yapılır. |
| Ön koşullar | Yok |
| Teknolojiler | Git, GitHub, Markdown, Conventional Commits |
| Dosyalar | `.gitignore`, `.gitattributes`, `.editorconfig`, `CONTRIBUTING.md`, `README.md` |
| Paralel işler | F01 ile bağımsız. İlk main geçmişini tek kişi oluştursun. Diğeri dışlama örneklerini inceleyebilir. |
| Riskler | Yanlış dizinde git init, ham veriyi ilk commit'e alma, özel deponun dışarı açılması. |
| Beklenen çıktı | İzlenebilir main ve anlamlı adımları kaydeden yerel commit geçmişi. |
| Test ve doğrulama | git check-ignore ile örnek veri ve sırları, git ls-files ile izlenenleri kontrol et. Temiz bir klonda yerel commit akışını doğrula. |
| Tamamlanma kriteri (DoD) | Depo erişimi ve temel yerel Git akışı doğrulanmış. İlk ortak kayıt temiz. |

### F02 / A · Yerel başlangıç

- [x] F02.01 — Proje kökünü ve varsa uzak geçmişi denetle. Güvenli biçimde main tabanını oluştur veya var olan geçmişi kullan.
- [x] F02.02 — Veri, ağırlık, koşu, sanal ortam, sır, geçici yükleme ve IDE dosyaları için dışlama kurallarını yaz.
- [x] F02.03 — UTF-8 ve satır sonu politikasını tanımla. Örnek veri dosyalarının Git dışında kaldığını doğrula. *Önce F02.01, F02.02.*
- [x] F02.04 — Başlangıç README’sine belge bağlantılarını ekle. İzlenecek dosyaları tek tek kontrol edip ilk atomik commit’i oluştur. *Önce F02.01, F02.03.*

### F02 / B · Ortak çalışma alanı

- [ ] F02.05 — [ENGEL] Yetkili GitHub deposunda görünürlük, origin, main ve iki geliştiricinin rollerini doğrula. *Önce F02.04.*
- [ ] F02.06 — Yerel commit ve görev kaydı örneğini CONTRIBUTING içinde belgele. *Önce F02.05.*
- [ ] F02.07 — Temiz bir klonda örnek belge değişikliği, yerel commit ve yol haritası sayımını doğrula. *Önce F02.06.*

<a id="f03"></a>
## F03 · Taşınabilir ortam ve kalite kontrolleri

| Alan | Açıklama |
|---|---|
| Amaç | Temiz bir makinede aynı çekirdek bağımlılıkları çözebilmek. |
| Kapsam | Python, CPU paketleri, geliştirici araçları ve yerel kontroller. |
| Teknik yaklaşım | Referans sürümlerini aday kabul et. GUI ve geliştirme gruplarını çekirdekten ayır. Gerçek veriyi Git dışında tut. |
| Ön koşullar | Yerel ortam için F02.04. Yerel commit akışını denemek için F02.07. |
| Teknolojiler | Python 3.12, uv, PyTorch CPU, OpenVINO, Ruff, mypy, pytest |
| Dosyalar | `pyproject.toml`, `uv.lock`, `.python-version`, `src/nive/__init__.py`, `docs/setup.md`, `tools/check_roadmap.py` |
| Paralel işler | F01 ile paralel. Bağımlılık kilidi ile kurulum rehberini birlikte doğrula. |
| Riskler | Uyumsuz wheel, GPU paketlerinin yanlışlıkla kurulması, Python yama sürümünün bulunamaması. |
| Beklenen çıktı | Kilitli CPU kurulumu ve iki sistemde hızlı doğrulama. |
| Test ve doğrulama | Boş ortamlarda kilitle eşitle, sürümleri ve cihazı yazdır, import ile tensör duman testini çalıştır. |
| Tamamlanma kriteri (DoD) | Windows ve Linux x86-64 üzerinde çekirdek çalışıyor. Kilit güncel, sürüm sapmaları ve denetim sonuçları kayıtlı. |

### F03 / A · Bağımlılık ve paketleme

- [x] F03.01 — Python yama sürümü ve uv sürümünü iki hedefte çözümle. Bulunabilirlik ve sapmaları kurulum belgesine işle. *Önce F02.04.*
- [x] F03.02 — src düzeninde nive paketini ve çekirdek bağımlılıklarını tanımla. PyTorch CPU kaynağını sınırla. *Önce F03.01.*
- [x] F03.03 — Demo ve geliştirme gruplarını tanımla. uv.lock üretip güvenlik ve lisans taraması yap. *Önce F03.02.*
- [x] F03.04 — Temiz kurulumda Pillow, NumPy, OpenVINO CPU ve PyTorch ileri/geri geçişini doğrulayan duman testi ekle. *Önce F03.03.*

### F03 / B · Otomatik kontroller

- [x] F03.05 — Ruff biçim ve lint, mypy ve pytest ayarlarını merkezileştir. Test işaretlerini kaydet. *Önce F03.03.*
- [x] F03.06 — Kilit, biçim, tip ve hızlı test komutlarını doğrula. Windows ve Ubuntu matrisinin ilk çalışması devir kaydında, güncel komutlar yerel kurulum rehberinde yer alır. *Önce F03.04, F03.05.*
- [ ] F03.07 — Her iki sistemde temiz kurulum kayıtlarını karşılaştır. Yerel doğrulama sonuçlarını kurulum rehberine kaydet. *Önce F02.07, F03.06.*
- [ ] F03.08 — Yol haritası için benzersiz kimlik, geçerli bağımlılık, döngü, durum sayımı ve sahiplik denetimini yerel bir komut olarak ekle. Bozuk örnekle sınayıp doğrula. *Önce F03.06.*

<a id="f04"></a>
## F04 · Paket sınırları ve çalışma sözleşmeleri

| Alan | Açıklama |
|---|---|
| Amaç | Veri, eğitim, sıralama ve UI arasında tek bir davranış tanımlamak. |
| Kapsam | Tipler, konfigürasyon, günlükleme, CLI, koşu kimliği ve sentetik örnekler. |
| Teknik yaklaşım | İş mantığı src/nive altında kalır. CLI ve UI akışı yönetir. Yapılandırma bir kez doğrulanıp açık parametrelerle aktarılır. |
| Ön koşullar | [F01](#f01), [F03](#f03) |
| Teknolojiler | Python type hints, dataclasses, argparse, PyYAML, logging, pytest |
| Dosyalar | `configs/nive1303.yaml`, `src/nive/{config,contracts,runs,cli}.py`, `tests/fixtures/`, `tests/unit/test_config.py`, `docs/architecture.md` |
| Paralel işler | Tipler sabitlenince ayar ve günlükleme modülleri ayrılabilir. CLI kayıtlarının tek sahibi olsun. |
| Riskler | Gizli global ayar, Windows yolu, günlüklerde kişisel veri, aynı run dizininin üzerine yazma. |
| Beklenen çıktı | Küçük tipli arayüzler, doğrulanan yapılandırma ve çalıştırma manifesti. |
| Test ve doğrulama | Geçersiz YAML, bilinmeyen anahtar, boşluklu Unicode yol, çakışan run ve gizlilik testleri. |
| Tamamlanma kriteri (DoD) | CLI duman testi iki sistemde geçiyor. Etkin parametreler ve hatalar izlenebiliyor. Modüller UI'a bağımlı değil. |

### F04 / A · Veri tipleri ve ayarlar

- [ ] F04.01 — Katalog, yöntemli vektör, galeri, aday ve ölçüm tiplerini tanımla. Sorgu etiketini arama girişinden ayır.
- [ ] F04.02 — Temel YAML ve deney geçersiz kılma sırasını tanımla. Güvenli yükleme ve sayısal sınır kontrollerini ekle.
- [ ] F04.03 — Bağıl yolları ortak kökten çöz. Makineye özel veri ve çıktı kökünü yapılandırılabilir yap. *Önce F04.02.*
- [ ] F04.04 — Seed, cihaz, sürüm, protokol ve kaynak özetlerini taşıyan manifest şemasını sürümle. *Önce F04.01, F04.02.*

### F04 / B · Gözlemlenebilirlik ve test zemini

- [ ] F04.05 — Benzersiz run oluşturmayı, eksik koşu işaretini ve başarıda atomik kapanışı uygula. *Önce F04.04.*
- [ ] F04.06 — Ortak hata türlerini ve güvenli günlük alanlarını ekle. CLI çıkış kodlarını test et. *Önce F04.03.*
- [ ] F04.07 — Sentetik küçük arşiv, ayrık kimlikler ve elle hesaplanabilir vektör örneklerini üret. *Önce F04.01.*
- [ ] F04.08 — Yapılandırma denetimini CLI üzerinden çalıştır. Paket bağımlılık yönlerini mimari diyagramında doğrula. *Önce F04.05, F04.06, F04.07.*

<a id="f05"></a>
## F05 · NiVe1303 edinimi ve veri bütünlüğü

| Alan | Açıklama |
|---|---|
| Amaç | Yanlış sürüm, eksik kare veya kimlik sızıntısıyla ölçümü önlemek. |
| Kapsam | Kaynak kaydı, iç ve dış ZIP, katalog, görüntü doğrulama ve kapsama. |
| Teknik yaklaşım | Yalnız izinli RGB yolları okunur. Arşiv dışına dosya yazılmaz. Kimlik ve kodlar modelden ayrı tutulur. |
| Ön koşullar | F01.03 ve F03.06 aşağıdaki görevlerde uygulanır. |
| Teknolojiler | Mendeley Data v1, hashlib, zipfile, Pillow, pytest |
| Dosyalar | `data/raw/`, `src/nive/data.py`, `tests/unit/test_data.py`, `tests/integration/test_archive.py`, `docs/data.md`, `src/nive/cli.py` |
| Paralel işler | F07, F09 ve F12 ile paralel. Gerçek indirme ile sentetik arşiv testleri ayrılabilir. |
| Riskler | Yanlış ZIP özeti, maskelerin karışması, klasör kimliği çakışması, bozuk veya aşırı büyük üye. |
| Beklenen çıktı | Kaynak manifesti, sürümlü katalog ve veri kabul raporu. |
| Test ve doğrulama | Her iki ZIP biçimi, bozuk CRC, dizin aşımı, bilinmeyen önek ve ortak kimlik örneklerini çalıştır. |
| Tamamlanma kriteri (DoD) | 31.735 görüntü ve bölüm sayıları doğrulanmış. Geçersiz kayıt, çözülmemiş çakışma ve karşılıksız test sorgusu yok. |

### F05 / A · Edinim ve güvenli okuma

- [x] F05.01 — NiVe1303 v1 kaynağını ve atfını kaydet. İç arşivi yerel alana alıp SHA-256 değerini karşılaştır. *Önce F01.03.*
- [x] F05.02 — İç ZIP ve toplu ZIP için güvenli üye seçimini, boyut sınırlarını ve maske dışlamayı uygula. *Önce F03.06.*
- [x] F05.03 — Dosya adlarını tam önekle ayrıştır. Göreli anahtar, bölüm ve sayısal kimlik çakışmalarını reddet. *Önce F05.02.*
- [x] F05.04 — Grup sırası, iki bağımsız RNG ve dönüşümlü satır atamasıyla katalog oluştur. Sıralı anahtar özetini kaydet. *Önce F05.03.*

### F05 / B · Kabul denetimleri

- [x] F05.05 — RGB decode, biçim, boyut, CRC ve yinelenen yol kontrollerini bozuk örneklerle sına. *Önce F05.03.*
- [x] F05.06 — Eğitim ve test kimlik kesişimi ile query/gallery küme eşitliğini doğrulayan rapor üret. *Önce F05.04.*
- [x] F05.07 — Her kodda uygun galeri kimliklerini ve her sorguda farklı kodlu pozitifleri say. Eksiklikte ölçümü durdur. *Önce F05.04.*
- [x] F05.08 — Tam arşivde kabul komutunu çalıştır. Bölüm bazında adet ve kimlik raporunu kaynak kaydıyla karşılaştır. *Önce F05.01, F05.09.*
- [x] F05.09 — Veri kabulünü CLI üzerinden erişilebilir kıl. Başarı özeti ve bozuk arşivde sıfır dışı çıkışı iki ayrı çalıştırmayla doğrula. *Önce F05.05, F05.06, F05.07.*

<a id="f06"></a>
## F06 · EDA ve sızıntısız geliştirme ayrımı

| Alan | Açıklama |
|---|---|
| Amaç | Görülmemiş araçlarda model seçimi için sabit bir validation seti elde etmek. |
| Kapsam | Dağılım, kopya, görüntü kalitesi ve eğitim içi query/gallery manifestleri. |
| Teknik yaklaşım | Resmî testte yalnız yapısal kabul ve sızıntı denetimi yapılır. Geliştirme performansı train içinden ölçülür. |
| Ön koşullar | [F05](#f05) |
| Teknolojiler | NumPy, Pillow, Matplotlib, CSV, JSON |
| Dosyalar | `src/nive/{splits,eda}.py`, `configs/experiments/split.yaml`, `tests/unit/test_splits.py`, `reports/data_audit.md`, `artifacts/splits/` |
| Paralel işler | F08 ile aynı katalog salt okunabilir. Dağılım raporu ve ayrım algoritması farklı dosyalarda yürütülebilir. |
| Riskler | Ardışık kare kopyaları, tek kodlu araçlar, test içeriğine göre filtre veya eşik seçimi. |
| Beklenen çıktı | Sabit fit/val listeleri, doğrulama sorgu ve galeri listeleri, kapsama ve EDA raporu. |
| Test ve doğrulama | Aynı seed ile özetleri karşılaştır. Çakışma ve tek kod durumları için olumsuz test çalıştır. |
| Tamamlanma kriteri (DoD) | Fit ve validation kimlikleri ayrık, birleşim 703. Test öğrenmeden yalıtılmış. Tüm validation sorgularında uygun pozitif var. |

### F06 / A · Veri kalitesi

- [ ] F06.01 — Train içinde kimlik × kod frekansını, az kareli araçları ve tekrar olasılığını tabloya dök.
- [ ] F06.02 — Dosya ve piksel özetleriyle bölümler arası kopya taraması yap. Yakın kopya adaylarını ayrı kaydet.
- [ ] F06.03 — Train görüntülerinde parlama, düşük parlaklık ve keskinlik dağılımlarını üret. Gösterge sınırlılıklarını yaz. *Önce F06.01.*

### F06 / B · Kimlik bazlı ayrım

- [ ] F06.04 — Onaylı seed ve kimlik sırasıyla önerilen 563 fit ve 140 validation kimliğini manifestlere yaz. *Önce F06.01, F06.02.*
- [ ] F06.05 — Validation kodları içinden ayrık sorgu ve galeri seç. Tek kodlu dikkat dağıtıcıları ve sorgusuz kimlikleri say. *Önce F06.04.*
- [ ] F06.06 — Fit/val, train/test ve validation query/gallery sınırlarındaki şüpheli çiftleri inceleyip kararlarını kaydet. *Önce F06.05.*
- [ ] F06.07 — Kimlik çakışması, filtre sonrası boş galeri ve pozitif eksikliği testlerini ekle. *Önce F06.05.*
- [ ] F06.08 — Kalite dilimi eşiklerini yalnız fit verisinden sabitle. İkinci üretimde liste özetlerini doğrula. Payda, aday sayısı ve EDA raporunu sürümle. *Önce F06.03, F06.06, F06.07.*

<a id="f07"></a>
## F07 · Görüntü işleme ve sabit kodlayıcı

| Alan | Açıklama |
|---|---|
| Amaç | Referans piksel yolunu ve 512 boyutlu çıkışı güvenilir biçimde kurmak. |
| Kapsam | ONNX temini, kanal ve ölçek, CPU hassasiyeti ve tek görüntü çıkarımı. |
| Teknik yaklaşım | Özgün ONNX ve dönüştürülmüş model ayrı girdiler bekler. Haricî ve katalog görüntüsü aynı dönüşümü kullanır. |
| Ön koşullar | F03.06 aşağıdaki görevlerde uygulanır. |
| Teknolojiler | Open Model Zoo, OpenVINO CPU, Pillow, NumPy |
| Dosyalar | `artifacts/models/`, `src/nive/encoder.py`, `tests/unit/test_preprocess.py`, `tests/integration/test_encoder.py`, `docs/models.md` |
| Paralel işler | F05 ile paralel, arşiv beklemeden sentetik renk hedefi kullanılır. |
| Riskler | BGR karışması, iki kez normalizasyon, otomatik BF16, model kaynağının değişmesi. |
| Beklenen çıktı | Doğrulanmış ONNX manifesti ve tek görüntü çıkarıcısı. |
| Test ve doğrulama | Bilinen RGB pikselleri, şekil ve değer aralığı, tekrarlı gerçek model çağrısı ve hatalı ağırlık özeti. |
| Tamamlanma kriteri (DoD) | Model kimliği ve giriş sözleşmesi kanıtlı. Sonlu, sıfır olmayan 512 değer üretiliyor. Referansla parite sınırı belirtilmiş. |

### F07 / A · Kaynak ve dönüşüm

- [x] F07.01 — Model kaydı, lisans, bayt ve SHA-384 kontrolüyle özgün ONNX dosyasını edin. *Önce F03.06.*
- [x] F07.02 — Pillow RGB, bilinear 208 × 208 ve bitişik FP32 NCHW dönüşümünü tek fonksiyonda tanımla. *Önce F03.06.*
- [x] F07.03 — Kırmızı, yeşil, mavi ve ara değerli sentetik görüntülerle kanal ve 0–255 ölçeğini doğrula. *Önce F07.02.*
- [x] F07.04 — ONNX giriş operatörlerini, şekilleri ve varsa defter girdisini incele. Ek ölçekleme kararını belgeye geçir. *Önce F07.01.*

### F07 / B · CPU çıkarımı

- [x] F07.05 — Modeli CPU için f32 tercihiyle derle. Etkin profil ve sürümü manifestte göster. *Önce F07.01, F07.04.*
- [x] F07.06 — Tek kare çıktısında şekil, norm ve sonluluk denetimini uygula. Geçersiz girdiyi anahtarıyla raporla. *Önce F07.03, F07.05.*
- [x] F07.07 — Aynı görüntüyü tekrar işle. Ortam içi sapmayı ölç ve varsa özgün vektörle karşılaştır. *Önce F07.06.*

<a id="f08"></a>
## F08 · Toplu özellik çıkarımı ve önbellek

| Alan | Açıklama |
|---|---|
| Amaç | Omurgayı her deneyde yeniden çalıştırmadan satır eşleşmesini korumak. |
| Kapsam | Akışlı okuma, eşzamansız yazma, ham FP32 depolama ve geçersizleştirme. |
| Teknik yaklaşım | Ham özellikler eğitimden bağımsızdır. Test matrisi ayrı saklanır ve model seçimi yoluna bağlanmaz. |
| Ön koşullar | F05.04 ve F07.06 önbellek geliştirmesi için yeterli. Gerçek veri üretimi F05.08 kabulüne bağlı. |
| Teknolojiler | OpenVINO, NumPy NPZ, JSON, hashlib |
| Dosyalar | `src/nive/cache.py`, `src/nive/encoder.py`, `artifacts/features/`, `tests/integration/test_cache.py`, `src/nive/cli.py` |
| Paralel işler | F06 ve F12 ile paralel. Çıkarım kuyruğu ile önbellek doğrulayıcısına ayrı sahip ata. |
| Riskler | Yanlış satıra yazma, eksik dosyanın geçerli görünmesi, aynı dizine eşzamanlı yazma. |
| Beklenen çıktı | Anahtarlı ham matrisler, içerik manifestleri ve yeniden kullanım ölçümü. |
| Test ve doğrulama | Karışık tamamlanma, kesinti, bozuk dosya, değişen model ve sahte sıra testleri. |
| Tamamlanma kriteri (DoD) | Train ve test şekilleri, anahtarlar ve özetler tutarlı. Yeniden okumada çıkarım yok. Değişen girdi eski önbelleği kullanamıyor. |

### F08 / A · Üretim ve saklama

- [x] F08.01 — Model, arşiv, profil, dönüşüm sürümü ve sıralı anahtarları içeren cache kimliğini tanımla. *Önce F05.04, F07.06.*
- [x] F08.02 — İlk sürümde her seferinde bir görüntüyü işle. Çıktıyı ayrılmış row_index konumuna bir kez kopyala. *Önce F08.01.*
- [x] F08.03 — NPZ içine ham X ve Unicode names yaz. Pickle gerektirmeyen yüklemede şekil ve özet denetle. *Önce F08.01.*
- [x] F08.04 — Tek yazıcı ve geçici dosya kullan. Manifest dahil tamamlanan NPZ'yi atomik olarak yayımla. *Önce F08.03.*

### F08 / B · Parite ve üretim

- [x] F08.05 — Eşzamansız çıkarımı ekle. Karışık sıradaki gerçek istekleri senkron sonuçlarla karşılaştır. Eksik ve çift yazılan satırları reddet. *Önce F08.02, F08.04.*
- [x] F08.06 — Değişen kaynak özeti ve kesik dosyada önbelleği reddet. Aynı girdide önbellek isabetini sına. *Önce F08.04.*
- [x] F08.07 — Toplu çıkarımda train için 17.070 × 512 ve test için 14.665 × 512 ham matrisi ayrı üret. *Önce F05.08, F08.06, F08.09.*
- [ ] F08.08 — Anahtar eşlemesini katalogla doğrula. Seçili train satırlarını yeniden çıkarıp fark ve kaynak tüketimini raporla. *Önce F08.07.*
- [x] F08.09 — Özellik çıkarımı ve önbellek doğrulamasını CLI’a bağla. Salt doğrulamada model açılmadığını test et. *Önce F08.02, F08.06.*

<a id="f09"></a>
## F09 · Kesin arama ve aday sıralaması

| Alan | Açıklama |
|---|---|
| Amaç | Etiket kullanmadan farklı araçlardan oluşan kararlı bir aday listesi döndürmek. |
| Kapsam | Galeri indeksi, filtreleme, temsilci seçimi ve tam sıra. |
| Teknik yaklaşım | Sorgu ile galerinin yöntem, dönüşüm özeti ve boyutunu karşılaştır. Aynı kod filtresi tüm galeriye eşit uygulanır. |
| Ön koşullar | F03.06 ve katalog kaydı F05.03. |
| Teknolojiler | NumPy, dataclasses, pytest |
| Dosyalar | `src/nive/retrieval.py`, `tests/unit/test_retrieval.py`, `tests/fixtures/ranking/` |
| Paralel işler | F05, F07, F12 ile paralel. Diğer geliştirici bağımsız basit sıralayıcı yazabilir. |
| Riskler | Fotoğraf düzeyinde erken kesme, kimlik sızıntısı, yuvarlama ve eşitlik hatası. |
| Beklenen çıktı | Tek arama fonksiyonu, tam liste ve ilk k görünümü. |
| Test ve doğrulama | Elle çözümlü galeri ve bağımsız döngü ile rastgele küçük matrislerde sıra ve fotoğraf paritesini doğrula. |
| Tamamlanma kriteri (DoD) | Filtre ihlali ve yinelenen araç yok. Etiket değişikliği sonucu değiştirmiyor. Eşitlikler ve beşten az aday doğru işleniyor. |

### F09 / A · İndeks ve arama

- [x] F09.01 — Galeri satırı, yöntem ve dönüşüm kimliğiyle indeks kur. Karışık uzay ve sonlu olmayan vektörleri reddet. *Önce F03.06, F05.03.*
- [x] F09.02 — Birim vektörler için tam kosinüs skorunu hesapla. Kodu olmayan sorguyu yalnız haricî modda filtresiz kabul et. *Önce F09.01.*
- [x] F09.03 — Aynı kodu tüm kimliklerden çıkar. Kimlik başına maksimum skoru, eşitlikte ilk satırı tut. *Önce F09.02.*
- [x] F09.04 — Ham skor azalan ve sayısal kimlik artan sırala. Tam liste ve k sınırını aynı yoldan döndür. *Önce F09.03.*

### F09 / B · Sıralama doğrulaması

- [x] F09.05 — Küçük galeriler için bağımsız ve okunaklı bir referans sıralayıcıyı testlere ekle.
- [x] F09.06 — Eşit skor, 2 ve 10 kimlikleri, aynı araçtan çok fotoğraf ve boş sonuç vakalarını karşılaştır. *Önce F09.04, F09.05.*
- [x] F09.07 — Sorgu etiketini değiştirerek adayların sabit kaldığını ve elenen kodun dönmediğini doğrula. *Önce F09.04.*
- [x] F09.08 — Rastgele küçük galerilerde temsilci anahtarları, sıra ve skorların referansla uyumunu sına. *Önce F09.06, F09.07.*

<a id="f10"></a>
## F10 · Değerlendirme ve tahmin kayıtları

| Alan | Açıklama |
|---|---|
| Amaç | Bütün raporları sorgu düzeyindeki gerçek sıralardan üretebilmek. |
| Kapsam | Tam sıra, isabetler, kırılımlar, karşılaştırma ve istatistiksel güven. |
| Teknik yaklaşım | Sıralama bittikten sonra gerçek etiketi bağla. Her koşunun beklenen sorgu kümesini manifestle doğrula. |
| Ön koşullar | [F09](#f09) |
| Teknolojiler | NumPy, csv, json, pytest |
| Dosyalar | `src/nive/evaluation.py`, `src/nive/reporting.py`, `tests/unit/test_metrics.py`, `tests/integration/test_predictions.py`, `src/nive/cli.py` |
| Paralel işler | F18 aynı sıralama tipleriyle ilerleyebilir. UI ile ortak çıktı şemasını önce sabitle. |
| Riskler | Yanlış payda, ilk beşten MRR hesaplama, aynı aracı bağımsız örnekler gibi sayma. |
| Beklenen çıktı | Tam sıra kayıtları, aday CSV'si, JSON özeti ve karşılaştırma fonksiyonları. |
| Test ve doğrulama | Elle çözümlü minik örneklerde isabet, 1/r, mikro ve makro farkı, eksik ve yinelenen sorgu testleri. |
| Tamamlanma kriteri (DoD) | Kayıtlardan yeniden hesaplanan metrikler aynı. Rank-1 ≤ Rank-5, kırılım toplamı ve beklenen payda doğru. |

### F10 / A · Metrikler ve kayıtlar

- [x] F10.01 — Arama tamamlanınca sorgu anahtarını gerçek etiketle eşleştir. Eksik, çift veya karşılıksız sorguda ölçümü durdur.
- [x] F10.02 — Tam gerçek sıra ve uygun aday sayısını ranks.csv, ilk beş temsilciyi predictions.csv şemasına yaz. *Önce F10.01.*
- [x] F10.03 — Rank-1, Rank-5, tam MRR ve CMC hesaplarını ekle. Yuvarlamayı sunuma bırak. *Önce F10.01.*
- [x] F10.04 — Sorgu ve araç ağırlıklı oranlar ile görüntü kodu bazında pay ve paydayı üret. *Önce F10.03.*

### F10 / B · Yöntem karşılaştırması

- [x] F10.05 — İki koşuyu birebir anahtarla eşleştir. Her k için dört doğru/yanlış geçişini say. *Önce F10.02.*
- [x] F10.06 — Kimlik kümeli eşleşmiş bootstrap ekle. Sabit seed ve aynı araçtaki çoklu sorgularla sına. *Önce F10.05.*
- [x] F10.07 — metrics.json üret. Tabloyu kaydedilmiş sıralardan bağımsız biçimde yeniden hesapla. *Önce F10.04, F10.05.*
- [x] F10.08 — Tüm başarı, tüm hata, karışık sonuç ve sırası beşten büyük gerçek araçlarla metrik testlerini tamamla. *Önce F10.06, F10.07.*
- [x] F10.09 — Tahminlerden yeniden raporlama komutunu CLI’a bağla. Yanlış run ve protokol birleşimini reddettiğini sına. *Önce F10.08.*

<a id="f11"></a>
## F11 · A ve B kontrol yöntemleri

| Alan | Açıklama |
|---|---|
| Amaç | Öğrenme öncesi sağlam ve düşük maliyetli bir kıyas noktası oluşturmak. |
| Kapsam | Ham özellik normalizasyonu, fit ortalaması ve validation araması. |
| Teknik yaklaşım | A normalize OSNet, B normalize edilmiş x eksi fit ortalamasının yeniden normalizasyonudur. Yalnız fit görüntüleri ortalamaya katkı verir. |
| Ön koşullar | Temsil kodu F09.01 sonrası. Gerçek geliştirme koşusu F06.08, eğitim özellikleri ve F10.09'a bağlı. |
| Teknolojiler | NumPy, PyTorch, pytest |
| Dosyalar | `src/nive/transforms.py`, `src/nive/cache.py`, `configs/experiments/baselines.yaml`, `tests/unit/test_baselines.py`, `runs/`, `src/nive/cli.py` |
| Paralel işler | F12 ile dosya sahipliğini netleştirerek paralel ilerleyebilir. F18 yalnız ortak sözleşmeleri tüketir. |
| Riskler | Tüm train ortalamasını validation için kullanmak, ham vektör ortalaması almak, A ve B'yi karıştırmak. |
| Beklenen çıktı | İki validation koşusu, fit ortalaması ve yeniden kurulabilir galeri indeksleri. |
| Test ve doğrulama | Elle hesaplı küçük matris, fit dışını değiştirerek sızıntı kontrolü ve yöntem uyumsuzluğu testi. |
| Tamamlanma kriteri (DoD) | A ve B aynı validation sorgularında koşmuş. Tüm normlar ve fit üyeliği doğrulanmış. Test puanı üretilmemiş. |

### F11 / A · Temsil katmanı

- [x] F11.01 — A için sonluluk ve norm denetimli L2 işlemini referans epsilon ile uygula. *Önce F09.01.*
- [x] F11.02 — Normalize fit karelerini eşit ağırlıkla ortala. Ortalama ile fit manifest özetini birlikte sakla. *Önce F11.01.*
- [x] F11.03 — B dönüşümünü sorgu ve galeride aynı ortalamayla uygula. Sıfıra yakın farkı reddet. *Önce F11.02.*
- [x] F11.04 — Yönteme ve ortalama özetine bağlı galeri anahtarlarını ekle. Ortalama değişince A'nın korunmasını sına. *Önce F11.03.*

### F11 / B · Geliştirme koşuları

- [x] F11.05 — Fit dışı vektörleri değiştirerek ortalamanın sabit kaldığını doğrula. Elle hesaplı örnekle eşleştir. *Önce F11.03.*
- [ ] F11.06 — A ve B için gerçek NiVe1303 validation kümesinde CLI üzerinden ayrı tahmin kayıtları üret. *Önce F06.08, F10.09, F11.04, F11.05.*
- [ ] F11.07 — B−A farklarını pay, payda ve geçiş sayılarına kadar hesapla. Karşılaştırma kaydını sakla. *Önce F11.06.*

<a id="f12"></a>
## F12 · Öğrencilerin eğiteceği metrik öğrenme modeli

| Alan | Açıklama |
|---|---|
| Amaç | Projeksiyon başlığını, örneklemeyi ve kaybı bağımsız olarak doğrulamak. |
| Kapsam | MLP, P×K örnekleyici, SupCon ve kontrol varyantları. |
| Teknik yaklaşım | Dondurulmuş özelliklere gradyan akmaz. Öğrenciler başlık ve kayıp kodundan, örnekleme ve sayısal denetiminden sorumludur. |
| Ön koşullar | F03.06 ve eğitim kataloğu için F05.03. |
| Teknolojiler | PyTorch CPU, NumPy Generator, pytest |
| Dosyalar | `src/nive/model.py`, `src/nive/training.py`, `tests/unit/test_{model,sampler,supcon}.py` |
| Paralel işler | F09 ve veri işlemleriyle paralel. Başlığın tiplerini F11 ile paylaş, merkezlemeyi transforms.py içinde bırak. |
| Riskler | Tekrarlı pozitif, yanlış payda, NaN, BatchNorm tamponlarını kaybetme. |
| Beklenen çıktı | Bağımsız test edilen başlık, örnekleyici ve denetimli karşılaştırmalı kayıp. |
| Test ve doğrulama | Parametre, şekil ve birim norm sayımı. Basit döngüyle kayıp karşılaştırması ve sonlu gradyan testi. |
| Tamamlanma kriteri (DoD) | 164.352 eğitilebilir parametre doğrulanmış. 64 × 4 grupta her satır için 3 pozitif ve 252 negatif konum var. Kayıp denetimleri geçiyor. |

### F12 / A · Ağ ve örnekleme

- [x] F12.01 — Bias'sız 512→256, BatchNorm, GELU, bias'sız 256→128 ve L2 başlığını kur. Parametre ve tamponları say. *Önce F03.06.*
- [x] F12.02 — Doğrusal 128 kontrolü ve merkezlemesiz girdi seçeneğini ekle. Çıkış boyutlarını test et. *Önce F12.01.*
- [x] F12.03 — Tekrarsız 64 kimlik ve dönüşümlü kodlardan dörder kare çeken referans örnekleyiciyi kur. *Önce F05.03.*
- [x] F12.04 — Tekrarlı anahtar oranını ölç. Havuz tükenene dek tekrarsız çekim varyantını ayrı tanımla. *Önce F12.03.*

### F12 / B · Kayıp ve sayısal güven

- [x] F12.05 — Kimlik temelli pozitif maskesini ve köşegeni çıkarılmış paydayı oluştur. Pozitifsiz satırı reddet. *Önce F12.03.*
- [x] F12.06 — Sıcaklığı doğrulayan kararlı SupCon hesaplamasını ekle. Maskeli sonsuz değerlerin ortalamaya girmesini önle. *Önce F12.05.*
- [x] F12.07 — Eşit logitlerde log(B−1) ve küçük matrislerde döngü sonucunu doğrula. Gradyanların sonlu olduğunu sına. *Önce F12.06.*
- [x] F12.08 — Sabit seed ile örnek sırasını yeniden üret. Sentetik geri yayılımda yalnız başlık parametrelerinin güncellendiğini doğrula. *Önce F12.02, F12.04, F12.07.*

<a id="f13"></a>
## F13 · Eğitim döngüsü ve checkpoint yönetimi

| Alan | Açıklama |
|---|---|
| Amaç | Aynı girdilerle izlenebilir, kesintiden sürdürülebilir eğitim çalıştırmak. |
| Kapsam | Optimizer, RNG, eğitim kipleri, validation, kayıt ve CLI. |
| Teknik yaklaşım | Referans 300 güncellemeyi sabit tut. Test yükleyicisini eğitim komutundan ayır. Çıkarım kaydı ve sürdürme durumu farklı amaçlara hizmet eder. |
| Ön koşullar | F11.05, F12.08 ve F10.09 geliştirme eğitimini açar. Gerçek koşu için NiVe1303 eğitim önbelleği gerekir. |
| Teknolojiler | PyTorch AdamW, NumPy, YAML, pytest |
| Dosyalar | `src/nive/{training,checkpoint,cli}.py`, `configs/experiments/reference.yaml`, `tests/integration/test_training.py`, `runs/`, `src/nive/transforms.py` |
| Paralel işler | F18 ile paralel. Checkpoint ve eğitim komutları ortak şemayı sabitledikten sonra ayrılabilir. |
| Riskler | Doğrulamada BN güncellemesi, aynı seed ile farklı örnek sırası, eksik optimizer veya güvensiz yükleme. |
| Beklenen çıktı | Kilitlenebilir eğitim tarifi ve doğrulanmış kayıt döngüsü. |
| Test ve doğrulama | Kısa sentetik eğitimde kayıp, gradyan, parametre değişimi, kesintili ve kesintisiz çalışma ile kayıt paritesini karşılaştır. |
| Tamamlanma kriteri (DoD) | Aynı ortamda sürdürme testi geçiyor. Test verisi okunamıyor. Kayıt sonrası temsil ve sıralama doğrulanmış. |

### F13 / A · Güncelleme ve doğrulama

- [x] F13.01 — NumPy ve PyTorch tohumlarını, iş parçacıklarını, cihazı ve deterministik çalışma ayarlarını kaydet. *Önce F10.09, F11.05, F12.08.*
- [x] F13.02 — Fit manifestini zorunlu kıl. Test anahtarları ve yanlış ortalama özetiyle eğitim başlatılamadığını sına. *Önce F13.01.*
- [x] F13.03 — AdamW parametre gruplarını, LR, decay, sıcaklık ve adım sayısını yapılandır. Yalnız başlığı optimize et. *Önce F13.02.*
- [x] F13.04 — Her adımda kayıp ve gradyan normunu kaydet. Sonlu olmayan değerde koşuyu geçersiz say. *Önce F13.03.*
- [x] F13.05 — Geliştirmede her 30 adımda doğrulamayı eval kipinde yap. BN tamponlarını ve eğitime dönüşü sına. Nihai eğitimde validation çağrısını kapat. *Önce F13.04.*

### F13 / B · Kayıt ve devam

- [x] F13.06 — mean, state_dict, yöntem ve kaynak özetlerini güvenli kaydet. Yanlış mimari ve bozuk kayıtları reddet. *Önce F13.03.*
- [x] F13.07 — AdamW, adım ve RNG durumunu ayrı sürdürme dosyasına yaz. Aynı örnekle devam etmeyi sına. *Önce F13.06.*
- [x] F13.08 — CLI eğitim komutunu duman koşusuna bağla. Yeniden yükleme ve kesintisiz eğitimle tolerans karşılaştırması yap. *Önce F13.04, F13.07.*
- [x] F13.09 — Yalnız eğitim verisinde küçük bir grubun öğrenilebildiğini kontrol et. Geliştirme koşusu ile gerçek deneyi ayrı işaretle. *Önce F13.08.*
- [x] F13.10 — A/B/C için ortak sorgu ve değerlendirme komutunu ekle. Test bölümünün nihai protokol kilidini gerektirdiğini sentetik veriyle doğrula. *Önce F13.08.*

<a id="f14"></a>
## F14 · Validation deneyleri, ablasyon ve protokol kilidi

| Alan | Açıklama |
|---|---|
| Amaç | MLP seçimini test sonuçlarından bağımsız, denetlenebilir bir kurala bağlamak. |
| Kapsam | Sınırlı arama, aynı seed'ler, karşılaştırmalar ve son ölçüm onayı. |
| Teknik yaklaşım | [Doğrulama planı](docs/protocol/validation.md) 2 × 2 ızgara ve üç seed ile 12 seçim koşusu, üç ek kontrol için 9 koşu tanımlar. |
| Ön koşullar | [F13](#f13) |
| Teknolojiler | PyTorch, NumPy, YAML, Matplotlib, Markdown |
| Dosyalar | `configs/experiments/{grid,ablations,final}.yaml`, `docs/protocol/{validation,final}.md`, `reports/validation.md`, `runs/` |
| Paralel işler | F18 demo iskeleti bağımsız. Ayrı run kimlikleriyle farklı hücreler iki geliştiriciye açıkça paylaştırılabilir. |
| Riskler | Aynı validation setine aşırı uyum, başarısız denemeyi gizleme, testten tarif seçme. |
| Beklenen çıktı | Tam deney matrisi, seçim gerekçesi, ablasyon raporu ve değişmez nihai tarif. |
| Test ve doğrulama | Manifestleri karşılaştır. Eksik hücre ve seed denetimi yap. İkinci geliştirici aynı seçim kuralından aynı tarifi çıkarsın. |
| Tamamlanma kriteri (DoD) | Tüm planlı hücreler geçerli ve karşılaştırılabilir. Ana karşılaştırma, test kapsamı ve seed'ler sonuç öncesi kayıtlı. |

### F14 / A · Hiperparametre araması

- [x] F14.01 — LR, sıcaklık, seed, adım bütçesi, eşitlik sırası ve geçersiz koşu politikasını validation planına yaz.
- [x] F14.02 — Her ızgara hücresi için ayrı run kimliği ayır. Fit ve validation özetlerini başlangıçta denetle. *Önce F14.01.*
- [x] F14.03 — Kilitli ızgarayı koş. Her denemenin loss ve validation eğrilerini ve çıkış durumunu sakla. *Önce F14.02.*
- [x] F14.04 — Seed bazlı tablo, ortalama ve örnek standart sapma üret. Önceden belirlenen seçim kuralını uygula. *Önce F14.03.*

### F14 / B · Kontrol deneyleri ve seçim

- [x] F14.05 — Aynı ayarlarda doğrusal 128 başlığını üç seed ile değerlendir. C ile farkı raporla. *Önce F14.04.*
- [x] F14.06 — Merkezlemesiz MLP'yi aynı seed'lerde çalıştır. İlgili tek faktörün değiştiğini doğrula. *Önce F14.04.*
- [x] F14.07 — Tekrarsız çekim varyantını çalıştır. Zorunlu tekrarları ve farklı kodlu pozitif oranlarını karşılaştır. *Önce F14.04.*
- [x] F14.08 — Validation üzerinde galeri büyüklüğü duyarlılığını ve kontrol sonuçlarını raporla. Yeni seçim turu açma. *Önce F14.05, F14.06, F14.07.*
- [x] F14.09 — final.yaml dosyasını üret. İkinci geliştiriciye seçimi doğrulat. Kod, protokol, A/B, referans C, seçilen C ve demo seed’ini kilitle. *Önce F14.08.*

<a id="f15"></a>
## F15 · Tam train eğitimi ve son ölçüm

| Alan | Açıklama |
|---|---|
| Amaç | Onaylı yöntemler için aynı test sorgularından gerçek sonuçlar üretmek. |
| Kapsam | Tüm 703 kimlik, sabit tarif, son checkpoint ve tek planlı test paketi. |
| Teknik yaklaşım | Tüm train için ortalama yeniden hesaplanır. Geliştirme ağırlıkları taşınmaz. Özdeş tarif ve seed tekrarları aynı kanıta bağlanır. |
| Ön koşullar | [F14](#f14) |
| Teknolojiler | PyTorch CPU, NumPy, CLI, JSON, CSV |
| Dosyalar | `artifacts/checkpoints/`, `runs/`, `reports/final_manifest.json`, `tests/integration/test_final.py` |
| Paralel işler | F18 devam edebilir. Son ölçümün tek sorumlusu ve bağımsız bir inceleyeni olsun. |
| Riskler | Yanlış ortalama, test tekrarlarıyla seçim, yarım koşunun rapora sızması. |
| Beklenen çıktı | Son model kayıtları, kilitli değerlendirme tahminleri ve yeniden üretim manifesti. |
| Test ve doğrulama | Veri ve Git özetleri, 2.887 benzersiz sorgu, tam sıra, aynı galeri ve yöntem kimliklerini karşılaştır. |
| Tamamlanma kriteri (DoD) | Planlanan bütün yöntemler aynı kapsamada başarıyla ölçülmüş. Kayıtlar tekrar puanlanabiliyor ve testle seçim yapılmamış. |

### F15 / A · Son eğitim

- [x] F15.01 — F14 kabulünün birleştiği temiz commit’i kaynak olarak sabitle. final.yaml, bağımlılık, arşiv, yöntem ve seed özetlerini denetle. Uyuşmazlıkta dur.
- [x] F15.02 — Tüm 17.070 normalize train vektöründen yeni ortalama üret. 703 kimliği ve test ayrıklığını yeniden doğrula. *Önce F15.01.*
- [x] F15.03 — Referans C tarifini sıfırdan seed 42 ile eğit. Adım ve ortalama özetlerini kaydet. *Önce F15.02.*
- [ ] F15.04 — Seçilmiş C tarifini planlı seed'lerle sıfırdan eğit. Özdeş koşuları manifest bağlantısıyla tekrar kullan. *Önce F15.02.*
- [ ] F15.05 — Her checkpoint'i yeniden yükle. Temsil paritesi ve yalnız ilgili C indeksinin yenilenmesini sına. *Önce F15.03, F15.04.*

### F15 / B · Test ve tutarlılık

- [ ] F15.06 — A, B ve tüm C koşularını aynı query/gallery manifestinde topluca değerlendir. Her yöntemin aday ve gerçek sıralarını sakla. *Önce F15.05.*
- [ ] F15.07 — Sorgu sayısı, pozitif kapsamı, kod toplamları, ilk beş kimlik tekilliği ve filtreyi tam çıktıda denetle. *Önce F15.06.*
- [ ] F15.08 — Kayıtlardan metrikleri yeniden hesapla. Kaynak özetleri ve paylaşılabilir nihai manifesti ikinci kişiyle doğrula. *Önce F15.07.*

### F15 / C · Tek araç seçen prototip

- [x] F15.09 — Model V2 için boyut, mimari ve zor negatifli triplet eğitimini aynı doğrulama ayrımında karşılaştır. Üç tohumda Rank-1 ortalamasıyla seç, Rank-5'i de kaydet. Seçilen tarifin demo ağırlığını ayrı eğit ve yeniden yükle. *Önce F15.03, F18.11.*
- [x] F15.10 — Video V2 için seçilen ağırlığı kullan. Kare açısı ve kalitesi, geçiş süresi ve belirsizlik kontrolünü iki kayıtta sına. İlk sıra isabeti, yanlış eşleşme ve kapsama oranını ayır. *Önce F15.09.*
- [x] F15.11 — Seçimi dondurup son değerlendirmeyi yap. Fotoğraf ve video sonuçlarını ayır, bir isabet ve bir hatayı sunuma hazırla. *Önce F15.10.*

<a id="f16"></a>
## F16 · Bilimsel çözümleme ve hata incelemesi

| Alan | Açıklama |
|---|---|
| Amaç | Başarı farklarının kimlerde ve hangi koşullarda ortaya çıktığını açıklamak. |
| Kapsam | Eşleşmiş farklar, belirsizlik, genelleme sınırı, grafikler ve görsel örnekler. |
| Teknik yaklaşım | Referans tablosunu dış karşılaştırma olarak açıkça etiketle. Her üretilen tabloyu run kimliği ve sorgu kaydına bağla. |
| Ön koşullar | [F15](#f15) |
| Teknolojiler | NumPy, Matplotlib, Markdown, CSV |
| Dosyalar | `src/nive/reporting.py`, `reports/{results,errors}.md`, `reports/figures/`, `tests/integration/test_reports.py` |
| Paralel işler | F17 ve F19 ile paralel. İki kişi aynı değişmez tahminleri okuyabilir. Demo için örnek listesini F19 sahibiyle paylaş. |
| Riskler | Yanlı örnek seçimi, koddan kamera çıkarımı, mikro ve makro metriklerin karışması. |
| Beklenen çıktı | Yöntem tablosu, grafikler, istatistiksel yorum ve denetlenmiş hata galerisi. |
| Test ve doğrulama | Grafik veri satırlarını manifestle eşleştir. Yeniden sayım, geçiş toplamları ve bootstrap tekrarını denetle. |
| Tamamlanma kriteri (DoD) | Olumsuz sonuçlar dahil bütün ana karşılaştırmalar ve sınırlılıklar raporlu. Her sayı gerçek kayda kadar izlenebilir. |

### F16 / A · Sayısal analiz

- [ ] F16.01 — A, B, referans C ve seçilen C için Rank-1/5, MRR, CMC, pay ve paydaları üret.
- [ ] F16.02 — B−A, C−B ve C−A için ilk sıra ve ilk beş geçiş matrislerini hesapla. Net değişimleri doğrula. *Önce F16.01.*
- [ ] F16.03 — Eşleşmiş kimlik bootstrap aralıklarını ve seed oynaklığını ayrı raporla. Sabit galeri varsayımını yaz. *Önce F16.02.*
- [ ] F16.04 — Kod kırılımları, araç makro oranı ve uygun fotoğraf sayısı dilimlerini genel oranla karşılaştır. *Önce F16.01.*

### F16 / B · Görseller ve yorum

- [ ] F16.05 — Eğitim kaybı ve validation Rank-1/5 eğrilerini gerçek adımlardan çiz. Son eğitimi validation koşusundan ayır.
- [ ] F16.06 — Sabit seçim kuralıyla kazanım, gerileme, ortak başarı ve ortak hata örneklerini çıkar. Boş grubu açıkça göster. *Önce F16.02.*
- [ ] F16.07 — Zor negatif, parlama ve bulanıklık gözlemlerini skor farkı ve gerçek sıra ile eşleştir. Görsellerin gizliliğini incele. *Önce F16.04, F16.06.*
- [ ] F16.08 — Referans farklarını, genelleme sınırını ve hipotezlere verilen yanıtları yaz. Tabloları bağımsız yeniden sayımla doğrula. *Önce F16.03, F16.05, F16.07.*

<a id="f17"></a>
## F17 · Performans ve kaynak doğrulaması

| Alan | Açıklama |
|---|---|
| Amaç | Öğrenci bilgisayarlarında uygulanabilir maliyeti ölçmek ve darboğazları gidermek. |
| Kapsam | Soğuk ve sıcak çıkarım, önbellek, eğitim adımı, indeks, arama ve bellek. |
| Teknik yaklaşım | Sabit donanım profili ve validation iş yükü kullan. Son ölçümü etkileyebilecek değişiklik ayrı sürüm ve yeniden doğrulama gerektirir. |
| Ön koşullar | [F15](#f15) |
| Teknolojiler | Python zamanlayıcıları, sistem kaynak ölçümü, NumPy, OpenVINO |
| Dosyalar | `src/nive/benchmark.py`, `configs/benchmark.yaml`, `reports/performance.md`, `tests/integration/test_parity.py` |
| Paralel işler | F16 ve F19 ile paralel. Ölçüm sırasında başka ağır deney çalıştırma. |
| Riskler | Sıcak önbelleği soğuk gibi raporlama, iş parçacığı taşması, yakın puanlarda sıra kayması. |
| Beklenen çıktı | Donanım profili, ölçüm dağılımları ve pariteyle desteklenen ayarlar. |
| Test ve doğrulama | Sabit girdi ve tekrar sayısıyla önce ve sonra ölç. Kaynak kullanımı ile aday paritesini karşılaştır. |
| Tamamlanma kriteri (DoD) | Gerçek hız, RAM ve disk kayıtlı. Kabul edilen her optimizasyon için sıra paritesi var. Kanıtsız hız iddiası yok. |

### F17 / A · Ölçüm

- [ ] F17.01 — Kullanılacak makine, örnek sırası, ısınma, tekrar sayısı ve kabul edilebilir kaynak sınırlarını önceden yaz.
- [ ] F17.02 — Decode, OSNet ve cache okumasını ayır. Kare/s, tepe RSS ve disk hacmini ölç. *Önce F17.01.*
- [ ] F17.03 — Eğitim adımı ile galeri kurulum maliyetini ölç. 512 ve 128 boyutlu dizilerin gerçek boyutunu kaydet. *Önce F17.01.*
- [ ] F17.04 — A/B/C araması için p50 ve p95 üret. Tek sorguyu toplu ölçümden ayır. *Önce F17.01.*

### F17 / B · Darboğaz iyileştirme

- [ ] F17.05 — En pahalı aşamada blok boyutu, kuyruk veya iş parçacığı sayısını birer birer karşılaştır. *Önce F17.02, F17.03, F17.04.*
- [ ] F17.06 — İyileşen ayarı doğruluk, temsilci ve sıra paritesiyle denetle. Faydasız değişikliği geri al veya öneri olarak bırak. *Önce F17.05.*
- [ ] F17.07 — Ölçülmüş gereksinimleri ve sınanan sistemleri raporla. Kilitli deneyi etkileyen farkı ayrı kayıtla yönet. *Önce F17.06.*

<a id="f18"></a>
## F18 · Katalog demosu ve kullanıcı deneyimi

| Alan | Açıklama |
|---|---|
| Amaç | Arama ve karşılaştırma davranışını model eğitiminden bağımsız geliştirmek. |
| Kapsam | Yerel Gradio Blocks iskeleti, sentetik örnekler, arama durumu ve erişilebilirlik. |
| Teknik yaklaşım | Ekran ortak sıralama fonksiyonunu çağırır. Sentetik geliştirme modu gerçek değerlendirme gibi sunulamaz. |
| Ön koşullar | [F10](#f10) |
| Teknolojiler | Gradio Blocks, Python, pytest |
| Dosyalar | `app.py`, `src/nive/demo.py`, `tools/demo/`, `tests/test_demo.py`, `docs/demo.md` |
| Paralel işler | F11–F15 ile paralel. UI sahibi çekirdek metrikleri tekrar yazmaz. |
| Riskler | Sorgu değişince eski işaretin kalması, renk bağımlılığı, hesaplanmamış skorların gösterilmesi. |
| Beklenen çıktı | Gerçek çıktıları bağlamaya hazır katalog ekranı ve oturum testleri. |
| Test ve doğrulama | Dar ve geniş pencere, klavye, boş sonuç, eski oturum ve beşten az aday senaryoları. |
| Tamamlanma kriteri (DoD) | Tek sorgu ve iki panel ortak arama ile çalışıyor. Model ve koşu yoksa içerik yerine açıklayıcı durum gösteriliyor. |

### F18 / A · Etkileşim

- [x] F18.01 — Yerel sunucuyu paylaşım kapalı başlat. Salt okunur galeri ile kullanıcıya özel durumu ayır.
- [x] F18.02 — Katalog seçimi, rastgele sorgu, kayıtlı örnek ve görüntü kodu denetimlerini ekle. *Önce F18.01.*
- [x] F18.03 — A ve C panelleri ile seçilebilir B görünümünü kur. Kartta sıra, araç, temsilci, kod ve üç ondalıklı benzerlik göster. *Önce F18.02.*
- [x] F18.04 — Gerçeği göster düğmesini ekle. İlk beş dışındaki eşleşmeyi ayrı alanda tam sırasıyla göster. *Önce F18.03.*

### F18 / B · Durum ve erişilebilirlik

- [x] F18.05 — Özet panelini koşu kimliğiyle doğrulanmış metrics.json verisine bağla. Uyumsuz kayıtta paneli kapat. *Önce F18.03.*
- [x] F18.06 — Sorgu değişimi ve geç dönen yanıt için eski sonuçları temizle. Eksik ve hatalı durumları kullanıcı diline çevir. *Önce F18.04, F18.05.*
- [x] F18.07 — Klavye odağı, etiket, metinle doğru işareti ve dar ekran düzenini sentetik örneklerle sına. *Önce F18.06.*
- [x] F18.08 — Arayüzü `ui/` altında topla. Tek komutla nihai kataloğu aç, sorgu seçimi ve yöntem karşılaştırmasını masaüstü ve dar ekranda doğrula. *Önce F18.07, F15.03, F08.07.*
- [x] F18.09 — Doğru araç açıklandığında model sırasından bağımsız olarak aynı aracın farklı kodlu galeri fotoğrafını göster. A/B/C ve benzerlik skorunu ekranda açıkla. *Önce F18.08.*
- [x] F18.10 — İki kayıtlı kamerayı oynatma ve zaman kontrolüyle yan yana göster. İlk kamerada tıklanan aracı yerel kutularla izle, ikinci kameranın adayını C modelinin skoruyla seç. *Önce F18.09, F15.03.*
- [x] F18.11 — Kamera sırasını ters çevir ve tam kayıtları oynat. Tek kamera etiketleriyle seçim kapsamını artır. Ters yönde gerçek bir eşleşmeyi, zaman çubuğunu ve kutu geçişini doğrula. *Önce F18.10.*
- [x] F18.12 — Büyük video panellerini, yakınlaştırmayı, harita görünümünü ve tarama kartını ekle. Beş saniye sarma, seçim, sonuç anına gitme ve belirsiz yanıtları masaüstünde ve dar ekranda doğrula. *Önce F18.11, F15.10.*
- [x] F18.13 — Kullanıcı geri bildirimine göre üst menüyü, harita sayfasını ve sürüm yazısını kaldır. Örnek araç düğmesini açıklayıcı adlandır ve aynı geçişi tarayıcıda doğrula. *Önce F18.12.*
- [x] F18.14 — Temiz klonda iki kameralı demo ve fotoğraf kataloğu için kaynak dosyaları, hazırlama ve başlatma adımlarını belgele. RoundaboutHD ZIP'inden gereken dosyaları aktar. En az bir desteklenen platformda gerçek girdilerle her iki arayüzün eşleşmelerini doğrula. *Önce F18.13, F15.11, F08.07.*

<a id="f19"></a>
## F19 · Gerçek demo, haricî fotoğraf ve mahremiyet

| Alan | Açıklama |
|---|---|
| Amaç | Gerçek kayıtlarla tekrarlanabilir ve güvenli bir yerel sunum hazırlamak. |
| Kapsam | Kilitli model, rapor paritesi, dış yükleme, dosya erişimi ve oturum izolasyonu. |
| Teknik yaklaşım | Dış sorgu etiketli başarı hesabına katılmaz. Saklama ilkesi F01 kararıyla belirlenir. Dosya davranışı kanıtlanmadan yükleme açılmaz. |
| Ön koşullar | [F15](#f15), [F18](#f18) |
| Teknolojiler | Gradio, Pillow, OpenVINO, PyTorch, pytest |
| Dosyalar | `app.py`, `src/nive/{demo,uploads}.py`, `tests/integration/test_demo.py`, `docs/privacy.md`, `docs/demo.md` |
| Paralel işler | F16 ve F17 ile paralel. Yükleme doğrulaması ile katalog paritesi ayrı dosyalarda çalışılabilir. |
| Riskler | Geçici yüklemenin eşitlenmesi, yanlış başarı etiketi, geniş dizin erişimi, oturumlar arası sızıntı. |
| Beklenen çıktı | İzlenebilir katalog demosu ve onaylanmış saklama koşullarını karşılayan dış sorgu yolu. |
| Test ve doğrulama | Dosya sistemi izi, iki ayrı oturum, bozuk veya büyük görüntü, bilinmeyen kod, gerçek rapor ve UI paritesi. |
| Tamamlanma kriteri (DoD) | Katalog raporla aynı. Haricî modun kabul edilen davranışı doğrulanmış veya kapsam değişikliği açıkça onaylanmış. Gizli dosya erişimi yok. |

### F19 / A · Katalog entegrasyonu

- [ ] F19.01 — Kilitli A, B ve demo C indekslerini yükle. UI üzerinde checkpoint ve rapor kimliği uyumunu zorunlu kıl.
- [ ] F19.02 — Kayıtlı örnek yollarını kontrol et. Başarı ve hata durumlarını gerçek çıktıdan türet. *Önce F19.01.*
- [ ] F19.03 — Her yöntemde UI ile raporun sıra, araç ve temsilci anahtarlarını örneklemde birebir karşılaştır. *Önce F19.02.*

### F19 / B · Haricî mod ve mahremiyet

- [ ] F19.04 — Dosya türü, bayt, piksel ve decode sınırlarını uygula. EXIF ve kişisel yol bilgisini çıktıdan çıkar.
- [ ] F19.05 — Onaylı saklama yolunu kur. Paylaşımı, kapsam dışı dosya erişimini ve varsayılan yükleme uç noktasını kapat. *Önce F19.04.*
- [ ] F19.06 — Haricî görüntüyü ortak encoder yoluna bağla. Bilinmeyen kodda tüm galeriyi ara. Etiket ve başarı bileşenlerini gizle. *Önce F19.01, F19.05.*
- [ ] F19.07 — Geçici dosya izini normal kapanış, hata ve yeniden açılışta kontrol et. Politikaya aykırılıkta yüklemeyi kapat. *Önce F19.06.*
- [ ] F19.08 — İki oturumda veri karışmadığını ve yüklemelerin log, run veya cache kayıtlarına sızmadığını doğrula. *Önce F19.03, F19.07.*
- [ ] F19.09 — Gerçek sorguda ekran yanıtını ölç. Çevrimdışı katalog ve izinli haricî modun kullanım notunu tamamla. *Önce F19.08.*

<a id="f20"></a>
## F20 · Uçtan uca kabul ve kod kalitesi

| Alan | Açıklama |
|---|---|
| Amaç | Teslim adayını temiz ortamlarda kırılma ve gerilemelere karşı sınamak. |
| Kapsam | Unit, integration, end-to-end, güvenlik, doküman uyumu ve refactoring. |
| Teknik yaklaşım | Yerel hızlı testler sentetik veri kullanır. Tam veri ve model yerel kabul testinde kalır. İkinci bilgisayar sonuçlarını bağımsız bir geliştirici doğrular. |
| Ön koşullar | [F16](#f16), [F17](#f17), [F19](#f19) |
| Teknolojiler | pytest, Ruff, mypy, uv, Git |
| Dosyalar | `tests/{unit,integration,e2e}/`, `reports/acceptance.md`, `src/nive/` |
| Paralel işler | Test matrisi iki bilgisayara bölünebilir. Aynı çekirdek dosyada eşzamanlı refactoring yapma. |
| Riskler | Sessizce atlanan test, ağ bağımlılığı, ikinci bilgisayarda eşik dışı fark, refactoring sonrası değişen sıra. |
| Beklenen çıktı | Temiz kurulum ve kabul raporu, doğrulanmış hata yolları, kapatılmış kritik kusurlar. |
| Test ve doğrulama | Küçük arşivden UI'a uçtan uca akış, gerçek model duman testi, kilitli kayıtların ikinci makinede yeniden değerlendirilmesi. |
| Tamamlanma kriteri (DoD) | Kritik kusur yok. Zorunlu testlerin tümü çalışmış. Açık sınırlılıklar ve sayısal farklar gerekçeli. |

### F20 / A · Test matrisi

- [ ] F20.01 — Her kritik veri, model, arama ve UI kuralını en az bir test ve kabul kanıtıyla eşleştir.
- [ ] F20.02 — Küçük arşivden çıkarım, kısa eğitim, kayıt yükleme, arama ve rapora tek komutluk sentetik E2E ekle. *Önce F20.01.*
- [ ] F20.03 — Bozuk model, yarım cache, yanlış şekil, çevrimdışı mod ve izin hataları için geri kazanım davranışını doğrula. *Önce F20.01.*
- [ ] F20.04 — Yerel tarayıcıda sorgu seçimi, yöntem değiştirme, etiket açma ve haricî mod için uçtan uca kabul yap. *Önce F20.01.*

### F20 / B · Kalite ve ikinci bilgisayar

- [ ] F20.05 — Ortak kod tekrarlarını ve gereksiz bağımlılıkları gider. Davranış değişikliklerini ayrı yerel commit'lere al. *Önce F20.02, F20.03, F20.04.*
- [ ] F20.06 — Biçim, lint, tip ve bütün test gruplarını çalıştır. Atlanan gerçek veri kontrollerini ayrı listele ve yerelde tamamla. *Önce F20.05.*
- [ ] F20.07 — İkinci geliştirici temiz klonda kilitli tarifi aynen tekrarlasın. Çalıştırma ve ortam farklarını kaydet. Yeni ayar seçme. *Önce F20.06.*
- [ ] F20.08 — Sorgu bazında sıra ve skor farklarını incele. Regresyonları düzeltip etkilenen kabul adımlarını tekrarla. *Önce F20.07.*
- [ ] F20.09 — Kod, CLI yardımı, ayarlar, manifest ve dokümanların aynı sözleşmeyi anlattığını doğrula. *Önce F20.08.*

<a id="f21"></a>
## F21 · GitHub belgeleri, akademik rapor ve sunum

| Alan | Açıklama |
|---|---|
| Amaç | Projenin nasıl çalıştığını, ne öğrendiğini ve sınırlarını dışarıdan denetlenebilir biçimde anlatmak. |
| Kapsam | README, kurulum, yöntem, model kartı, rapor, slaytlar ve demo senaryosu. |
| Teknik yaklaşım | Yayımlanan her çıktı onaylanmış koşu ve protokole bağlıdır. Hazır omurga ile ekip katkısını şekil ve metinde ayır. |
| Ön koşullar | [F20](#f20) |
| Teknolojiler | GitHub Markdown, Mermaid, Matplotlib, kaynakça, PDF |
| Dosyalar | `README.md`, `LICENSE`, `NOTICE`, `docs/{setup,architecture,model-card,demo}.md`, `reports/academic/`, `presentation/` |
| Paralel işler | Bir geliştirici kurulum ve model kartını, diğeri rapor ve sunumu hazırlayabilir. Ortak sonuç tablosu tek kaynaktan üretilir. |
| Riskler | Eski komutlar, elle değiştirilmiş yüzdeler, lisans ihlali, yalnız olumlu örneklerin seçimi. |
| Beklenen çıktı | Tekrar edilebilir GitHub rehberi, akademik rapor, sunum ve çevrimdışı demo planı. |
| Test ve doğrulama | Temiz klonda README adımlarını uygula. Tablo, atıf, şekil, bağlantı ve ekran görüntülerini kaynaklarla çapraz denetle. |
| Tamamlanma kriteri (DoD) | Bağımsız okuyucu kurulumu ve sonuçları takip edebiliyor. İki öğrencinin katkısı, olumsuz sonuçlar ve sınırlılıklar görünür. |

### F21 / A · Depo ve yeniden üretim

- [ ] F21.01 — README'ye amaç, kullanım sınırı, örnek, mimari, kurulum bağlantıları ve ölçülmüş sonuç özetini ekle.
- [ ] F21.02 — Kurulum, veri edinimi, doğrulama, eğitim, değerlendirme ve demo komutlarını iki platform için sınanmış sırayla belgele.
- [ ] F21.03 — Onaylanan kod lisansını, veri DOI ve CC BY atfını, model bildirimini ve üçüncü taraf kaynaklarını düzenle.
- [ ] F21.04 — Model kartında hazır ve eğitilmiş bölümleri, checkpoint kimliğini, kaynakları, riskleri ve kapsam dışını belirt. *Önce F21.02, F21.03.*

### F21 / B · Akademik iletişim

- [ ] F21.05 — Raporun problem, literatür, veri, formül, öğrenci katkısı ve deney protokolü bölümlerini yaz.
- [ ] F21.06 — Sonuç, ablasyon, maliyet, hata örnekleri, belirsizlik ve sınırlılıkları gerçek run kayıtlarına bağla. *Önce F21.05.*
- [ ] F21.07 — Sunumda araştırma sorusunu, hazır modelden öğrenilen başlığa geçişi ve Rank-1/5 farkını şekillerle anlat. *Önce F21.06.*
- [ ] F21.08 — Başarı, gerileme ve hata örnekleri için canlı akış ve kimliği doğrulanmış çevrimdışı yedek hazırla. *Önce F21.07.*
- [ ] F21.09 — İkinci okuyucuyla README adımlarını, kaynakçayı, izinleri, bağlantıları ve PDF okunabilirliğini denetle. *Önce F21.01, F21.04, F21.08.*

<a id="f22"></a>
## F22 · Son kalite kontrolü ve teslim

| Alan | Açıklama |
|---|---|
| Amaç | İki öğrencinin aynı sürümü bağımsız biçimde teslim edebilmesini sağlamak. |
| Kapsam | Sürüm adayı, gizlilik denetimi, prova, GitHub düzeni ve teslim envanteri. |
| Teknik yaklaşım | Sürüm adayı değişmez commit ile tanımlanır. Paylaşılacak dosyalar izin listesine göre seçilir. Dış yayın yetkisi ayrıca gözetilir. |
| Ön koşullar | [F21](#f21) |
| Teknolojiler | Git, GitHub, Markdown, dosya özetleri |
| Dosyalar | `CHANGELOG.md`, `reports/release-manifest.json`, `docs/delivery.md`, `PROJECT_ROADMAP.md`, `GitHub sürüm kaydı` |
| Paralel işler | Bir kişi temiz klon ve dosya denetimi yaparken diğeri çevrimdışı sunumu prova edebilir. |
| Riskler | Yanlış etiket, eski checkpoint, kişisel yol veya ham verinin geçmişte kalması, çalışmayan demo. |
| Beklenen çıktı | Kontrol edilmiş sürüm, teslim envanteri, yayın veya yetkili yerel teslim kaydı. |
| Test ve doğrulama | Aday commit üzerinde yerel kalite ve kabul kanıtlarını kontrol et. Manifest özetlerini yeniden doğrula. Canlı ve yedek sunumu aç. |
| Tamamlanma kriteri (DoD) | Tüm zorunlu kabul kanıtları iki kişi tarafından doğrulanmış. Teslim paketi erişilebilir, kaynak sürümü belli ve ilerleme doğru. |

### F22 / A · Sürüm adayı

- [ ] F22.01 — Birleşmiş main üzerinde aday SHA'yı belirle. Açık işleri ve kusurları görev kayıtlarıyla karşılaştır.
- [ ] F22.02 — Ham veri, kişisel görüntü, sır, makine yolu ve büyük ağırlıklar için dosya ve Git geçmişi denetimi yap. *Önce F22.01.*
- [ ] F22.03 — Temiz klonda aday sürümün hızlı testlerini ve yerel kabul kanıtlarını doğrula. Eksik kontrolleri çalıştır. *Önce F22.01.*
- [ ] F22.04 — Çevrimdışı demo, yedek görseller ve sunum açılışını iki geliştiriciyle prova et. *Önce F22.01.*

### F22 / B · Teslim ve devir

- [ ] F22.05 — Sürüm notlarına bilinen kısıtları ve doğrulanmış ortamı yaz. Teslim dosyalarının envanterini ve özetlerini üret. Manifesti kendi özetine katma. *Önce F22.02, F22.03, F22.04.*
- [ ] F22.06 — Repo açıklaması, konu etiketleri, bağlantılar, varsayılan dal ve sürüm adayı erişimini doğrula. *Önce F22.05.*
- [ ] F22.07 — Doğrulanmış sürüm commit’ini yetki kapsamında etiketle ve paketi açarak doğrula. Dış teslim isteniyorsa yetkili teslim kaydını ekle. *Önce F22.06.*
- [ ] F22.08 — Önceki fazların DoD kanıtlarını ve kapanış sayımını ikinci kişiyle denetle. Teslim referansını ve devir notunu işle. *Önce F22.07.*

<a id="f23"></a>
## F23 · Gece ve gündüz fotoğraflarında iki yönlü değerlendirme

| Alan | Açıklama |
|---|---|
| Amaç | Aynı aracı gece fotoğrafından gündüz galerisinde ve gündüz fotoğrafından gece galerisinde bulma başarısını ölçmek. |
| Kapsam | Dış veri kabulü, sabit NiVe1303 yöntemleriyle ölçüm, ayrı rapor ve izin verilen demo örnekleri. |
| Teknik yaklaşım | Yayıncının aynı fiziksel araç etiketine dayan. Gece ve gündüz bölümlerini iki ayrı yönde sorgu ve galeri olarak kullan. [Deney kararını](docs/decisions/0005-day-night.md) uygula. |
| Ön koşullar | İlgili F01, F05, F10 ve F15 görevleri aşağıda belirtilmiştir. |
| Teknolojiler | DN-348, mevcut OSNet/MLP altyapısı, NumPy, pytest |
| Dosyalar | `docs/decisions/0005-day-night.md`, `docs/data.md`, `configs/experiments/day_night.yaml`, `src/nive/data.py`, `tests/integration/test_day_night.py`, `reports/day_night.md` |
| Paralel işler | Arşiv erişimi ve kullanım koşulları NiVe1303 model eğitimi sürerken araştırılabilir. |
| Riskler | Belirsiz erişim ya da kullanım koşulları, kimliklerin veri kümeleri arasında karışması, hedef veriyle model seçimi. |
| Beklenen çıktı | Gece → gündüz ve gündüz → gece için ayrı karşılaştırmalı Rank-1/5 sonuçları ve doğrulanabilir koşu kayıtları. |
| Test ve doğrulama | Bölüm ve kimlik kapsaması, aynı galeriyle karşılaştırma, hedef verinin eğitime gitmediği regresyon testi ve sorgu kayıtlarından bağımsız yeniden sayım. |
| Tamamlanma kriteri (DoD) | Veri kaynağı ve koşulları kayıtlı. İki yönde de etiketli, gerçek fotoğraflarla ölçüm tekrarlanabilir. Rapor ve ekran deney yönünü açıkça gösteriyor. |

### F23 / A · Veri kabulü ve protokol

- [ ] F23.01 — DN-348 test dosyalarının erişimini, sürümünü, boyutunu ve kullanım koşullarını doğrula. Envantere kaynak ve içerik özetini ekle. *Önce F01.08.*
- [ ] F23.02 — Yayıncı etiketlerinden gece ve gündüz test manifestlerini üret. Her iki yönde sorgu pozitiflerini, aday sayısını ve dosya tekrarlarını doğrula. *Önce F05.09, F23.01.*
- [ ] F23.03 — Yön seçimini ortak değerlendirme yoluna ekle. Her yönde yalnız karşı alandaki galerinin kullanıldığını, tek araç adayı döndüğünü ve aramanın sorgu kimliğinden bağımsız olduğunu sentetik veride sına. *Önce F10.09, F23.02.*

### F23 / B · Dış ölçüm ve sunum

- [ ] F23.04 — Sabit NiVe1303 A/B/C dönüşümlerini iki yönde çalıştır. Her yön içinde yöntemlerin aynı sorgu/galeri manifestini kullandığını ve hedef verinin eğitim istatistiklerini değiştirmediğini doğrula. *Önce F15.08, F23.03.*
- [ ] F23.05 — Rank-1, Rank-5, MRR, sorgu/galeri sayıları ve eşleşmiş C−B farkını iki yön için ayrı raporla. Sıra kayıtlarından sonuçları yeniden say. *Önce F23.04.*
- [ ] F23.06 — Her yönden sunulabilir bir isabet ve bir hata örneği seç. Yayımlama koşuluna göre gerçek görsel veya sayısal özet kullan. *Önce F23.05.*

</details>
