# Kaynak envanteri ve atıflar

## Referans deney kanıtları

| Kaynak | Çalışma alanındaki durum | Yeniden üretime etkisi |
|---|---|---|
| [NiVe1303 teknik tasarımı v1.0](../NiVe1303_Teknik_Tasarim.md) | Kök dizindeki referansın adı `NiVe1303_Teknik_Tasarim.md`. İlk talepte anılan dosya adıyla ayrı bir kopya bulunmadı. | Bildirilen ayarlar ve özet metrikler bu belgeden okunabiliyor. |
| `NiVe1303_Arac_Eslestirme.ipynb` | Dokümanda anılıyor. Depo kökündeki dosya ağacında bulunamadı. | Özgün satır sırası ve eğitim kodundaki varsayımlar doğrudan denetlenemiyor. |
| Özgün ortam kilidi ve makine kaydı | Referans sürümleri belgede. Kilit, CPU profili ve iş parçacığı kaydı bulunamadı. | Birebir ortam tekrarı doğrulanamıyor. |
| NiVe1303 v1 iç ZIP ve özgün araç ONNX | Yayın kaynakları aşağıda. Yerel arşiv ve ağırlık bulunamadı. Referans özet değerleri tasarımın 9. bölümünde. | Veri ve modelin gerçek dosya özetleri edinim sırasında kontrol edilir. |
| `train.npz`, `test.npz`, `nive_mlp.pt` | Yerel özellik deposu, ortalama ve eğitilmiş kayıt bulunamadı. | Vektör ve tahmin paritesi için bunlara veya yeniden üretime ihtiyaç var. |
| Eski aday sıraları, kayıp kayıtları ve tahminler | Tasarımda özet oranlar ve iki örnek yol var. Sorgu düzeyindeki dosyalar bulunamadı. | Eski koşuların hangi sorguları birlikte kazandığı veya kaybettiği belirlenemiyor. |

Yerel bulunabilirlik bu çalışma alanıyla sınırlı. Eski dosyalar elde edilirse kaynak, sürüm ve içerik özetleri kaydedilir.

## Lisans ve atıf

| Varlık | Durum | Belgede veya yayında yer alacak bilgi |
|---|---|---|
| NiVe1303 v1 | Yayıncı CC BY 4.0 bildiriyor. | Ruozheng Li (2026), *NiVe1303*, v1, Mendeley Data, [DOI](https://doi.org/10.17632/42wv2svztx.1) ve [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Uyarlanan görüntülerde yapılan değişiklik belirtilir. [Yayıncı kaydı](https://data.mendeley.com/datasets/42wv2svztx/1) |
| RoundaboutHD | University of Bath arşiv kaydında MIT lisansı belirtiliyor. | Yuqiang Lin, Sam Lockyer ve Starwit Technologies GmbH (2025), *RoundaboutHD*, University of Bath Research Data Archive, [DOI](https://doi.org/10.15125/BATH-01574). Demo kamera 01 ve 02'nin videolarını ve takip etiketlerini kullanır. [Yayıncı kaydı](https://researchdata.bath.ac.uk/1574/) |
| Hazır araç OSNet-AIN x1.0 ONNX | Open Model Zoo kartı özgün model için MIT lisansını gösteriyor. | Ağırlık kimliği `vehicle-reid-0001`, özgün kaynak ve Kaiyang Zhou telif bildirimi. Model kopyası dağıtılırsa MIT bildirimi ve metni birlikte verilir. [Model kartı](https://docs.openvino.ai/2023.3/omz_models_model_vehicle_reid_0001.html) · [Model kaydı](https://github.com/openvinotoolkit/open_model_zoo/blob/master/models/public/vehicle-reid-0001/model.yml) · [Özgün lisans](https://raw.githubusercontent.com/sovrasov/deep-person-reid/vehicle_reid/LICENSE) |
| Öğrenci kodu ve belgeleri | Proje lisansı henüz seçilmedi. | Ekip, dağıtım için kod lisansını ve üçüncü taraf bildirimlerini belirler. Model lisansının kapsamı özgün modeldir. |
| Ekran görüntüsü ve rapor görselleri | Kaynağa göre atıf değişir. | Veri kümesi karesi olan kartta veri atfı ve yapılan değişiklikler gösterilir. Kendi ürettiğimiz grafiklerde koşu kimliği belirtilir. Haricî fotoğraflar paylaşım veya sunum için ayrıca değerlendirilir. |

Mimari ve yöntem atfı için [OSNet](https://arxiv.org/abs/1905.00953) ve [SupCon](https://arxiv.org/abs/2004.11362) kullanılır.

## Gece ve gündüz test adayları

DN-348 ve DN-Wild, Li vd. tarafından CVPR 2024'te yayımlandı. Akademik araştırma erişimi makalede belirtiliyor. İndirme, veri sürümü ve kullanım koşulu kaydı [gece ve gündüz deney planı](decisions/0005-day-night.md) üzerinden izlenir. [Makale](https://openaccess.thecvf.com/content/CVPR2024/papers/Li_Day-Night_Cross-domain_Vehicle_Re-identification_CVPR_2024_paper.pdf#page=2) · [Resmî veri bağlantıları](https://github.com/chenjingong/DN-ReID/blob/main/data_path/data_path.txt)

## Yazılım bağımlılıkları

Doğrudan bağımlılıklar için ön lisans taraması, kurulan paketlerin metadatası ve yayımlanan lisans metinleri üzerinden yapıldı. Dağıtımda kilitli sürümlerin lisans dosyaları ve paket içi üçüncü taraf bildirimleri esas alınır.

| Paket | Lisans kaydı |
|---|---|
| NumPy | BSD 3-Clause. [NumPy lisansı](https://numpy.org/doc/stable/license.html) |
| OpenVINO, Gradio | Apache 2.0. OpenVINO bilgisi paket metadatasından, Gradio bilgisi kaynak deposundan. [Gradio lisansı](https://github.com/gradio-app/gradio/blob/main/LICENSE) |
| Pillow | Paket metadatasında MIT-CMU. |
| PyTorch | CPU paketi birden çok lisans ve üçüncü taraf bildirimi içeriyor. Kesin kapsam kurulan paketin lisans dosyalarında. |
| Matplotlib | Matplotlib lisansı ve paket içi bildirimler. [Matplotlib lisansı](https://matplotlib.org/stable/project/license.html) |
| PyYAML, mypy, pytest, Ruff | Kurulan paket metadatasında MIT. |
