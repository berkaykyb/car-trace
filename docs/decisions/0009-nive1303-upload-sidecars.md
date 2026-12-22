# NiVe1303 v1 yükleme yan dosyaları

Resmî arşivde `test/gallery` altında 95 adet `.jpg.baiduyun.uploading.cfg` dosyası bulundu. Her birinin aynı dizinde karşılık gelen JPEG'i var. Bunlar JPEG kataloğuna girerse resmî 11.778 galeri görüntüsünün sayımı ve okuması bozulur.

- **Seçenekler.** Bütün JPEG dışı dosyaları yok saymak beklenmeyen arşiv içeriğini gizler. Yalnız gözlenen son eke ve aynı dizindeki JPEG eşleşmesine göre dışlamak, diğer geçersiz dosyaları reddetmeye devam eder.
- **Karar.** Eşleşen yükleme yan dosyaları katalog dışında tutulur ve veri kabulü özetinde ayrı sayılır. Arşivin SHA-256 denetimi bütün dosyaları kapsar. JPEG kataloğunun sırası, kimlikler ve görüntü doğrulaması korunur.
- **Kanıt.** Resmî ZIP'te 17.070 eğitim, 2.887 sorgu ve 11.778 galeri görüntüsü doğrulandı. Sentetik test tanınan yan dosyayı, eşleşmeyen yan dosyayı ve bilinmeyen bir uzantıyı kapsar. [Veri kabulü](../data.md)
