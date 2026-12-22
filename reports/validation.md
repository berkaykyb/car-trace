# NiVe1303 doğrulama sonuçları · F14.04

**Seçilen hücre `grid-01`** · AdamW öğrenme oranı **0,001** ve SupCon sıcaklığı **0,07**. Üç tohumun 300. adımındaki ortalama Rank-5 değeri **%96,4286**. `grid-02` ile Rank-5 ortalaması tam eşit olduğu için seçimi ortalama Rank-1 belirledi. [Doğrulama protokolü](../docs/protocol/validation.md#seçim-sırası)

## Koşu denetimi

| Kayıt | Doğrulanan değer |
|---|---|
| Girdi | `nive1303-v1-validation.zip` |
| ZIP SHA-256 | `f5adcf0fabcd66043b2600b66292f38f03157b340f974e401ac79fbd78910c98` |
| Plan SHA-256 | `b209f6d7b2d98477108250184159b90b050a86ba34d03b1a77a430945c56e0bc` |
| Eğitim kaynak commit'i | `6cd7247330b67481eb3803ae3237c7106d924b25` |
| Doğrulama ayrımı | 563 eğitim aracı, 140 doğrulama aracı, 532 doğrulama sorgusu, 2.928 doğrulama galeri görüntüsü |
| Koşu kapsamı | Dört hücre × üç tohum. Her koşu için `grid-NN-seed-S-attempt-01` kaydı mevcut. |

`grid-progress.json` 12 koşuyu tamamlanmış gösteriyor ve başarısız koşu kaydı içermiyor. **Eksik veya uyuşmayan koşu bulunmadı.** ZIP, çıkış durumunu toplu ilerleme kaydıyla belgeliyor. Koşu başına sayısal çıkış kodunu veren ayrı `*-status.json` dosyaları pakette yer almıyor. İlk koşu `grid-01-seed-42-attempt-01` için diğer 11 koşudaki gibi ayrı çalıştırıcı günlüğü bulunmuyor. İlk koşunun manifesti, adım kayıtları ve değerlendirme çıktıları mevcut.

- Her `validation_run.json` dosyasını plan özeti, koşu ve deneme kimliği, arşiv ve özellik önbelleği özeti, kodlayıcı profili, kaynak commit, bağımlılık kilidi ve etkin eğitim ayarlarıyla karşılaştırdım. Kaynak commit'teki `grid.yaml` ve `uv.lock` özetleri planla eşleşti.
- Her `split.json` dosyasında eğitim, doğrulama sorgusu ve doğrulama galerisinin sayısını ve sıralı anahtar özetini yeniden doğruladım. Tüm görüntü anahtarları NiVe1303 eğitim bölümüne aitti. Eğitim ve doğrulama araç kimlikleri ayrık.
- Her `loss.csv` dosyasında 1–300 arasındaki adımlar ile sonlu kayıp ve gradyan değerlerini, her `validation.csv` dosyasında ise 30–300 arasında 30 adımlık on ölçümü kontrol ettim.
- A/B/C manifestlerindeki `ranks.csv` ve `predictions.csv` özetleri ile C manifestinin işaret ettiği ağırlık dosyası özeti eşleşti. Rank-1, Rank-5 ve MRR değerlerini sorgu sıralarından yeniden hesapladım. C'nin sonuçları 12 koşuda da `validation.csv` dosyasının 300. adımı, `C/metrics.json` ve `development.json` ile eşleşti.
- Denetim ZIP içindeki mevcut doğrulama kayıtları üzerinden yapıldı. Yeniden eğitim ve resmî test ölçümü yapılmadı.

## Tohum bazında 300. adım

Her satır aynı 532 sorgunun mikro ortalamasını gösteriyor. Rank-1 ve Rank-5 yüzde, MRR 0–1 aralığında verildi.

| Hücre | Tohum | Rank-1 (%) | Rank-5 (%) | MRR |
|---|---:|---:|---:|---:|
| grid-01 | 42 | 74,2481 | 96,2406 | 0,835488 |
| grid-01 | 73 | 73,6842 | 96,4286 | 0,832955 |
| grid-01 | 101 | 75,0000 | 96,6165 | 0,841516 |
| grid-02 | 42 | 73,8722 | 96,9925 | 0,832233 |
| grid-02 | 73 | 73,8722 | 96,0526 | 0,831342 |
| grid-02 | 101 | 73,4962 | 96,2406 | 0,833005 |
| grid-03 | 42 | 72,3684 | 95,1128 | 0,820398 |
| grid-03 | 73 | 73,6842 | 96,4286 | 0,833378 |
| grid-03 | 101 | 76,3158 | 96,8045 | 0,848817 |
| grid-04 | 42 | 73,4962 | 95,8647 | 0,828307 |
| grid-04 | 73 | 74,8120 | 96,0526 | 0,837415 |
| grid-04 | 101 | 75,5639 | 96,6165 | 0,847317 |

## Hücre bazında ortalama ve örnek standart sapma

Her hücre üç tohum içeriyor. Değerler aritmetik ortalama ± örnek standart sapma biçiminde. Standart sapmanın paydası `n − 1 = 2`. Rank değerlerinin standart sapması yüzde puan, MRR değerlerininki 0–1 ölçeğindedir. Yuvarlama yalnız gösterime uygulanmıştır.

| Seçim sırası | Hücre | Öğrenme oranı | Sıcaklık | Rank-1 (%) | Rank-5 (%) | MRR |
|---:|---|---:|---:|---:|---:|---:|
| 1 | grid-01 | 0,001 | 0,07 | 74,3108 ± 0,6601 | 96,4286 ± 0,1880 | 0,836653 ± 0,004398 |
| 2 | grid-02 | 0,001 | 0,10 | 73,7469 ± 0,2170 | 96,4286 ± 0,4973 | 0,832193 ± 0,000832 |
| 3 | grid-04 | 0,0003 | 0,10 | 74,6241 ± 1,0466 | 96,1779 ± 0,3913 | 0,837680 ± 0,009508 |
| 4 | grid-03 | 0,0003 | 0,07 | 74,1228 ± 2,0099 | 96,1153 ± 0,8883 | 0,834198 ± 0,014228 |

## Seçim gerekçesi

1. En yüksek Rank-5 ortalaması `grid-01` ve `grid-02` arasında tam eşit. İkisinin de üç tohumdaki toplam isabeti **1.539 / 1.596**.
2. Rank-1 ortalaması `grid-01` için **%74,3108** (1.186 / 1.596), `grid-02` için **%73,7469** (1.177 / 1.596). **0,5639 yüzde puan** farkla `grid-01` seçildi. Rank-5 standart sapması ve sabit hücre önceliği ölçütlerine geçilmedi.

Açıklayıcı karşılaştırma için sabit B yöntemi Rank-5'te **%93,9850** aldı. Seçilen hücrenin C−B ortalama Rank-5 farkı **+2,4436 yüzde puan**. MRR ve C−B farkı protokolde yorum için tutulur. F14.05–F14.07 kontrolleri seçilen ayarı üç tohumla kullanır. Nihai tarif onayı F14.09 kapsamındadır.

## Doğrusal 128 boyutlu başlık · F14.05

Doğrusal başlık üç tohumun tamamında MLP'den daha yüksek Rank-1 ve MRR verdi. Ortalama fark Rank-1 için **+2,3183 yüzde puan**, MRR için **+0,017767**. Birincil ölçüt Rank-5'te doğrusal başlık **%96,3659**, MLP **%96,4286** aldı. Doğrusal başlığın ortalama Rank-5 farkı **−0,0627 yüzde puan**. Kontrol sonucu doğrulama protokolündeki `grid-01` seçimini değiştirmiyor. [Kontrol deneylerinin protokolü](../docs/protocol/validation.md#seçim-sırası)

### Deney ayarları ve doğrulama

- `grid-01` ayarları, aynı eğitim ve doğrulama ayrımı, aynı özellik matrisi ve 42, 73, 101 tohumları kullanıldı. Eğitim reçetesinde yalnızca `linear` alanı değişti. Doğrusal başlık `512 → 128`, referans MLP `512 → 256 → 128`.
- Özellik matrisinin SHA-256 özeti `73f3a5017d48c252c7fba1b86f63f5ef1d791a75d4c79d4624bea22d4c426a0d`. `train.npz` dosyasındaki matris, arşiv, sıralı katalog ve kodlayıcı profili ilk ızgaranın kayıtlarıyla eşleşti. Yeni koşuların kaynak commit'i `f8dac2acb1cab6c84394738a9cd0b92f84ae97e3`. Eğitim kaynakları ve `uv.lock` önceki ızgarayla aynı.
- Dondurulmuş kontrol planının SHA-256 özeti `2cc9bae19a899b852c19ebd863c6847979caf29f2911fe8e86dcb15c2b4dc002`. Üç koşu da sıfır çıkış koduyla tamamlandı. 300 eğitim adımı ve 10 doğrulama kaydı doğrulandı. 300. adım değerleri sıralama dosyalarından yeniden hesaplandı.
- A ve B'nin aday kimlikleri, sıraları ve metrikleri önceki ızgarayla aynı. Benzerlik değerlerinde en büyük mutlak fark `1,79 × 10⁻⁷` oldu. Her karşılaştırma aynı 532 doğrulama sorgusunu kullandı.

Aynı ayarları yeniden üretmek için doğrulanmış eğitim önbelleğiyle her tohum için aşağıdaki komutu çalıştır. Her koşuya yeni bir çıktı dizini ver.

```sh
uv run --locked python -m nive train-dev --linear --seed 42 --split-seed 42 --validation-ids 140 --steps 300 --identities 64 --frames 4 --threads 2 --learning-rate 0.001 --weight-decay 0.001 --temperature 0.07 --validation-every 30 --checkpoint-every 30 --output runs/linear-seed-42-attempt-01
```

### Tohum bazında 300. adım

Rank-1 ve Rank-5 yüzde, eşleşmiş farkları yüzde puan. MRR 0–1 aralığında. Farklar aynı tohumda doğrusal başlık eksi MLP olarak hesaplandı.

| Tohum | Doğrusal Rank-1 (%) | Doğrusal Rank-5 (%) | Doğrusal MRR | MLP Rank-1 (%) | MLP Rank-5 (%) | MLP MRR | Δ Rank-1 (yp) | Δ Rank-5 (yp) | Δ MRR |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 76,3158 | 96,8045 | 0,852896 | 74,2481 | 96,2406 | 0,835488 | +2,0677 | +0,5639 | +0,017409 |
| 73 | 78,0075 | 95,8647 | 0,861525 | 73,6842 | 96,4286 | 0,832955 | +4,3233 | −0,5639 | +0,028570 |
| 101 | 75,5639 | 96,4286 | 0,848839 | 75,0000 | 96,6165 | 0,841516 | +0,5639 | −0,1880 | +0,007323 |

| Yöntem | Rank-1 ortalama ± örnek SS | Rank-5 ortalama ± örnek SS | MRR ortalama ± örnek SS |
|---|---:|---:|---:|
| Doğrusal başlık | 76,6291 ± 1,2516 | 96,3659 ± 0,4730 | 0,854420 ± 0,006479 |
| MLP (C) | 74,3108 ± 0,6601 | 96,4286 ± 0,1880 | 0,836653 ± 0,004398 |
| Doğrusal − MLP | +2,3183 ± 1,8922 | −0,0627 ± 0,5743 | +0,017767 ± 0,010628 |

Üç deneme `linear-seed-42-attempt-01`, `linear-seed-73-attempt-01` ve `linear-seed-101-attempt-01` kimlikleriyle kaydedildi. Kayıtlar ve ağırlıklar yerel `runs/f14-05-linear-control/` dizininde tutuluyor.
