# Tek araç seçimi için Model V2

Kullanıcı, kamerada tek araç işaretlendiği için Rank-1 önceliğini ve Model V2 deneylerini onayladı. [İlk seçim](0008-validation-run-plan.md) Rank-5 önceliğiyle yapıldı. [Nihai protokol](0007-final-evaluation.md), V1 ağırlığı ve [video demosu](0011-recorded-camera-demo.md) korunur.

## Karar

[Deney ayarları](../../configs/experiments/rank1.yaml) eski grid-01 eğitim bütçesini ve doğrulama ayrımını kullanır. Yalnız NiVe1303 eğitim bölümünde 563 araçla öğren, 140 ayrı aracın 532 sorgusunda değerlendir. Fit ortalaması, örnekleme ve AdamW ayarları sabit kalır. Her tarifi 42, 73 ve 101 ile sıfırdan eğit. 300. adımda üç tohumun ortalama Rank-1 değerini, eşitlikte Rank-5 değerini, yine eşitse yapılandırma sırasını kullan. Eksik deney varsa seçim yapma.

- MLP'nin ara katmanı 256 kalır. Çıkışı 512 yapmak bu darboğazı kaldırmaz. Bu yüzden 512 girdiden doğrudan 128, 256 ve 512 çıktıya öğrenilen doğrusal katmanı da karşılaştır.
- Ek bir 512 boyutlu doğrusal katmanı birim matrisle başlat. Bu katman ilk güncellemeden önce merkezlenmiş OSNet özelliklerini korur. Eğitimde bütün ağırlıkları değişebilir.
- SupCon ile aynı gruptaki en düşük benzerlikli pozitif ve en yüksek benzerlikli negatifi kullanan triplet kaybını ayrı dene. Kosinüs benzerliğinde kayıp, sıfır ile negatif skor eksi pozitif skor artı 0,2 arasındaki büyük değerin grup ortalamasıdır. Kendi görüntüsü pozitif sayılmaz.

Resmî test veya video üzerinden seçim yapılmaz. Deneyin galeri boyutu ve görüntü alanı farklı olduğu için doğrulama kazancı test veya video kazancı sayılmaz. Kayıtlı test reçetesi aynı kaynak ağacını gerektirdiğinden deney aracı ayrı tutulur.

[Doğrulama sonucu](../../reports/rank1.md) ile seçilen tek tarifi [ayrı bir kayıtta](../../configs/experiments/rank1.selected.yaml) sabitle. Video hazırlığı için demo tohumunu V1'den al. Tüm eğitim kimlikleriyle ortalamayı yeniden hesapla, doğrulama ağırlıklarını taşımadan sıfırdan eğit ve kaydı yükleyince aynı temsilin üretildiğini kontrol et.
