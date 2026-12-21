# Ders hedefi ve başlangıç kapsamı

**Dayanak** Öğrenci proje talebi ve [referans teknik tasarım](../../NiVe1303_Teknik_Tasarim.md). Dersin resmî rubriği çalışma alanında bulunmadığından aşağıdaki öğrenme ölçütleri proje talebinden çıkarıldı.

| Gösterilecek beceri | Teslimdeki kanıt |
|---|---|
| Hazır modelden temsil çıkarma | NiVe1303 görüntülerinden dondurulmuş araç OSNet-AIN ile 512 boyutlu özellikler ve doğrulanmış ön işleme |
| Kendi sinir ağımızı eğitme | Öğrencilerin uyguladığı MLP, örnekleme ve SupCon kaybı. Koşu ayarları, kayıp eğrisi ve model kaydı |
| Öğrenmenin etkisini ölçme | Aynı sorgu ve galeride A (hazır), B (merkezlenmiş), C (eğitilmiş başlık). Gerçek tahminlerden Rank-1 ve Rank-5, hata örnekleri ve tekrar komutları |
| Sonucu kullanılabilir biçimde sunma | Yerel karşılaştırmalı demo, GitHub rehberi, kısa akademik rapor ve sunum |

## Eğitim yaklaşımı

**Çalışma varsayımı** Öğrencilerin etiketli veriyle eğittiği 164.352 parametreli MLP, dersin öğrenilebilir bileşen beklentisini karşılar. Bu yaklaşım omurga ile öğrenci katkısının etkisini ayrı ölçmeyi ve CPU'da kontrollü deneyleri mümkün kılar. Rubrik uçtan uca omurga eğitimi isterse kaynak maliyeti ile değerlendirme planı yeniden ele alınır.

## Referanstan alınan ürün sınırı

- Sorgu, tek aracı içeren gece fotoğrafıdır. Etiketli testte galeride karşılığı bulunur.
- Sorguyla aynı görüntü kodundaki galeri kareleri elenir. Bir araç için en yüksek puanlı uygun kare temsilci seçilir. Ekranda en fazla beş farklı kimlik yer alır.
- Sorgu kimliği sıralama tamamlandıktan sonra ölçümde kullanılır. Haricî fotoğraf için yalnız görsel benzerlik sunulması öngörülür. Açılma ve saklama koşulları ayrıca değerlendirilir.
- Canlı takip, araç tespiti, plaka okuma ve galeride bulunmayan araçları otomatik reddetme çekirdek kapsamın dışındadır.

Kullanıcı NiVe1303 ana kapsamının korunmasını ve farklı ışık koşullarının yalnız ek değerlendirme olarak ölçülmesini teyit etti. [NiVe1303 deney kararı](0002-protocol.md) · [Gece ve gündüz deney kararı](0005-day-night.md)
