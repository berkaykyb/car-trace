# Resmî test değerlendirmesinin giriş kilidi

F13.10, A/B/C aramasını ve değerlendirmesini tek komutta sunar. [Ana protokol](0002-protocol.md) geliştirme sırasında kimlik bazlı doğrulamayı, son ölçümde ise resmî sorgu ve galeriyi kullanır.

- **Seçenekler.** Yalnız bir CLI bayrağına dayanmak seçilen girdileri doğrulamaz. Sürümlü bir protokol dosyasındaki özetleri ölçüm girdileriyle karşılaştırmak aynı değerlendirmeyi yeniden kurmayı sağlar.
- **Kilit şeması.** UTF-8 YAML kökünde `schema_version` değeri `1`, `protocol_id` değeri `nive1303-final-cross-view-v1` olur. `evaluation` bölümü `archive_sha256`, `train_features_sha256`, `fit_sha256`, `query_sha256` ve `gallery_sha256` alanlarını taşır. İlk ikisi doğrulanmış kaynak ve eğitim önbelleği özetleridir. Son üçü sırayı koruyan katalog anahtar özetleridir. `projection` bölümünde `steps`, `linear` ve `center_inputs` bulunur.
- **Uygulama.** Test önbelleği bu girdiler doğrulandıktan sonra açılır ve eğitimle aynı kodlayıcı profiline sahip olmalıdır. C yalnız eşleşen eğitim merkezi, önbellek, mimari ve adımla yüklenir. Koşu kimliği, kilit dosyasının özetini taşıyan protokol kimliğiyle ilişkilendirilir. Tek sorgu ve toplu ölçüm aynı aday sıralayıcıyı kullanır.
- **Onay.** Bu sözleşme F13.10 kapsamındaki giriş denetimidir. Asıl reçete, tohumlar ve seçim kararı F14'te onaylanır. Temiz kod sürümü ile nihai eğitim ve ölçüm F15'te kaydedilir.
