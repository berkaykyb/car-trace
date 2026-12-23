# İki kayıtlı kamerada araç eşleştirme

Kullanıcı, ilk kayıt üzerinde seçim yapmayı ve ikinci kayıtta eğitilmiş modelin otomatik eşleşmesini göstermeyi istedi. [Yerel arayüz kararı](0010-browser-ui.md) ve [kilitli model](0007-final-evaluation.md) bu gösterim için kullanılır.

Canlı akış ve bağımsız bir araç algılayıcısı eklemek yerine RoundaboutHD'nin kayıtları ve kare bazlı kutuları kullanılır. Kamera içindeki takip, yerel kutu dizileriyle oynatılır. Model, kutulardan alınan birden çok görüntüyü C temsiline dönüştürür ve her araç izinin ortalama temsilini normalize eder. Kamera 2'de en yüksek kosinüs benzerliğine sahip iz gösterilir. Kaynak araç kimliği kamera bazında anonimleştirilir ve eşleştirme hesaplamasına girmez. En benzer aday, doğrulanmış kimlik ya da kalibre edilmiş güven olarak sunulmaz.

Bu kayıtlar NiVe1303 eğitiminin ve resmî test ölçümünün dışında kalan nitel bir demodur. [RoundaboutHD](https://researchdata.bath.ac.uk/1574/)

Uzun gösterim, iki tam kaydı ters sırada oynatır ve kameralar arası ortak etiketler yerine her kameranın kendi `SCT_GT.txt` izlerini kullanır. İlk kameradan çıkışın ardından 90 saniye içinde ikinci kameraya giren adaylar sıralanır. Bu pencere gösterimde adayları aynı zaman aralığına sınırlar. Kamera içi kutular etiketlerden, kameralar arası karar yalnız C temsillerinden gelir.

Güncel [Video V2 kararı](0013-video-v2.md) kare seçimini, geçiş aralığını ve belirsiz sonuçları düzenler.
