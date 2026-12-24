# Araç eşleştirme demosu

## İki kameralı video demosu

Depo, hazır oynatma videolarını (`player-v4/`), takip etiketlerini ve eğitilmiş Model V2 ağırlığını içerir. Kurulumdan sonra proje kökünde aşağıdaki komutu çalıştır. [Video demosu](http://127.0.0.1:7866) açılır.

```sh
uv run --locked --extra demo python app.py --open
```

Windows'ta hazır sanal ortam ile `.venv\Scripts\python.exe app.py --open` da çalışır. `7866` kullanımdaysa komuta `--port 7867` ekleyebilirsin. (`--video` bayrağı uyumluluk için desteklenir.)

Sol panel kaynak kayıttaki Kamera 02, sağ panel kaynak kayıttaki Kamera 01 görüntüsünü oynatır. İkisi de 10 dakikadır. Sol oynatıcının zaman çubuğunu `00:14,1` civarına getir. İnce yeşil çerçeve içindeki araca tıkla. **Geçişi oynat** sol araç görüntüden çıkana kadar oynatır ve sağ kaydı modelin seçtiği adayın girişinden hemen önce başlatır. Her videoyu ayrı oynatabilir, duraklatabilir ve zaman çubuğundan sarabilirsin.

Fare tekerleği imlecin çevresini 5× büyütebilir. Yakınlaştırınca görüntüyü sürükle. Ölçek düğmesi ilk görünüme döner. İki oynatıcıda da beş saniye geri/ileri sarma, hız ve tam ekran kontrolleri var.

Seçimden sonra kameraların altındaki kart yaklaşık üç saniye boyunca geçişi canlandırır. **O ana git** sağ videoyu adayın ilk göründüğü karede durdurur. Örnekte `00:55,7` ve `%95,4` görünür; sarı aday kutusu bir kare sonra (`00:55,8`) belirir. Yüzde, görsel benzerliği ifade eder. [Arayüz kararı](decisions/0014-video-interface.md)

Kutular her kameranın kendi takip etiketlerinden gelir. Model V2, çıkıştan 20–65 saniye sonra diğer kameraya giren araçları karşılaştırır. Zayıf veya birbirine çok yakın sonuçlarda kutu göstermez. [Eşleştirme kuralları](decisions/0013-video-v2.md)

## Ham kaynaklardan yeniden üretim

`player-v4/` silinirse uygulama FFmpeg ve `data/demo/roundabouthd/` içindeki ham kayıtlarla önbelleği yeniden oluşturur. `tools.import_roundabout` aşağıdaki dosyaları yayıncının ZIP arşivinden çıkarır. [RoundaboutHD dosya yapısı](https://github.com/siri-rouser/RoundaboutHD#dataset-contents)

| Arşivdeki yol | `data/demo/roundabouthd/` içindeki dosya |
| --- | --- |
| `imagesc001/video.mp4` | `camera-01.mp4` |
| `imagesc002/video.mp4` | `camera-02.mp4` |
| `imagesc001/SCT/SCT_GT.txt` | `camera-01-tracks.txt` |
| `imagesc002/SCT/SCT_GT.txt` | `camera-02-tracks.txt` |
| `Multi_CAM_Ground_Turth.txt` | `Multi_CAM_Ground_Turth.txt` (video değerlendirmesi için) |

Doğrulanan [Aralık 2026 arşivi](https://huggingface.co/datasets/yl4300/RoundaboutHD/blob/c359eb9138359a6194e022764fd144c3ef8a2f23/RoundaboutHD.zip) 8.075.397.921 bayt. Yayıncının SHA-256 değeri `5ee8b3d46ad71e1623d83042c55e590200d33a569021adb91bc97a3db1c9b6e7`. İçe aktarma, çıkarılan dosyaları ZIP'in CRC kayıtlarına göre doğrular.

Video için `runs/rank1-v2-demo-42/head.pt` ve aynı klasördeki `manifest.json` gerekir. Ağırlığı sıfırdan üretme komutu [Model V2 raporunda](../reports/rank1.md#demo-ağırlığı) yer alır.

> Eski fotoğraf kataloğu ve statik HTML doğrulama önizlemesi projeden kaldırılmıştır.
