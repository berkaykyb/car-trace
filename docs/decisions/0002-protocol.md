# NiVe1303 ana deneyinin değerlendirme kararı

Kullanıcı gece verisiyle eğitim ve gece galerisinde değerlendirme akışının korunmasını teyit etti. [Referans tasarım](../../NiVe1303_Teknik_Tasarim.md) veri ayrımı, sabit OSNet, A/B/C dönüşümleri ve arama kuralı için başlangıç sözleşmesidir.

- **Ana deney.** A hazır OSNet, B eğitim ortalamasıyla merkezlenmiş OSNet, C aynı merkezleme ve öğrencilerin eğittiği MLP. Aynı sorgu ve galeride birincil karşılaştırma C−B Rank-5 farkıdır. Rank-1 birlikte raporlanır. A ham temsili, B merkezlemenin etkisini gösterir.
- **Seçim ve son ölçüm.** Yeni ayarlar denenirse model seçimi yalnız resmî eğitim bölümünden ayrılmış, kimlik bazında ayrı doğrulama verisiyle yapılır. Eğitim ortalaması fit verisinden gelir. Seçim bitince ayarlar, tohumlar ve kaynak özetleri kilitlenir. Son eğitim tüm resmî train bölümüyle yapılır. Sonuçlar testten ayar seçmek için kullanılmaz.
- **Dış değerlendirme.** DN-348 her iki yönde yalnız test içindir. Sabit NiVe1303 modelleri, ortalaması ve kararları kullanılır. [Gece ve gündüz deney kararı](0005-day-night.md)
