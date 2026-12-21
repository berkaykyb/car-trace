# Gece ve gündüz fotoğraflarında aynı aracı bulma

Kullanıcı eşleştirmenin iki yönde de denenmesini istedi. Gece çekilmiş tek araç fotoğrafını gündüz galerisinde, gündüz çekilmiş bir fotoğrafı ise gece galerisinde arayacağız. Gündüz etiketi çekimin sabah yapıldığını tek başına göstermez.

| Yön | Sorgu | Galeri | Protokol kimliği |
|---|---|---|---|
| Gece → gündüz | Gerçek gece fotoğrafı | Gerçek gündüz fotoğrafları | `dn348_night_to_day` |
| Gündüz → gece | Gerçek gündüz fotoğrafı | Gerçek gece fotoğrafları | `dn348_day_to_night` |

## Veri kararı

| Veri | Deneydeki rolü |
|---|---|
| NiVe1303 v1 | Eğitim ve mevcut gece → gece ölçümü. Yalnız gece görüntüleri içerir. [Yayıncı kaydı](https://data.mendeley.com/datasets/42wv2svztx/1) |
| DN-348 | İlk dış test adayı. Yayında 148 test kimliği, 3.972 gece ve 10.121 gündüz fotoğrafı bildiriliyor. Daha küçük test kümesiyle başlamak kaynak maliyetini sınırlar. [Li vd., CVPR 2024, §1 ve Tablo 2](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Day-Night_Cross-domain_Vehicle_Re-identification_CVPR_2024_paper.pdf#page=2) |
| DN-Wild | İkinci aday. Yayında 712 test kimliği bildiriliyor. VERI-Wild 2.0 kökenli olduğu için erişim ve kullanım koşulları ayrıca değerlendirilir. [CVPR 2024 veri açıklaması](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Day-Night_Cross-domain_Vehicle_Re-identification_CVPR_2024_paper.pdf#page=2) · [VERI-Wild kaynak koşulları](https://github.com/PKU-IMRE/VERI-Wild#contactor) |

Yazarlar veri kümelerinin akademik araştırma için erişime açıldığını bildiriyor. `dn348.zip` dosya sayfası 22 Aralık 2026'da açıldı. Sayfa kontrolü arşivin indirilebilir içeriğini, boyutunu veya özetini doğrulamadı. Paket koşulları edinimde teyit edilir. Proje deposuna ham görüntü konulmaz. Rapor görseli kullanılacaksa kapsamını veri koşulları belirler. [Yazarların veri bağlantıları](https://github.com/chenjingong/DN-ReID/blob/main/data_path/data_path.txt) · [DN-348 arşiv sayfası](https://drive.google.com/file/d/1I7khNI6upkvZqJmhygQ2CQUlHzLGFEFO/view) · [Akademik kullanım açıklaması](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Day-Night_Cross-domain_Vehicle_Re-identification_CVPR_2024_paper.pdf#page=3)

## Ölçüm

1. **Modeli sabitle.** A hazır OSNet, B NiVe1303 ortalamasıyla merkezleme, C aynı ortalama ve NiVe1303'te eğitilen MLP. Üç yöntemi DN-348'i görmeden belirle. DN-348 üzerinde yeniden eğitim, ortalama/BatchNorm güncellemesi veya parametre seçimi yapılmaz.
2. **Her yön için sorgu ve galeriyi kur.** İki manifesti yayıncının DN-348 test bölümünden oluştur. Bir yönde sorgu olan görüntü kümesi diğer yönde galeri olur. Eşleşme referansı yayıncının araç kimliğidir. Kimliği veri kümesi adıyla birlikte tut. Her sorgunun karşı alanda en az bir etiketli eşleşmesi olduğunu denetle. Kapsama açığını iki yön için ayrı say ve sonuçtan önce çöz.
3. **Car Trace sıralamasını kullan.** Her yönde galeri tablodaki karşı ışık koşuluyla sınırlı. Uygun fotoğraflardan araç başına en yüksek kosinüs puanını al. NiVe1303'e özgü `N/S/EN/ES` filtresi bu protokollere taşınmaz. Kamera ve saat bilgisi varsa yalnız veri denetiminde kullanılır. Sıralama etiket, kamera veya zamandan özellik çıkarmaz.
4. **İki yönü ayrı raporla.** Yön başına Rank-1, Rank-5, MRR, sorgu paydası, galeri büyüklüğü ve C−B farkını ver. Aynı araçtan gelen tekrarları dikkate alarak eşleşmiş farkı kendi yönü içinde araç bazında değerlendir. Protokol kimliğini, veri özetini ve model kaydını ekle. Sorgu ve galeri sayıları farklı olduğundan tek bir ortalama skor iki yönü açıklamak için yetersiz kalır. Yayın tablosuyla kıyas yaparken eğitim verisi ve galeri sıralama biriminin farklı olabileceğini belirt.

Ölçüm yeni bir veri kümesine ve farklı ışık koşullarına birlikte geçişi kapsar. NiVe1303 ile arasındaki her puan farkını ışığa atfetmek mümkün değildir. Modelin ön eğitimindeki veri kaynakları tam doğrulanamazsa bunu sınırlılık olarak yaz. Veri erişimi doğrulanana kadar her iki yöndeki ölçüm görevi açık kalır.

Görevler ve kabul kanıtları [F23](../../PROJECT_ROADMAP.md#f23) bölümünde tutulur.
