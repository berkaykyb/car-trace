# NiVe1303 v1 arşivini doğrulama

1. Yayıncı sayfasından `NiVe1303.zip` dosyasını indir. Tek arşivi veya toplu indirme ZIP'ini `data/raw/NiVe1303.zip` yoluna koy. Terminal otomatik indirmesi 403 dönerse dosyayı tarayıcıdaki indirme seçeneğiyle al. [NiVe1303 v1](https://data.mendeley.com/datasets/42wv2svztx/1)
2. Proje kökünden çalıştır.

   ```sh
   uv run --locked python -m nive validate-data --decode
   ```

Başka bir dosya yolu için `--archive` kullan. Komut iç arşivin SHA-256 özetini, bölüm ve araç sayılarını, eğitim/test ayrıklığını ve sorgu başına farklı kodlu eşleşmeyi denetler. `--decode` her JPEG'i çözer ve okuma sırasında ZIP CRC kontrolünü çalıştırır. Ham arşiv ile tek fotoğraf çıktıları Git dışında kalır.

Katalog eğitim için bir satır dizisi, sorgu ve galeri için ortak ikinci satır dizisi üretir. Her dizide arşivde ilk görülen bölüm/kimlik grubu sırası korunur. Grup içi sıra ayrı `default_rng(42)` üreteçleriyle karıştırılır. Gruplardan sırayla birer görüntü alınır. Önceki deneyin `names` dosyası elde olmadığı için birebir satır paritesi sonraki karşılaştırmada denetlenir. Üretilen düzen `split-archive-order-round-robin-v1` kimliği ve katalog özetiyle kaydedilir.

Sentetik iç ve dış ZIP'ler CI testlerinde kullanılır. 329.691.972 baytlık resmî arşivin özeti eşleşti ve 31.735 JPEG çözüldü. Galeride eşleşen JPEG'i olan 95 Baiduyun yükleme yan dosyası görüntü kataloğunun dışında kalır ve `excluded_upload_sidecars` alanında sayılır. Galerideki tanınmayan veya JPEG'i bulunmayan yan dosyalar kabulü durdurur. [Yan dosya kararı](decisions/0009-nive1303-upload-sidecars.md)
