# Prototip arayüzünün çalışma ortamı

Kullanıcı yerel prototipin arayüzünü kolay bulunur ve çalıştırılır hâle getirmeyi, Rune uygunsa kullanmayı istedi. [İlk tasarım](../../NiVe1303_Teknik_Tasarim.md#8-etkileşimli-sunum) Python sıralayıcısını kullanan yerel bir tarayıcı demosu tarif ediyor.

Rune, Rust ile yazılan yerel ve web arayüzlerini destekliyor. Proje kendi kurulum rehberinde ön sürüm olduğunu belirtiyor ve sabit bir `dev` commit'i ile derleme öneriyor. Yerel Windows uygulaması ayrı bir derleme zinciri ve Python modeline bağlanacak bir arayüz gerektiriyor. [Rune kurulum rehberi](https://github.com/anomalyco/rune#add-it)

Bu prototip Gradio ile devam eder. Sunucu ve ekran dosyaları `ui/` içinde durur. `app.py --final --open` mevcut Python ortamında resmî kataloğu açar. Arayüz mevcut sıralayıcıyı kullanır ve resmî metrikleri protokol, dönüşüm, galeri ve sorgu kimliği doğrulandıktan sonra gösterir. [Resmî test kilidi](0007-final-evaluation.md) · [Demo rehberi](../demo.md)
