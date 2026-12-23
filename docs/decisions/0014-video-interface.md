# Kamera görünümü ve sonuç kartı

Kullanıcı büyük kamera görüntüleri, fareyle yakınlaştırma, harita, sessiz oynatıcı ve yaklaşık üç saniyelik tarama istedi. [Video V2](0013-video-v2.md) seçimden sonra aday, benzerlik ve giriş zamanını sağlıyor.

Kontroller görüntünün altında yer alır. Her kamera kendi hızını, zamanını ve yakınlaştırmasını tutar. Görüntü ve araç kutuları aynı katmanda ölçeklenir. Tıklama konumu bu katmanın ekrandaki sınırlarından hesaplanır.

Eşleşme isteği taramayla birlikte başlar. Hareket azaltma tercihi açıksa yanıt hazır olduğunda doğrudan gösterilir. Seçim değiştiğinde eski yanıt geçersiz olur. Kartta gösterilen yüzde, kosinüs benzerliğinin 100 ile çarpılmış değeridir. Güçlü adayda **O ana git** ilk kareyi duraklatır. **Geçişi oynat** iki kayıt arasındaki geçişi sırayla oynatır.

Harita, RoundaboutHD kamera yerleşimindeki yaklaşık 620 metrelik bağlantıyı şematik gösterir. Çizim ve hareket tarayıcıda yerel çalışır. Konum verisi gerektirmez.

Sonraki düzenlemede kullanıcı üst menünün, bağımsız harita sayfasının ve sürüm etiketinin kaldırılmasını istedi. Geçiş çizimi, eşleşme kartında kullanılıyor. Kullanıcı isteğiyle örnek kare düğmesi de kaldırıldı. Örnek araca sol oynatıcının zaman çubuğundan ulaşılır.

Görsel referanslar [Better Colors](https://www.ui-skills.com/skills/jakubkrehel/better-colors), [Nice BG](https://21st.dev/@notskyzzer/components/nice-bg), [Video Player](https://21st.dev/@chetanverma16/components/video-player) ve [Card](https://21st.dev/@kavikatiyar/components/card-8). Mevcut HTML, CSS ve JavaScript ile OKLCH renkleri, noktalı arka plan ve animasyonlu sonuç kartı uygulandı.
