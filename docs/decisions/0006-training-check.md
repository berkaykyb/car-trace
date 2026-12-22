# Küçük eğitim grubunda öğrenme kontrolü

F13.09, eğitim zincirinin küçük bir araç grubunda kaybı düşürebildiğini kontrol eder. Bu kontrolün girdisi [ana deney kararındaki](0002-protocol.md) kimlik bazlı geliştirme ayrımının `fit` bölümüdür.

- **Seçenekler.** Her adımda yeni bir örnek grubu seçmek çeşitliliği artırır, ancak adımlar arasında kayıp değişiminin yorumlanmasını güçleştirir. Sabit grup aynı örneklerle kayıp karşılaştırmasına izin verir.
- **Uygulama.** Sabit tohumla seçilen her araçtan farklı görüntü kodlu iki fotoğraf alınır. Ön işleme ortalaması bu gruptan hesaplanır. Aynı fotoğraflar her adımda kullanılır. Son adımın güncelleme öncesi kaybı hem ilk adımdan hem de tüm adaylara eşit olasılık veren `log(grup_boyutu - 1)` kaybından küçük olmalıdır. Bu ikinci denetim, yalnız görüntü kodunu ayıran özelliklerin kayıptaki düşüşle başarılı sayılmasını önler. Kayan nokta yuvarlamasını elemek için göreli `1e-6` ve mutlak `1e-8` toleransları kullanılır.
- **Sonuç.** İki karşılaştırma da geçerse çıktı `fit_learning_check` kimliğiyle ayarları, grup özetini ve kayıpları taşır. Aksi durumda komut başarısız olur. Doğrulama ve resmî test özellikleri, model kaydı ve performans sıralaması bu tanı akışına girmez.
- **Onay.** Geliştirme kapsamı yol haritasındaki F13.09 ile sınırlıdır. Deney protokolündeki model seçimi ve test ölçümü [ana karar](0002-protocol.md) üzerinden yürütülür.
