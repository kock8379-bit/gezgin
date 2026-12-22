# Haftalık paylaşım videoları

**20 Aralık 2026: maskotun adı artık ACUN (eskiden Kadir).** Metinlerde "Merhaba, ben Acun!" denir; açıklamalarda "Acun" yazılır. Dosya/kod adlarındaki `kadir` (kadir_ekle.py, `"kadir": true`, kadir-kutuphane) değişmez, yalnız görünen/duyulan ad Acun'dur.

**16 Aralık 2026'dan itibaren bütün paylaşım videoları KADİR'Lİ olur** (maskot Kadir anlatır; aşağıdaki "Kadir" bölümü).
Instagram otomatik paylaşımı DURDURULDU (Meta kısıtlaması); kullanıcı elle paylaşır. Her gün öğlen "Günlük paylaşım videosu"
görevi `video/reklamlar.json`'daki sıradaki `"kadir": true` videoyu kullanıcıya gönderir.

## Bir videonun yayına girmesi
1. `paylasim-videolari` dalına `gezgin-<f>.mp4` olarak ekle (dal ayrı; main'e video koyma).
2. `video/reklamlar.json`'a ekle:
   `{"f": "reklam-rota-<id>", "t": ["Rota: …", "Route: …"], "tur": "rota|zaman|ozellik", "hd": "dal", "kalite": "temiz", "paylas": {"tr": "<açıklama + hashtag>"}}`
   Açıklama: ilk cümle merak uyandırsın, "kaydet / gönder" çağrısı, site linki "(link bio'da)", 5–7 hashtag.
3. **`kalite: "temiz"` yalnız şu kontrollerden geçtiyse:** `python3 tools/kalite.py <mp4>` → TAMAM;
   ebur128 bütünleşik ses −20…−16 LUFS, tepe < −1 dBFS; `python3 tools/video/dinle.py <mp4>` (faster-whisper)
   metni doğru okusun; kare tablosunu (ffmpeg fps=1/4, tile) gözle kontrol et: yazı taşması, yanlış foto, boş kare yok.

## Ağ kısıtları (sandbox)
- Ulaşılır: tile.openstreetmap.org, routing.openstreetmap.de, nominatim, images.unsplash.com, github releases, HuggingFace.
- **Wikimedia (Commons/upload) sandbox'tan 429 verir: zorlama, aşmaya çalışma.** Fotoğrafları GitHub Actions indirir (aşağıda).
- Overpass sandbox'tan kapalı: bina verisini Actions indirir.

## Seslendirme + veri: tek Actions çalışması
1. `tools/ses/<ad>.txt` yaz: her bölüm `# reklam-<kısa-ad>-<n>` satırıyla başlar, altında okunacak metin.
   Sayıları yazıyla değil rakamla yazabilirsin; "gezginharita nokta kom" yaz (".com" yanlış okunur).
2. `tools/video/istek.json` yaz (fotoğraflar + bina kutuları; biçim `video_veri.py` başında).
3. Commit + push, sonra:
   `gh api -X POST repos/kock8379-bit/gezgin/actions/workflows/tanitim.yml/dispatches -f ref=main -f "inputs[betik]=tools/video/video_veri.py" -f "inputs[metin]=tools/ses/<ad>.txt" -f "inputs[diller]=tr"`
   (tanitim.yml'de concurrency var: aynı anda tek çalışma; biri bitmeden yenisini başlatma.)
   "Sosyal medya paketi" adımının failure vermesi normaldir (mp4 yok); artifact yine yüklenir.
4. `gh run download <run-id> -R kock8379-bit/gezgin` → `cekim-ses/*.wav`, `cekim-veri/*.jpg|json`, `cekim-veri/bina-*.json`.
5. TTS'in eklediği WAV başlığı ve sondaki ~0,16 sn cızırtı artık `tools/tts.mjs` içinde kesiliyor; ayrıca KESME (konuşma kırpılır).
   Yine de her wav'ın son 0,3 sn'sine bak (10 ms RMS > 0,3 bir patlama varsa kes). Sonra `dinle.py` ile her parçayı dinle;
   yanlış okunan kelime varsa cümleyi değiştirip yeniden seslendir.
gh GraphQL kapalı: `gh release download`, `gh run view` yerine REST (`gh api …`) veya `gh run download` kullan.

## KADİR (maskot anlatıcı) — bütün videolarda zorunlu
- Ses: `inputs[ses]=Fenrir` ve metin dosyasının İLK satırı:
  `!stil: On yaşında, meraklı ve neşeli bir erkek çocuk gibi oku; heyecanlı, gülümseyen, tatlı ve anlaşılır bir sesle, acele etmeden; bağırma`
  Bölüm adları `# kadir-<kısa-ad>-<n>`. Metin Kadir'in ağzından, birinci tekil şahıs ve samimi: "Merhaba, ben Kadir! Bugün seni …'e götürüyorum."
  Kapanış: "Haritası ve yol tarifi gezginharita nokta kom'da. Hadi, birlikte yürüyelim!" Örnek: `tools/ses/kadir-rota-sultanahmet.txt`.
- Önce videoyu normal yöntemle (rota3d / zaman / özellik betiği) Kadir'in sesiyle üret; sonra Kadir'i sağ alta ekle (render beklemez,
  hazır hareket kütüphanesini paylasim-videolari dalındaki `kadir-kutuphane-v1.zip`'ten indirir):
  rota: `python3 tools/video/kadir_ekle.py <video.mp4> <çıktı.mp4> --rota /home/claude/v/<id>`
  zaman/özellik: `python3 tools/video/kadir_ekle.py <video.mp4> <çıktı.mp4> --haritasiz`
  Kadir yürüyerek gelir, el sallar, her durakta zıplayıp fotoğrafı gösterir, sonda haritayı açar; ağzı sese göre oynar.
- Kadir sağ altta durur (x 588–1100, y 1062–1702); en alttaki lisans/kredi satırı açık kalır. Videonun alt-sağına önemli yazı koyma.
- reklamlar.json kaydına `"kadir": true` ekle; dosya adı `gezgin-reklam-kadir-<id>.mp4`, `f`: `reklam-kadir-<id>`.
- Özel 3B sahneler (tamamen Blender, ör. `tools/3d/galata_sahne.py` + `galata.py` Galata Kulesi modeli) elle yapılır; haftalık görev bunları üretmez.

## Rota videosu (3B harita + fotoğraf)
1. Rota sitede olmalı (`rota/kaynak/<id>.json`). istek.json: `fotolar` = `{"ad": "<id>-<n>", "wiki": <duraktaki wiki>}` her durak için; `binalar` = `{"ad": "<id>", "bbox": "güney,batı,kuzey,doğu"}` (duraklar ±0.004 enlem / ±0.005 boylam).
2. Metin: `# reklam-r<kısa>-0` açılış (kanca: "herkes X yapıp gidiyor, asıl Y …"), `-1…-N` her durak 1–2 cümle (yalnız doğrulanmış bilgi), `-(N+1)` kapanış ("kaydet, … gönder; haritası ve yol tarifi gezginharita nokta kom'da").
3. `python3 tools/video/hazirla_rota.py <id> <artifact>/cekim-veri` → `/home/claude/v/<id>/` (rota, karolar, foto+derinlik, video.json taslağı).
   Kırpılmış sesleri `ses/0.wav … ses/<N+1>.wav` olarak koy.
4. `video.json`'u doldur: `ust` ("SEMT · N DURAK"), `baslik_html` (vurgulu kelime `<em>`), `alt` ("1,6 km · … · ücretsiz"),
   her durak `yer` (kısa üst etiket) ve `alt` (≤38 karakter vurucu bilgi), `ozel` (OSM adında geçen kelime → yükseklik m; ör. büyük cami 40–50).
5. Önce kareler: `python3 tools/video/rota3d.py /home/claude/v/<id> kareler 1.5 3 9 <orta>` → `out/k_*.jpg`'ye bak
   (başlık okunuyor mu, iğneler ekranda mı; değilse `gen` = [dx, dy, mesafe, eğim, açı] ve `az` ile oyna).
6. Tam çıktı: `python3 tools/video/rota3d.py /home/claude/v/<id>` (~7–9 dk) → `out/gezgin-reklam-rota-<id>.mp4`. Kontrolleri yap.

## Zaman videosu (dün ve bugün)
Kaynak: `zp-noktalar.json` (eski fotoğrafın çekildiği nokta; `src`/`src2` eski görsel, yıl) ve aynı yerin bugünkü fotoğrafı (`wiki`).
Örnek betik: `ornek/zaman_reklam_ayasofya.py` (Ayasofya için yazılmıştı; yolları ve yazıları kendine göre değiştir).
Kurgu önerisi (25–35 sn): kanca ("X'in önündesin… 130 yıl önce burası nasıldı?") → eski foto (yıl etiketi) →
bugünkü foto ile kaydırmalı geçiş → "Gezgin'de aç, 📷 Aynı noktadan çek" → son kart. Eski ve yeni fotoğrafın kredisi son kartta.
**Yalnız aynı yapının DIŞ görünüşlerini eşleştir** (iç mekân gravürü + dış fotoğraf eşleme yok).

## Özellik videosu
Sitedeki bir özelliği canlı ekran çekimiyle anlat: Eski adlar (farklı şehir), Yürüyüş rotaları, Gizli cennetler, Gezgin pasaportu, Gezgin AI, kartlı ana sayfa.
Örnekler: `ornek/ozellik_ekran_cekimi.py` (Playwright ile telefon ekranı karesi alma) ve `ornek/ozellik_reklam_eskiadlar.py` (kareleri seslendirmeyle videoya dönüştürme).
Ekran çekimlerinde API çağrılarını taklit et (örnekte `gezgin-api` route ile `{}`); panel adresini asla gösterme.
**Ekşi Sözlük adı hiçbir videoda geçmesin** (eski ekran görüntüleri dahil).

## Genel kurallar
- 1080×1920, 30 fps, H.264 CRF 18 veryfast, AAC 192k. 25–60 sn.
- Bilgi doğruluğu: her yıl/sayı/kişi WebSearch/WebFetch ile doğrulanmış olsun; emin değilsen söyleme.
- Telif: yalnız Commons'taki özgür lisanslı görseller (yazar + lisans son kartta) veya kendi ekran çekimlerimiz. Ünlü kişi fotoğrafı yok.
- Yeni workflow dosyası ekleme; gizli anahtar yazma.


## UYDU GİRİŞİ (21 Ara 2026)
`python3 tools/video/uydu_giris.py <lat> <lon> /tmp/uydu.mp4 --sure 5.5` → Avrupa'dan şehre inen 1080x1920 uydu yakınlaşması (Sentinel-2 cloudless 2016, EOX, CC BY 4.0; karolar /home/claude/uydu-karo önbelleğinde, ilk seferde ~10 dk iner). Videonun başına 4,3 sn olarak eklenir (xfade 0,3 sn, hafif rüzgâr sesi) ve uydu bölümünde künye yazılır: "Uydu: Sentinel-2 cloudless 2016 by EOX (CC BY 4.0) · Copernicus Sentinel verisi". 2017+ katmanları ticari olmayan lisanslı: KULLANMA.
Kendi haritamızın renkleri canlandı (harita_ciz.py), gökyüzü açık mavi, vinyet hafif (rota3d.py), binalar pastel (uc.py).


## GECE HARİTASI (22 Ara 2026, deneme)
`python3 tools/video/harita_ciz.py <klasör> --gece` → koyu lacivert, sade harita; binalar tek tip lacivert-gri, ağaç yok, koyu gökyüzü (harita.gece). Kullanıcı onaylarsa varsayılan yapılacak.
`harita_uydu.py` (Sentinel zemini) denendi: yakın plan için çok bulanık, KULLANMA (yalnız uydu_giris.py uzaktan iniş için).


## VİDEO STİLİ (22 Ara 2026'dan itibaren VARSAYILAN): FOTO + MİNİ HARİTA
video.json `"stil": "foto"` (hazirla_rota.py artık bunu yazar): duraklarda 3B harita uçuşu YOK; tam ekran fotoğraf (yavaş yakınlaşma, durak arası yumuşak geçiş), sol altta yuvarlak mini harita (rota ilerler, aktif durak kırmızı, nabız atan konum). Kullanıcı kutu binalı haritayı "amatör ve çirkin" buldu: 3B haritalı stili KULLANMA.
Tam akış: 1) uydu_giris.py (4,3 sn) → 2) canlı Acun girişi (vidIQ MiniMax H3, 8 sn, 48 kredi, referans imageId 550e3b22-57be-4cd6-bca6-5c7a332dde5f, başlık yazıları drawtext) → 3) rota3d.py (foto stili) + kadir_ekle.py --haritasiz, ilk bölüm (Acun'un "Merhaba" cümlesi) canlı Acun ile değiştirilir. Birleştirme komutu: bu dosyanın geçmişindeki Kilitbahir örneği (xfade 0,3 sn, ses 4 sn gecikmeli).
Acun adı TTS'te bazen yanlış okunur: "Merhaba! Ben Acun." yaz, 2 kopya üret, whisper ile kontrol et, doğrusunu seç.
