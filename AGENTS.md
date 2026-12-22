# Car Trace • Geliştirici ve yapay zekâ çalışma kuralları

Bu dosya her oturum için çalışma yöntemini belirler. Görev, sahiplik, engel, tamamlanma ve sıradaki işler yalnız [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) içinde tutulur. Geçmiş sohbet, kişisel not ve yerel dosyalar ortak durum kaydı yerine kullanılamaz.

## Her oturumda izlenecek sıra

1. Bu dosyanın tamamını oku. Kullanıcının bu oturumda yetki verdiği kapsamı belirle. Yalnız inceleme veya planlama istenmişse uygulama ve kurulum başlatma.
2. Kök dizindeki teknik tasarımı incele. Beklenen ad `Car_Trace_Teknik_Tasarim.md`, ilk incelemedeki kaynak [NiVe1303_Teknik_Tasarim.md](NiVe1303_Teknik_Tasarim.md). Tek mevcut referansı kullan. İkisi de varsa sürüm ve içerik farklarını denetle. Çelişkiyi çözmeden etkilenen kararı uygulama. Referansı izinsiz değiştirme veya çoğaltma.
3. [Yol haritasını](PROJECT_ROADMAP.md) üst özetten ilgili fazların DoD ölçütlerine kadar oku. Sahiplik tablosuna, bağımlılıklara ve son devir kayıtlarına bak. [Teknik değerlendirmeyi](TEKNIK_DEGERLENDIRME.md) öneri olarak kullan. Varsa kabul edilen `docs/decisions/` ve `docs/protocol/` kayıtlarını incele.
4. Gerçek dosya ağacını, ilgili kaynakları, testleri, yapılandırmayı, kilidi ve dokümanları incele. Planlanan dizinleri var sayma.
5. Git kökünü, aktif dalı, yerel değişiklikleri, uzaktaki dal bağlantısını ve son commit'leri kontrol et. Başlangıç için `git rev-parse --show-toplevel`, `git status --short --branch`, `git branch -vv`, `git log -5 --oneline`, `git diff` ve `git diff --cached` kullan. Depo veya commit yoksa bunu belirt. Git kurulumuna yalnız ilgili görev yetkiliyse geç.
6. İlgili kapalı görevleri gerçek davranış, test, karar ve kanıtla karşılaştır. Eksik yerel büyük dosya tek başına kusur sayılmaz. Manifest ve üretim yolunu denetle. Doğrulanmış tutarsızlıkta geçmişi koruyarak görevi yeniden aç, bağımlı işleri incele.
7. İlgili görevlerin engellerini ve ön koşullarını denetle. Uzak durum görev için gerekliyse son doğrulanmış commit'i kontrol et.
8. Kullanıcının belirttiği görevi veya yetkilendirilmiş sıradaki uygun işi seç. Eksik bağımlılığı atlama. Bağımsız çalışmaya devam et. Görev kimliği yoksa önce kapsamı, kabul ölçütünü ve bağımlılıkları yol haritasına ekle.
9. Görevi aşağıdaki yerel Git akışına göre üstlen. En küçük tutarlı değişikliği uygula. Mevcut API'leri ve kullanıcıya ait çalışmayı koru.
10. Değişikliğe uygun kontrolleri çalıştır. Hata varsa nedenini araştır, düzelt ve tekrar sına. Çalıştırılamayan kontrolü gerekçesiyle açıkça belirt.
11. Yalnız uygulanan, doğrulanan ve kabul edilen işleri işaretle. Gerekli test eksikse görev açık kalır. Engeli, çözüm koşulunu ve devralınabilir sonraki adımı yaz.
12. Yol haritasının kurallarına göre görevleri ve fazları yeniden say. Yüzdeyi, aktif fazları, hazır görevleri, son değişiklikleri ve teknik borçları aynı değişiklikte güncelle.
13. Teknik kararı gerekçesiyle kaydet. Devir geçmişine dosya, test komutu ve sonucu, PR veya commit, gerekiyorsa run ve manifest referansını ekle. Üretilmemiş bir commit kimliği yazma.
14. Son diff ve izlenecek dosyaları gözden geçir. Türkçe özette görev kimlikleri, değişiklik, doğrulama, açık risk, commit/push durumu ve uygulanabilir sonraki işleri bildir.

## Yerel Git akışı

- Yeni işe geçmeden önce dalı, durumu ve son commit'leri denetle. Uzak değişiklikleri almak gerektiğinde güncel main ile yalnız fast-forward eşitle. Kirli çalışma ağacındaki kullanıcı değişikliklerini koru.
- Doğrulanmış her anlamlı adımın sonunda kapsamı küçük bir yerel commit oluştur. Belge ve kod işleri aynı yaklaşımı izler. Görev kimliğini ve doğrulama sonucunu gerektiğinde yol haritasına ekle.
- Conventional Commits kullan. Commit başlığı kısa, anlaşılır İngilizce ve emir kipinde olsun.
- PR ve uzak depoya gönderim için kullanıcının açık isteği gerekir. Git geçmişini yeniden yazma veya yıkıcı temizlik yapma.
- Tamamlanma işaretini, ilgili değişikliği ve doğrulama kaydını aynı commit'te tut.

## Sohbet bağlamı ve araç çıktıları

- Oturum başlangıcındaki zorunlu kontrolleri yap. Görevle ilgili bölümleri ve kaynak dosyalarını hedefli oku. Daha önce incelenen bir dosyayı, güncelliğini etkileyen bir değişiklik varsa yeniden aç.
- Bağımsız aramaları ve kontrolleri birlikte çalıştır. Diff için önce değişen dosyaların özetini al, ardından ilgili bölümleri incele. Başarılı testlerde komutu, sonucu ve test sayısını özetle. Hata varsa ilgili dosya, satır ve kısa hata bölümünü getir.
- Değişiklik için gereken kontrolleri yerelde çalıştır. Başarılı günlükleri tekrar getirme. Değişmeyen bir sonucu yeniden denetleme.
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

## Commit öncesi yerel doğrulama

Mevcut araçları önce depodan doğrula. Aşağıdaki komutlar ilgili altyapı kurulduğunda geçerlidir. Eksik araçları çalışmış gibi raporlama.

| Değişiklik | Gerekli kontrol |
|---|---|
| Belge veya plan | Bağlantılar, benzersiz kimlikler, bağımlılıkların varlığı ve döngüsüzlüğü, sahiplik, durum toplamları, faz dizini ve yüzde. Kod değişmediyse model eğitimi gerekmez. |
| Python | `uv lock --check`, `uv run --locked ruff format --check .`, `uv run --locked ruff check .`, `uv run --locked mypy src`, `uv run --locked pytest` ve değişen giriş noktaları için ek kontroller. |
| Veri, model veya arama | Sentetik olumlu ve olumsuz örnekler, hedefli entegrasyon, sızıntı ve sayısal parite. Gerçek performans iddiası için yetkili gerçek koşu kanıtı gerekir. |
| Demo veya dağıtım | Katalog ile gerçek rapor paritesi, dosya erişimi, oturum ayrılığı, çevrimdışı açılış ve ilgili platformda uçtan uca kontrol. |

Son kontrolde `git diff --check`, `git diff --cached --check` ve `git status --short --branch` ile kapsamı gözden geçir. CLI seçenekleri, yapılandırma, belgeler ve testlerin birbiriyle tutarlı olmasını sağla.
