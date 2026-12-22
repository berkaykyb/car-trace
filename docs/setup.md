# Geliştirme ortamı

Hedef sistemler Windows x86-64 ve Linux x86-64. Varsayılan ortam CPU içindir. Python 3.12.16, `.python-version` dosyasında sabittir. Paketleri çözmek ve çalıştırmak için [uv 0.14.0](https://github.com/astral-sh/uv/releases/tag/0.14.0) kullanılır. Bu uv sürümünün dağıtım listesinde her iki hedefe uygun Python 3.12.16 paketi bulunur.

Proje kökünde kur ve test et.

```sh
uv sync --locked
uv run --locked pytest
```

Duman testleri, sentetik bir RGB görüntüsünü okur, OpenVINO ile küçük bir CPU modeli çalıştırır ve PyTorch'ta ileri ve geri geçişi doğrular. NiVe1303, DN-348 veya OSNet ağırlıkları gerekmez.

```sh
uv lock --check
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src
```

Demo bağımlılıkları gerektiğinde `uv sync --locked --extra demo` ile seçilir. `torch` yalnız resmî CPU paket kaynağından çözülür. Büyük veri ve model dosyaları ayrı aşamada edinilir. Veri ve model için [kaynak envanterine](sources.md) bak.

Kalite kontrolleri yerelde çalıştırılır. GitHub Actions üzerindeki Windows ve Ubuntu matrisi kaldırıldı. `ab4ce5e` sürümünde iki sistem de doğrulandı. [CPU kontrolleri](https://github.com/berkaykyb/car-trace/actions/runs/50901603064)

## Referans ortamdan fark

Teknik tasarım PyTorch 2.8.0 kullanmıştı. İlk paket taraması bu sürümde bilinen güvenlik sorunları gösterdi. Proje ortamı [resmî CPU paket dizinindeki](https://download.pytorch.org/whl/cpu/torch/) 2.16.0 sürümünü sabitliyor. Windows ve Linux paketleri için `uv audit --locked` bu kilitte bilinen bir açık raporlamadı. Veri ayrımı, model ve hedef metrikler aynı. Eski ve yeni sürümdeki araştırma sonuçları karşılaştırılırken bu ortam farkı koşu kaydına eklenir.
