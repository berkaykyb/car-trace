# OSNet CPU özellik çıkarımı

Özgün `vehicle-reid-0001` ONNX ağırlığını `artifacts/models/osnet_ain_x1_0_vehicle_reid.onnx` yoluna koy. Model 8.836.743 bayt ve beklenen SHA-384 değeri [teknik tasarımda](../NiVe1303_Teknik_Tasarim.md) kayıtlıdır. [Ağırlık dosyası](https://storage.openvinotoolkit.org/repositories/open_model_zoo/public/2022.1/vehicle-reid-0001/osnet_ain_x1_0_vehicle_reid.onnx) · [Model kartı ve MIT bildirimi](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html)

Önce kodlayıcının tek CPU çağrısını denetle.

```sh
uv run --locked python -m nive verify-encoder
```

Komut resmî ağırlığı, CPU FP32 tercihini ve sentetik bir RGB görüntüsünden alınan 512 değerli çıktıyı doğrular. Yerel tekrarda iki çıktı arasındaki en büyük mutlak fark 0 bulundu. Modelin çalışma grafiğinde giriş dört dinamik eksenli. Uygulama bu girişi model kartında belirtilen 1 × 3 × 208 × 208 biçimine sabitler. İlk giriş tüketicisi OpenVINO'nun MVN düğümüdür. Dış ön işleme, tasarımdaki RGB, bilinear yeniden boyutlandırma ve 0–255 FP32 değerlerini kullanır.

NiVe1303 mevcutsa ilk eğitim görüntülerinden bir örnek üret.

```sh
uv run --locked python -m nive encode-sample --split train --limit 8 --output artifacts/features/train-sample.npz
```

NPZ, normalizasyon öncesi `X` matrisi, `names` anahtarları ve JSON manifesti içerir. Örnek çıktı bir önbellek veya başarım sonucu olarak kullanılmaz. Önceki deneyin ham vektörleri bulunamadığı için referansla sayısal parite henüz ölçülmedi.

## Tam bölüm için önbellek

Arşiv doğrulandıktan sonra eğitim ve test özelliklerini ayrı oluştur.

```sh
uv run --locked python -m nive extract-features --partition train
uv run --locked python -m nive extract-features --partition test
uv run --locked python -m nive verify-features --partition train
```

Varsayılan çıktılar `artifacts/features/train.npz` ve `artifacts/features/test.npz`. İkinci dosya hem sorgu hem galeri satırlarını içerir. Satır anahtarları katalog sırasına bağlı. Manifest, arşivi ve sıralı anahtarları modelin SHA-384 değeri, ön işleme sözleşmesi, FP32 CPU profili ve OpenVINO sürümüyle ilişkilendirir.

`extract-features` uyumlu önbelleği tekrar kullanır. Uyuşmazlıkta mevcut dosya korunur. Yeni koşu için `--cache` ile farklı bir hedef verilebilir. `verify-features` model açmadan arşiv kimliğini, satırları ve önbellek özetini denetler. Gerçek arşiv yerelde bulunmadığı için tam bölüm üretimi bekliyor. Resmî OSNet ile sentetik iki satırın kaydedilip geri okunması doğrulandı.

Tam çıkarımda en fazla dört CPU isteği bir arada yürür. Kapasite `--requests` ile 1–16 arasında ayarlanabilir. Bir grup farklı sırada tamamlansa da her sonuç katalogda kendine ayrılan satıra yazılır. Resmî ağırlıkla dokuz sentetik görüntüde eşzamansız ve tekil çıktılar arasında en büyük mutlak fark 0 bulundu. Tam veri üzerindeki süre henüz ölçülmedi. [OpenVINO istek kuyruğu](https://docs.openvino.ai/2026/api/ie_python_api/_autosummary/openvino.AsyncInferQueue.html)
