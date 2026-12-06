# Gezgin

Bulunduğun ya da gideceğin yerdeki tarihi yerleri, müzeleri ve konserleri harita üzerinde mesafeleriyle gösteren web sitesi.

**Site:** https://kock8379-bit.github.io/gezgin/

- Konuma göre ya da şehir/semt aramasıyla keşif
- Tarihi yerler, müzeler ve seçilen tarihteki konserler
- Şehir rehberleri (İstanbul, Kapadokya, İzmir & Efes, Ankara, Mardin, Safranbolu)
- Gezi listesi ve Google Haritalar rotası
- Türkçe / English

Veriler: OpenStreetMap, Vikipedi, Ticketmaster (isteğe bağlı).

## Testler

Sayfanın açıldığını ve aramanın çalıştığını kontrol eden tarayıcı testleri `tests/` klasöründedir. Dış servisler (Nominatim, Overpass, Vikipedi) sahte yanıtlarla değiştirilir, bu yüzden internet bağlantısına bağlı değildir. Her push ve pull request'te GitHub Actions'ta otomatik çalışır.

Yerelde çalıştırmak için (Node.js ve Python 3 gerekir):

```
npm ci
npx playwright install chromium
npm test
```
