# Car Trace

Car Trace, gece çekilmiş bir fotoğraftan aynı fiziksel aracı galeride bulmayı araştıran bir Deep Learning ders projesi. Hazır OSNet'i kendi eğiteceğimiz küçük bir sinir ağıyla karşılaştıracağız. Demo en fazla beş farklı araç adayı gösterecek.

- **Gece → gece.** Modeli NiVe1303'te eğitip gece galerisinde sınayacağız.
- **Gece → gündüz ve gündüz → gece.** Aynı modeli ek eğitim vermeden iki yönde sınamayı planlıyoruz. Bir yönde gece fotoğrafı, diğer yönde gündüz fotoğrafı sorgu olacak. İlk aday DN-348. [Deney planı](docs/decisions/0005-day-night.md)

## Nereden başlamalı?

| Merak ettiğin konu | Bakılacak yer |
|---|---|
| Arayüzü nasıl açarım? | `uv run --locked --extra demo python app.py --final --open` · [Demo rehberi](docs/demo.md#nihai-model-prototipi) |
| Şu anda ne yapıyoruz? | [Yol haritasının ilk bölümü](PROJECT_ROADMAP.md#güncel-durum) |
| Kapsam ve derste ne göstereceğiz? | [Ders ve kapsam kaydı](docs/decisions/0001-scope.md) |
| İlk tasarım ne öneriyordu? | [NiVe1303 teknik tasarımı](NiVe1303_Teknik_Tasarim.md) |
| Model ve deneyleri nasıl geliştireceğiz? | [Teknik değerlendirme](TEKNIK_DEGERLENDIRME.md) |
| Python ortamını nasıl kuracağız? | [Kurulum ve ilk test](docs/setup.md) |
| Veri ve model kaynakları nerede? | [Kaynak envanteri ve atıflar](docs/sources.md) |
| İlk çalışan komutlar neler? | [Veri doğrulama](docs/data.md) · [OSNet CPU denemesi](docs/models.md) |
| Adaylar ve doğruluk nasıl hesaplanıyor? | [Sıralama ve metrikler](docs/retrieval.md) |
| A, B ve C yöntemleri nasıl çalıştırılıyor? | [Doğrulama ve eğitim rehberi](docs/training.md) |
| Yeni geliştirici veya yapay zekâ oturumu nasıl devralır? | [Çalışma kuralları](AGENTS.md) |

Metin dosyaları UTF-8 ve LF kullanır. Windows toplu iş dosyaları CRLF kullanır. Veri, model ve koşu çıktıları yerel dizinlerde tutulur. Bunların kaynak ve sürüm bilgileri envanterde kayıtlıdır. 
