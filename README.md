# Gezgin

Bulunduğun ya da gideceğin yerdeki tarihi yerleri, müzeleri ve konserleri harita üzerinde mesafeleriyle gösteren web sitesi.

**Site:** https://kock8379-bit.github.io/gezgin/

- Konuma göre ya da şehir/semt aramasıyla keşif
- Tarihi yerler, müzeler ve seçilen tarihteki konserler
- Şehir rehberleri (İstanbul, Kapadokya, İzmir & Efes, Ankara, Mardin, Safranbolu)
- Gezi listesi ve Google Haritalar rotası
- Türkçe / English

Veriler: OpenStreetMap, Vikipedi, Ticketmaster (isteğe bağlı).

## Şehir sayfaları

Her şehir rehberinin arama motorları için ayrı bir sayfası var (ör. `/istanbul/`). Bu sayfalar, `sitemap.xml` ve ana sayfanın altındaki şehir bağlantıları `data.js`'teki rehber verisinden üretilir. Rehberleri değiştirdikten sonra şunu çalıştırıp çıkan dosyaları commit edin:

```
node tools/sehir-sayfalari.mjs
```
