# The Book

Yazıları silinmiş kitap kapaklarından kitabın adını tahmin etme oyunu (kişisel prototip).

- Adres: https://yuzuakye.github.io/The-Book/
- Oyun: `index.html` (PWA: `manifest.webmanifest`, `sw.js`, çevrimdışı çalışır)
- Kapaklar: Open Library. Kapakların hakları yayınevlerine aittir; bu depo yalnızca kişisel prototiptir.
- `tools/remove_text.py`: RapidOCR ile yazıları bulur, LaMa ile siler.
- `tools/build_pwa.py`: oyun sayfasından PWA dosyalarını üretir.
