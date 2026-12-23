# Car Trace V2 · Sunum ve ölçüm sonuçları

**NiVe1303 resmî testinde model, 2.887 sorgunun 1.843'ünde doğru aracı ilk sıraya yerleştirdi.** Önceki sürüme göre 313 ek isabet var. İki ölçümde de eğitim tohumu 42.

| NiVe1303 | V1 | V2 | Fark |
|---|---:|---:|---:|
| Rank-1 | 1.530 / 2.887 · %53,00 | 1.843 / 2.887 · %63,84 | +10,84 yüzde puan |
| Rank-5 | 2.386 / 2.887 · %82,65 | 2.481 / 2.887 · %85,94 | +3,29 yüzde puan |

Her fotoğrafı 11.778 görüntülük galeride aradık. Sorguyla aynı görüntü kodunu eledik ve 600 araç kimliğinin her birinden en yüksek skorlu görüntüyü aldık. V2 önceki 508 hatayı düzeltti, 195 eski isabeti kaybetti. Araç bazında 2.000 yeniden örneklemeyle Rank-1 farkının %95 güven aralığı +9,06 ile +12,74 yüzde puan.

Model seçimi için 140 araçlık geliştirme galerisinde üç eğitim tohumunun ortalaması %80,89'du. Resmî testte farklı araçlar ve daha büyük bir galeri kullanıldı. [Model seçimi](rank1.md)

## Sınıfta gösterim

1. [Yerel oynatıcıyı](http://127.0.0.1:7866) aç. **Örnek aracın göründüğü ana git** ile soldaki 00:14,1 anında sol alttaki büyük araca tıkla. **Geçişi oynat** ile aracın çıkışını ve 00:55,7'de sağ kameraya girişini izle. İki kutu aynı araca ait. Kosinüs benzerliği 0,954.
2. Hata örneği için solda 05:19,7 civarında görüntünün sol kenarından çıkan aracı seç. Model 06:07,3'te giren farklı bir araç öneriyor. Seçilen aracın sağ kameradaki geçişi aslında daha önce, 04:23,0'da başlamış. Bu örnek, sürüş yönü değiştiğinde yalnız sonraki geçişlere bakmanın sınırını gösteriyor.

Sunumda şöyle anlatabilirsin. “Her araç için birkaç kare alıyoruz. OSNet görüntüyü 512 sayıyla ifade ediyor. Eğittiğimiz katman, birbirine benzeyen farklı araçları ayırmak için bu sayıları yeniden ağırlıklandırıp birleştiriyor. İkinci kamerada uygun zamanda görünen araçlarla karşılaştırıyoruz. İlk iki sonuç çok yakınsa sistem seçim yapmıyor.”

## İki kameradaki ölçüm

İki adet 10 dakikalık RoundaboutHD kaydında sol kamerada 244, sağ kamerada 262 iz var. Kutu konumları kayıt etiketlerinden geliyor. Model kameralar arasındaki eşleştirmeyi yapıyor. Mevcut oynatıcı kaydın tamamından önceden hazırlanan özellikleri kullanıyor. Zaman aralığı ve eşikler ilk beş dakika incelenerek belirlendi. İkinci yarı aynı kaydın sonraki bölümüdür. [Video kuralları](../docs/decisions/0013-video-v2.md)

| Sol kameradan çıkış | Doğrulanabilir geçişlerde Rank-1 | Öneri / sol iz | Doğru | Yanlış | Doğrulanamadı |
|---|---:|---:|---:|---:|---:|
| İlk 5 dakika | 51 / 53 | 52 / 117 | 49 | 3 | 0 |
| Son 5 dakika | 41 / 42 | 44 / 127 | 41 | 1 | 2 |
| Tümü | 92 / 95 | 96 / 244 | 90 | 4 | 2 |

Ortak kimlikleri kare ve kutu konumlarıyla sonradan doğrulayabildiğimiz 221 sol ve 177 sağ iz var. Bunların 95 sol izinde aynı araç sağ kameraya daha sonra girdi. 95 geçişin tamamı 20–65 saniyelik aralığa düştü. Eşik uygulanmadan önce ilk aday 92 kez doğruydu. Eşik 5 geçişte öneriyi engelledi ve 90 doğru eşleşme ekrana geldi.

Bütün sol izlerin %39,34'ünde öneri gösterildi. Kalan 148 seçimde aday yoktu veya benzerlik ve fark eşikleri sağlanmadı. Ters yöndeki geçişler, kaydın bitmesi ve eksik ortak etiketler yüzünden her aracın sonraki kamerada doğrulanabilir bir karşılığı bulunmuyor.

## Yeniden üretim

[Demo kurulumu](../docs/demo.md) ve [eğitilmiş ağırlık](rank1.md#demo-ağırlığı) hazırken proje kökünde çalıştır. Mevcut sonuçları korumak için her tekrarın çıktı yolunu değiştir.

```sh
uv run --locked python -m tools.evaluate_video --output runs/video-v2-01
uv run --locked python -m tools.evaluate_v2 --output runs/official-v2-42
```

Video kodu `37dd240`, model kaydı `runs/rank1-v2-demo-42/head.pt`. Resmî ölçümde [V2 değerlendirme aracı](../tools/evaluate_v2.py) SHA-256 özeti `d6029b431ad03d8ba148e9326df2fe4dc25c42ffffec8a058ac84beffc064ae8`. Her iki çalıştırıcının özeti `summary.json` içinde. Resmî sıralar ve ilk beş aday `ranks.csv` ile `predictions.csv` dosyalarında. 14.435 adayda sıra, farklı görüntü kodu, tekil araç ve skor sırası doğrulandı. Model, özellik ve katalog özetleri yerel koşu kayıtlarında saklanır.
