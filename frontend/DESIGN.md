# Chess Scout

Oyuncu ararken tek ana eylem analizi başlatmak. Sonuçta önce kimlik ve beş ölçüm, ardından sekmeler ve ayrıntılar gelir. Gerçek rapor gelmeden skor gösterilmez.

- Zemin #12110F, alanlar #1D1C19, ayırıcı #37342E. Ana metin #F5F1E8, ikincil #B6B0A5. Pirinç #E3B973 eylem ve seçimleri belirtir. Başarı ve hatada simge veya metin de kullanılır.
- Arayüz Manrope, başlık vurgusu italik Georgia, sayılar sabit genişlikli. 16 px gövde, 14 px alan etiketi, 12 px üst etiket. Boşluklar 4 px tabanlı. İçerik en çok 1160 px. Etkileşim alanları en az 44 px, klavye odağı görünür.
- Masaüstünde arama ve 3B at yan yana, dar ekranda form öncelikli. Rapor ikili sütunlardan tek sütuna iner. Sadece sekme satırı yatay kayar.
- Metin ve sayılar kısa bir girişle görünür. Azaltılmış hareket tercihinde doğrudan son değer gösterilir. Radar iki seriyi çizgi tipleriyle ayırır ve sayısal tablo sunar.
- UI UX Pro Max ile sports analytics dashboard dark, radar comparison, shadcn tabs ve Next.js dynamic imports sorguları kullanıldı. HeroUI değerlendirmesi sonrası tek bileşen tabanı olarak shadcn/ui seçildi.

## 3B satranç taşı

Özel modellenmiş at (public/knight.glb) Three.js ile çizilir. Kırmızı köşe renk kanalı girintilerdeki gölgeyi, yeşil kanal pirinç şeritleri kodlar. Işıklar ve zemin knight-scene.ts içinde tanımlanır. Kısa açılış hareketinden sonra taş imlece veya yatay sürüklemeye tepki verir. Bırakıldığında başlangıç açısına döner.

İlk yüklemede, WebGL 2 yokken ve azaltılmış hareket tercihinde aynı modelin sabit görüntüsü (public/knight.webp) kullanılır. Taş sayfa dışında kaldığında veya hareket bittiğinde çizim durur.
