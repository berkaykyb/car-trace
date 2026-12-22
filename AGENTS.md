# Car Trace • Geliştirici ve yapay zekâ çalışma kuralları

Bu dosya her oturum için çalışma yöntemini belirler. Görev, sahiplik, engel, tamamlanma ve sıradaki işler yalnız [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) içinde tutulur. Geçmiş sohbet, kişisel not ve yerel dosyalar ortak durum kaydı yerine kullanılamaz.

## Her oturumda izlenecek sıra

1. Bu dosyanın tamamını oku. Kullanıcının bu oturumda yetki verdiği kapsamı belirle. Yalnız inceleme veya planlama istenmişse uygulama ve kurulum başlatma.
2. Kök dizindeki teknik tasarımı incele. Beklenen ad `Car_Trace_Teknik_Tasarim.md`, ilk incelemedeki kaynak [NiVe1303_Teknik_Tasarim.md](NiVe1303_Teknik_Tasarim.md). Tek mevcut referansı kullan. İkisi de varsa sürüm ve içerik farklarını denetle. Çelişkiyi çözmeden etkilenen kararı uygulama. Referansı izinsiz değiştirme veya çoğaltma.
3. [Yol haritasını](PROJECT_ROADMAP.md) üst özetten ilgili fazların DoD ölçütlerine kadar oku. Sahiplik tablosuna, bağımlılıklara ve son devir kayıtlarına bak. [Teknik değerlendirmeyi](TEKNIK_DEGERLENDIRME.md) öneri olarak kullan. Varsa kabul edilen `docs/decisions/` ve `docs/protocol/` kayıtlarını incele.
4. Gerçek dosya ağacını, ilgili kaynakları, testleri, yapılandırmayı, kilidi ve dokümanları incele. Planlanan dizinleri var sayma.
5. Git kökünü, aktif dalı, yerel değişiklikleri, uzaktaki dal bağlantısını ve son commit'leri kontrol et. Başlangıç için `git rev-parse --show-toplevel`, `git status --short --branch`, `git branch -vv`, `git log -5 --oneline`, `git diff` ve `git diff --cached` kullan. Depo veya commit yoksa bunu belirt. Git kurulumuna yalnız ilgili görev yetkiliyse geç.
6. İlgili kapalı görevleri gerçek davranış, test, karar ve kanıtla karşılaştır. Eksik yerel büyük dosya tek başına kusur sayılmaz. Manifest ve üretim yolunu denetle. Doğrulanmış tutarsızlıkta geçmişi koruyarak görevi yeniden aç, bağımlı işleri incele.
7. Aktif sahipleri, engelleri, ön koşulları, açık PR'ları ve aynı dosyaya yazacak dalları belirle. Uzak duruma erişemiyorsan son doğrulanmış commit'i ve belirsizliği kaydet.
8. Kullanıcının belirttiği görevi veya yetkilendirilmiş sıradaki uygun işi seç. Eksik bağımlılığı atlama. Bağımsız çalışmaya devam et. Görev kimliği yoksa önce kapsamı, kabul ölçütünü ve bağımlılıkları yol haritasına ekle.
9. Görevi aşağıdaki sahiplik yöntemiyle üstlen. En küçük tutarlı değişikliği uygula. Mevcut API'leri ve kullanıcıya ait çalışmayı koru.
10. Değişikliğe uygun kontrolleri çalıştır. Hata varsa nedenini araştır, düzelt ve tekrar sına. Çalıştırılamayan kontrolü gerekçesiyle açıkça belirt.
11. Yalnız uygulanan, doğrulanan ve kabul edilen işleri işaretle. Gerekli test eksikse görev açık kalır. Engeli, çözüm koşulunu ve devralınabilir sonraki adımı yaz.
12. Yol haritasının kurallarına göre görevleri ve fazları yeniden say. Yüzdeyi, aktif fazları, hazır görevleri, son değişiklikleri ve teknik borçları aynı değişiklikte güncelle.
13. Teknik kararı gerekçesiyle kaydet. Devir geçmişine dosya, test komutu ve sonucu, PR veya commit, gerekiyorsa run ve manifest referansını ekle. Üretilmemiş bir commit kimliği yazma.
14. Son diff ve izlenecek dosyaları gözden geçir. Türkçe özette görev kimlikleri, değişiklik, doğrulama, açık risk, commit/push durumu ve uygulanabilir sonraki işleri bildir.

## İki geliştiricinin ortak Git akışı

- `main` birleşmiş ve doğrulanmış tabandır. Kısa ömürlü `feat/f09-03-group-candidates`, `fix/f08-05-row-order`, `docs/f01-02-sources` gibi görev dalları kullan. Her görevde bir sorumlu ve diğer geliştirici inceleyen olur. Sahibi GitHub kullanıcı adıyla kaydet. Yapay zekâ oturumunu bağımsız geliştirici gibi yazma.
- GitHub erişimi ve yetkisi olduğunda önce `git fetch --prune origin` ile güncel durumu al. Temiz yerel main'i `git pull --ff-only` ile eşitle. Kirli ağaçta dal değiştirme, başka çalışmayı kaybetme veya otomatik stash yapma. Ayrışmış geçmişte farkı incele, zorla güncelleme yapma.
- **Sahipliği görünür kıl.** Yeni işi almadan önce güncel main ve açık PR'larda aynı kimliği ara. Yol haritasındaki aktif kayda kimliği, sahibi, iş dalını, varsa PR'ı ve ortak dosyaları yaz. Küçük ve çakışmasız işler için sahiplik kaydını ilgili işin PR'ında tut. Birden fazla geliştiricinin aynı görevi üstlenme riski varsa önce ortak rezervasyonu netleştir.
- Ortak depo kurulurken ilk sahipliği yol haritasının tek ortak kopyasında belirle. Uzak erişim yoksa mevcut sahipliğin kapsamını koru. Yerel hazırlığı küresel rezervasyon olarak sunma. Başkasının işini yalnız kayda geçirilen devirle al. Devirde eski dalı, son güvenli commit'i, eksik kontrolü ve yeni sahibi belirt.
- İş dalını güncel main'den aç. İlişkili küçük işleri bir PR'da topla ve doğrulanan değişiklikleri ayrı commit'lerde sakla. Paylaşılan `pyproject.toml`, `uv.lock`, CLI kayıtları ve temel yapılandırma için tek yazıcı belirle. Diğer kişi ayrık modül, test veya belgeyi yürütür.
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) kullan. Her doğrulanmış, tek amaçlı değişikliği ayrı commit'e al. Başlığı kısa, anlaşılır İngilizce ve emir kipinde yaz. Örneğin `feat: rank vehicle candidates` veya `fix: reject invalid feature vectors`. Değişiklik türüne göre `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci` veya `chore` seç. Görev kimliklerini gerektiğinde commit gövdesine ekle. Uyumsuz sözleşme değişimini `!` ve geçiş notuyla açıkla.
- Tamamlanma işareti, test, ilgili kod veya belge ve güncel özet aynı commit'te olmalı. PR açıklamasında görev kimliklerini, gerekçeyi, kontrol sonuçlarını, veri/model etkisini ve geri dönüş yolunu belirt. İkinci geliştirici diff ve test kanıtını inceler. Gerekli CI kontrollerinden sonra squash merge tercih edilir. Birleşmemiş dalda kapalı görünen iş main için tamamlanmış sayılmaz.
- PR birleşmeden güncel main ile eşitle. Yol haritası çakışmasında tüm dosyayı tek taraftan alma. Kimlik bazında iki taraftaki değişiklikleri, sahipleri ve devir satırlarını koru. Özet ve faz dizinini yeniden hesapla. Kilit çakışmasında önce bağımlılık kararlarını uzlaştır, kilidi araçla tekrar üret. Etkilenen testleri yinele.
- İş bittikten sonra birleşimi ve dalın son commit'ini doğrula. Açık PR, çalışma ağacı veya birleşmemiş commit içermeyen bitmiş dalları yerelden ve uzak depodan sil. Son olarak main'in güncel ve temiz olduğunu doğrula.
- Kullanıcının yetkilendirdiği Git işlemleriyle sınırlı kal. Habersiz push, yayın, geçmişi yeniden yazma, zorla gönderim veya yıkıcı temizleme yapma. Commit izni yoksa doğrulanmış değişiklikleri birlikte hazır tut ve devre açıkça yaz.

## Sohbet bağlamı ve araç çıktıları

- Oturum başlangıcındaki zorunlu kontrolleri yap. Görevle ilgili bölümleri ve kaynak dosyalarını hedefli oku. Daha önce incelenen bir dosyayı, güncelliğini etkileyen bir değişiklik varsa yeniden aç.
- Bağımsız aramaları ve kontrolleri birlikte çalıştır. Diff için önce değişen dosyaların özetini al, ardından ilgili bölümleri incele. Başarılı testlerde komutu, sonucu ve test sayısını özetle. Hata varsa ilgili dosya, satır ve kısa hata bölümünü getir.
- CI çalışıyorsa testlerin bitmesine makul süre tanı ve iki platformun sonucunu tek kontrolde al. Zorunlu kontrolleri tamamla. Aynı commit'in değişmeyen sonuçlarını veya başarılı iş günlüklerini tekrar getirme.
- Arşiv, önbellek, ağırlık ve uzun koşu günlüklerini yerelde tut. Sohbette dosya yolu, koşu kimliği, sonuç özeti ve gerektiğinde ilgili hata bölümünü paylaş.

## Kod, veri ve deney standartları

- Kod, sembol, modül ve yapılandırma anahtarları anlaşılır İngilizce, ekip belgeleri Türkçe ve UTF-8 olsun. Python arayüzlerini tiplerle belirt. Birim, matris şekli, sıralama ve hata davranışını sözleşmede açıkla.
- Küçük saf fonksiyonlar ve gerektiğinde tipli kayıtlar kullan. Veri okuma, model, eğitim, arama, ölçüm ve UI sınırlarını koru. Ortak mantığı tek yerde tut. Yeni bağımlılık ve soyutlamayı ölçülebilir ihtiyaçla gerekçelendir.
- Deney ayarları tek doğrulanan yapılandırmadan gelsin. Mutlak kullanıcı yolu, cihaz, seed ve başarı sayısı gömme. `pathlib` ile Windows ve Linux uyumunu koru. Bağımlılık değişikliğini `pyproject.toml` ve `uv.lock` ile birlikte incele.
- Hatalarda aşama, güvenli anahtar, beklenen ve gözlenen değer ile çözüm önerisi ver. Sessiz örnek düşürme, sahte metrik üretme ve başarısız koşuyu başarılı gösterme. Günlüklere görüntü, kişisel yol, sır veya erişim anahtarı yazma.
- Ham veri, özel görsel, arşiv, model, ağırlık, önbellek, geçici yükleme, sanal ortam ve büyük koşu dizinlerini Git dışında tut. Güvenilir kaynak, lisans, özet ve yeniden üretim yolunu sürümle. Onaylı ve kişisel veriden arındırılmış küçük raporları seçerek izle.
- Eğitim, validation ve test ayrımını kimlik bazında koru. Ortalama, model ve normalizasyon istatistikleri yalnız izin verilen eğitim bölümünden gelir. Model veya hiperparametre seçimini test üzerinden yapma. Gerçek sorgu kimliğini sıralamaya verme. UI ve rapor ortak arama yolunu kullansın.
- Her deney için seed'leri, kod sürümünü, etkin ayarları, kilit/veri/split/model özetlerini, cihazı, ham tahminleri ve hesaplanan metrikleri ilişkilendir. Eski koşu üzerine yazma. Referans değerlerini uygulamada sonuç veya test eşiği olarak kullanma.
- Davranışı, lisansı, veri protokolünü veya mimariyi etkileyen kararı `docs/decisions/NNNN-short-name.md` içinde bağlam, seçenekler, gerekçe, sonuç ve onayla kaydet. Önceki kararı yeni kayda bağla. Referansla çelişen önemli değişiklik için kullanıcının onayını bekle. Durum bilgisini karar dosyasına kopyalama.

## Birleşim öncesi doğrulama

Mevcut araçları önce depodan doğrula. Aşağıdaki komutlar ilgili altyapı kurulduğunda geçerlidir. Eksik araçları çalışmış gibi raporlama.

| Değişiklik | Gerekli kontrol |
|---|---|
| Belge veya plan | Bağlantılar, benzersiz kimlikler, bağımlılıkların varlığı ve döngüsüzlüğü, sahiplik, durum toplamları, faz dizini ve yüzde. Kod değişmediyse model eğitimi gerekmez. |
| Python | `uv lock --check`, `uv run --locked ruff format --check .`, `uv run --locked ruff check .`, `uv run --locked mypy src`, `uv run --locked pytest` ve değişen giriş noktaları için ek kontroller. |
| Veri, model veya arama | Sentetik olumlu ve olumsuz örnekler, hedefli entegrasyon, sızıntı ve sayısal parite. Gerçek performans iddiası için yetkili gerçek koşu kanıtı gerekir. |
| Demo veya dağıtım | Katalog ile gerçek rapor paritesi, dosya erişimi, oturum ayrılığı, çevrimdışı açılış ve ilgili platformda uçtan uca kontrol. |

Son kontrolde `git diff --check`, `git diff --cached --check` ve `git status --short --branch` ile kapsamı gözden geçir. CLI seçenekleri, yapılandırma, belgeler ve testlerin birbiriyle tutarlı olmasını sağla.
