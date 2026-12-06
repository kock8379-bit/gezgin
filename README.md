# Gezgin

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
