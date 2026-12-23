# Model V2 · İlk sıradaki araç

[Resmî test ve iki kameralı demo sonuçları](rank1-final.md)

**Doğrulamada Rank-1 %74,31'den %80,89'a yükseldi (+6,58 yüzde puan).** Rank-5 %96,43'ten %96,68'e çıktı. Aynı 532 sorgu üç eğitim tohumuyla ölçüldü. Bunlar resmî test ve kamera sonuçlarından ayrı tutulmalı.

[Seçilen tarif](../configs/experiments/rank1.selected.yaml) 512 OSNet özelliğini yine 512 sayıya dönüştüren doğrusal bir katman kullanıyor. Eğitim başında her değer aynen geçiyor. Eğitim ilerledikçe katman, aynı aracın en az benzeyen görüntüsü ile ona en çok benzeyen başka aracı ayırmayı öğreniyor. Yalnızca eski MLP'nin çıktısını 512'ye genişletmek %75,19 verdi. Başarı artışı tek başına boyuta bağlanamaz.

## Üç tohumda karşılaştırma

Sütunlar yüzde cinsinden. SS, üç eğitim sonucunun örnek standart sapmasıdır. Her satır 300 adım kullanır. [Seçim kuralı](../docs/decisions/0012-rank1-validation.md) gereği sıralamada önce ortalama Rank-1 kullanıldı.

| Katman | Eğitim | 42 | 73 | 101 | Rank-1 ± SS | Rank-5 |
|---|---|---:|---:|---:|---:|---:|
| MLP 128 (V1) | SupCon | 74,25 | 73,68 | 75,00 | 74,31 ± 0,66 | 96,43 |
| MLP 128 | Triplet | 71,24 | 72,18 | 70,68 | 71,37 ± 0,76 | 93,73 |
| MLP 256 | SupCon | 76,88 | 75,19 | 75,00 | 75,69 ± 1,04 | 96,55 |
| MLP 256 | Triplet | 71,05 | 72,56 | 71,05 | 71,55 ± 0,87 | 93,55 |
| MLP 512 | SupCon | 76,50 | 75,19 | 73,87 | 75,19 ± 1,32 | 96,37 |
| MLP 512 | Triplet | 72,18 | 72,56 | 70,49 | 71,74 ± 1,10 | 93,61 |
| Doğrusal 128 | SupCon | 76,32 | 78,01 | 75,56 | 76,63 ± 1,25 | 96,37 |
| Doğrusal 128 | Triplet | 72,18 | 74,44 | 73,31 | 73,31 ± 1,13 | 94,30 |
| Doğrusal 256 | SupCon | 76,32 | 78,20 | 76,69 | 77,07 ± 0,99 | 96,87 |
| Doğrusal 256 | Triplet | 75,19 | 76,88 | 77,07 | 76,38 ± 1,04 | 95,43 |
| Doğrusal 512 | SupCon | 76,13 | 78,76 | 78,01 | 77,63 ± 1,36 | 96,87 |
| Doğrusal 512 | Triplet | 78,20 | 80,45 | 78,01 | 78,88 ± 1,36 | 96,30 |
| Birim matris 512 | SupCon | 76,69 | 79,70 | 78,20 | 78,20 ± 1,50 | 97,06 |
| **Birim matris 512 (V2)** | **Triplet** | **79,32** | **82,89** | **80,45** | **80,89 ± 1,83** | **96,68** |

Seed 42'de V1'in kaçırdığı 66 sorgu düzelirken daha önce doğru olan 39 sorgu yanlış oldu. Net 27 ek isabetle 395/532'den 422/532'ye çıkıldı. Üç tohumda toplam 210 kazanım, 105 kayıp var. V1'de ikinci sırada kalan 205 sonucun 130'u ilk sıraya geldi. Bu karşılaştırmada her sorgu üç kez yer alıyor.

## Yeniden üretim

Kaynak `d8dd5f9`, PyTorch CPU, [deney ayarları](../configs/experiments/rank1.yaml) ve [grid-01](../configs/experiments/grid.yaml). Eğitim verisindeki 563 araç ile doğrulamadaki 140 araç ayrı. 2.928 galeri görüntüsü kullanıldı. İlk modelin 1.596 sırası [eski deney](validation.md) ile birebir eşleşti. Bütün koşuların 300 kayıp değeri, ağırlık ve tahmin özetleri doğrulandı. İlk sıra ve ilk beş isabetleri kayıtlı sıralardan tekrar sayıldı.

```sh
uv run --locked python tools/rank1.py --output runs/rank1-v2-01
```

Her yeni deneme için boşta olan bir çıktı yolu kullan. `plan.json` SHA-256 özeti `19a9ad10606a56e5aa9702aea4814f7be66800407cf3b40889fd9ab3fc03678c`. [Seçim kaydı](../configs/experiments/rank1.selected.yaml) özgün `summary.json` özetini içerir. Koşu klasörlerindeki `C/ranks.csv`, `C/predictions.csv` ve `head.pt` yerelde kalır. 14 seçenek aynı doğrulama ayrımında karşılaştırıldığı için sonuç bağımsız bir genelleme ölçümü değildir.

## Demo ağırlığı

`ea3547d` sürümünde aşağıdaki komut 703 aracın 17.070 eğitim görüntüsünü kullandı. Seed 42 ile 300 adım sıfırdan eğitilen 512 × 512 katman yeniden yüklendi. Tüm eğitim satırlarındaki çıktılar birebir eşleşti. Ağırlık dosyasının SHA-256 özeti `f05b8fe3c663bc95c1e16e076737b32370de4a1a1bd899ecc2697987843427e5`.

```sh
uv run --locked python tools/rank1.py --fit-selected --output runs/rank1-v2-demo-42
```

`manifest.json` içinde `base_training` V1'den alınan başlangıç ayarlarıdır. Etkin katmanı ve kaybı `variant` belirler. Bu tarifte SupCon sıcaklığı kullanılmaz. `head.pt` dosyası yeni katmanı ve tam eğitim ortalamasını birlikte içerir. Eski 128 boyutlu video özellikleriyle doğrudan kullanılamaz.
