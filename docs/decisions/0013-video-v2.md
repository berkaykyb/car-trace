# V2 ile kamera geçişi ve son ölçüm

Kullanıcı ilk sıradaki aracı iyileştirmeyi, ardından videoyu ve nihai sonucu ölçmeyi onayladı. [Model V2](0012-rank1-validation.md) 512 boyutlu tek araç temsili üretir. [Önceki gösterimde](0011-recorded-camera-demo.md) çıkıştan sonraki 90 saniyede en yüksek skorlu araç her zaman gösteriliyordu.

## Kamera geçişi

Kamera başına bağımsız izlerin her birinden en çok sekiz kare seçilir. Alanı görüntü kenarında dörtte bire indirerek puanla. En iyi puanın dörtte birinin altını ele. Kalan kareleri zaman sırasıyla sekize kadar gruba bölüp her grupta en yüksek puanlı kareyi al. Böylece aracın dönüşü sırasında farklı anlar temsil edilebilir. Kamera açısı doğrudan ölçülmez. V2 çıktılarının ortalamasını birim uzunluğa getir.

İlk beş dakikada soldan sağa doğrulanabilen 53 geçişin süreleri 23,9–40,5 saniyeydi. Bu kayıtlara özgü 20–65 saniye aralığı seçildi. Aralık içindeki izleri kosinüs benzerliğiyle sırala. İlk skor 0,75'in altındaysa veya ikinci adayla fark 0,08'in altındaysa kutu gösterme. İlk yarıdaki doğru ve yanlış aday skorlarına bakılarak belirlenen bu eşikler olasılık ifade etmez.

İkinci yarıyı bu sabit kurallarla değerlendir. Sağ kamerada doğru karşılığı bulunan geçişler için ilk sıra başarısını, bütün sol izler için öneri kapsamını ve gösterilen yanlışları say. Önce tahminleri üret. Sonra ortak etiketleri kare ve 0,1 piksele yuvarlanan kutu koordinatlarıyla bağla. Bir izde karelerin yarısından çoğu aynı kimliği doğrulamalı. Kararı doğrulanamayan önerileri ayrıca say. İki yarı aynı kayda aittir ve araçlar zaman sınırını geçebilir.

## NiVe1303

[Seçilen V2 tarifi](../../configs/experiments/rank1.selected.yaml) ve tam eğitimdeki seed 42 ağırlığı hem videoda hem resmî sorgularda kullanılır. Testte [kilitli kataloglar](0007-final-evaluation.md), farklı görüntü kodu filtresi ve araç başına en yüksek benzerlik kuralı geçerlidir. V2 ölçümü ayrı bir koşu dizinine yazılır. Test sıralamasına süre ve video eşikleri uygulanmaz. Sonuçlar üzerinden yeniden ayar yapılmaz.

[Oynatıcı ve sonuç kartı](0014-video-interface.md) bu sonuçları iki kamera ile birlikte gösterir.
