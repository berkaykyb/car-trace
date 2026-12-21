# Aday sıralaması ve metrikler

Arama, normalize edilmiş sorgu ve galeri vektörlerini yalnız aynı yöntem ve dönüşüm kimliğinde karşılaştırır. NiVe1303'te sorguyla aynı görüntü kodunu taşıyan bütün galeri kareleri elenir. Bir araçtan birden fazla uygun kare kalırsa skoru en yüksek olan kare temsilci olur.

Eşit araç skorunda küçük sayısal kimlik önce gelir. Aynı araca ait eşit fotoğraf skorunda ilk galeri satırı seçilir. Aday listesi en fazla beş farklı araç içerir. Değerlendirme için `k=None` ile tam liste alınır. Galerinin fiziksel sırası eşit kareler için kullanılan sıradır.

Gerçek sorgu kimliği, arama tamamlandıktan sonra değerlendirme modülüne verilir. Bu modül Rank-1, Rank-5, ortalama ters sıra (MRR), CMC eğrisi ve görüntü kodu kırılımlarını hesaplar. Araç başına eşit ağırlıklı oran da sorgu başına ağırlıklı orandan ayrı verilir. Sıra kaydı eksikse, aynı sorgu iki kez geldiyse veya doğru araç tam listede yoksa ölçüm durur.

Testlerde aynı kodun elenmesi, tekrar eden araçların birleştirilmesi, sayısal kimlik eşitliği ve NumPy sonucunun bağımsız arama döngüsüyle uyumu doğrulanır. Resmî ONNX ağırlığıyla sentetik görüntülerden sıralama ve özet üretildi. NiVe1303 deneyinin gerçek Rank-1 ve Rank-5 değerleri tam arşiv ve eğitim koşusu tamamlandığında üretilecek.
