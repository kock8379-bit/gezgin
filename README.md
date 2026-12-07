# Anadolu Rehberi

Bulunduğun ya da gideceğin yerdeki tarihi yerleri, müzeleri ve konserleri harita üzerinde mesafeleriyle gösteren web sitesi.

**Site:** https://kock8379-bit.github.io/gezgin/

- Konuma göre ya da şehir/semt aramasıyla keşif
- Tarihi yerler, müzeler ve seçilen tarihteki konserler
- Şehir rehberleri (İstanbul, Kapadokya, İzmir & Efes, Ankara, Mardin, Safranbolu)
- Gezi listesi ve Google Haritalar rotası
- Türkçe / English

Veriler: OpenStreetMap, Vikipedi, Ticketmaster.

## Konser listesi

Konserler `events.json` dosyasından gelir. Bu dosyayı GitHub Actions (`.github/workflows/concerts.yml`) her gün Ticketmaster'dan yeniler; ziyaretçilerin anahtar girmesi gerekmez.

Kurulum: developer.ticketmaster.com'dan ücretsiz bir anahtar al, depoda **Settings → Secrets and variables → Actions → New repository secret** ile `TM_KEY` adıyla kaydet, sonra **Actions → Konser listesini güncelle → Run workflow** ile ilk listeyi oluştur.

## Testler

Sayfanın açıldığını ve aramanın çalıştığını kontrol eden tarayıcı testleri `tests/` klasöründedir. Dış servisler (Nominatim, Overpass, Vikipedi) sahte yanıtlarla değiştirilir, bu yüzden internet bağlantısına bağlı değildir. Her push ve pull request'te GitHub Actions'ta otomatik çalışır.

Yerelde çalıştırmak için (Node.js ve Python 3 gerekir):

```
npm ci
npx playwright install chromium
npm test
```

## Yorumlar

Ziyaretçiler her yerin kartında ve her şehir sayfasının altında yorum yazabilir. Yorumlar [Giscus](https://giscus.app/tr) ile bu deponun **Discussions** bölümünde saklanır; ayrı sunucu ya da ücret yoktur. Yorum yazmak için GitHub hesabıyla giriş gerekir, bu da spam'i büyük ölçüde engeller. Bir yorumu silmek, gizlemek ya da bir tartışmayı kilitlemek için depodaki **Discussions** sekmesini kullanın.

Kurulum (bir kez):

1. Depoda **Settings → General → Features** altında **Discussions** kutusunu işaretleyin.
2. **Discussions** sekmesinde kalem simgesiyle yeni bir kategori açın: adı `yorumlar`, biçimi **Announcement** (yeni tartışmayı yalnızca site açabilsin).
3. https://github.com/apps/giscus adresinden **Install** deyin ve yalnızca `gezgin` deposunu seçin.
4. https://giscus.app/tr sayfasında depo adını yazıp kategori olarak `yorumlar`'ı seçin; çıkan koddaki `data-category-id` değerini `comments.js` içindeki `categoryId` alanına yazın.

`categoryId` boşken yorum alanı sitede hiç görünmez.

## Şehir sayfaları

Her şehir rehberinin arama motorları için ayrı bir sayfası var (ör. `/istanbul/`). Bu sayfalar, `sitemap.xml` ve ana sayfanın altındaki şehir bağlantıları `data.js`'teki rehber verisinden üretilir. Rehberleri değiştirdikten sonra şunu çalıştırıp çıkan dosyaları commit edin:

```
node tools/sehir-sayfalari.mjs
```
