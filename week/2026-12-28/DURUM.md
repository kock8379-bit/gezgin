# Hafta 2026-12-28 → 2027-01-03 — Durum (1. gün: 2026-12-23, 2. gün: 2026-12-24)

**TÜM VİDEOLAR TESLİM EDİLDİ (24 Ara 2026)** — 6+1 Tarihin Dipnotu, 6+1 Kapanmayan Dosyalar, 7 Pop Physics, 2 kapak; yükleme listesi gönderildi (`yukleme_listesi.md`). Bu hafta için başka iş yok.

BÜTÇE MODU geçerli (1 Ocak 2027'ye kadar): resimler yalnız `kontrol=toplu`, Short başına ≤4 kare, uzun başına ≤8 kare, video üretimi yok.
OLD CASE FILES ARCHIVE durduruldu: İngilizce metin/ses/video yok.

## Yayın planı
| Gün | Tarihin Dipnotu 19:00 (satır, tip) | Kapanmayan Dosyalar 19:00 (satır) |
|---|---|---|
| Pzt 28 Ara | Krakatoa 1883, en yüksek ses (1–8) — **Tarihin en...** | İrlanda Taç Mücevherleri 1907 (1–8) |
| Sal 29 Ara | Napolyon'u kaçıran tavşanlar 1807 (9–16) — **Bilmece** | Frederick Valentich 1978 (9–16) |
| Çar 30 Ara | Liberya 1927, en hileli seçim (17–24) — **Tarihin en...** | Elisa Lam / Cecil Oteli 2013 (17–24) |
| Per 31 Ara | Osmanlı'nın Açe seferi 1560'lar (25–32) — **Osmanlı/Türkiye** | Jimmy Hoffa 1975 (25–32) |
| Cum 1 Oca | Mona Lisa'nın çalınışı 1911 (33–40) — **Bilmece** | Brian Shaffer 2006 (33–40) |
| Cmt 2 Oca | Bitcoin pizzası 2010, en pahalı pizza (41–48) — **Tarihin en...** | Yargıç Crater 1930 (41–48) |
| Paz 3 Oca | 21:00 **UZUN derleme** (16:9, ~8 dk, `tarih_uzun_tr.txt`, 8 bölüm, 870 kelime) | 21:00 **UZUN**: Amelia Earhart 1937 (`uzun_tr.txt`, 30 sahne, 475 kelime) |

Teaser (YARIN kutusu): her video bir sonrakinin hook cümlesini kullansın; Cumartesi videoları Pazar uzun videoları tanıtsın.

## Bitti (23 Ara, 1. gün)
- [x] Konular web aramasıyla doğrulandı (kaynaklar aşağıda), topics_used.txt güncellendi.
- [x] Metinler: `tarih_tr.txt` (48 satır), `suc_tr.txt` (48 satır), `uzun_tr.txt` (Earhart, 30 sahne), `tarih_uzun_tr.txt` (## başlıklı 8 bölüm).
- [x] Seslendirme — 4 istek (Bodi, gemini-3.8-flash-tts), her bölüm sonunda atılacak "Görüşmek üzere.":
  - run **51287884316**: `w1228-tarih-1` (satır 1–24, 202 sn), `w1228-tarih-2` (25–48, 194 sn) — stil: canlı, sıcak, merak uyandıran tarih anlatıcısı
  - run **51287964085**: `w1228-suc-tr-1` (1–24, 221 sn), `w1228-suc-tr-2` (25–48, 209 sn) — stil: gizemli belgesel
  - Tam kayıtlar: `ses/*.flac` (24 kHz). Hizalama: `sahne_hizalama/*.json` (ikinci yarı dosyaları 25'ten numaralı; 25./49. kayıt = atılacak "Görüşmek üzere."). Render'da `-ar 44100 -ac 1 pcm_s16le` ile kes.
  - Bir Short ~60–65 sn (tarih), ~65–75 sn (suç).
- [x] Hizalama kontrolü (Whisper small + medium): düşük eşleşmeler sayı yazımı / özel ad farkı (Batavia, Faulkner, Açe, Hanyecz) — metin doğru okunmuş.
  - **Sorun — tarih satır 41 (Pizza hook'u):** "Tarihin en pahalı pizzası" kısmı bozuk/yutulmuş okunmuş (iki model de anlamsız çözdü). json'da `gecersiz`. Yarın `tools/ses/w1228_tarih_uzun.txt` isteğinin BAŞINA eklendi → ekstra istek harcamaz; bölerken ilk parçayı tarih_41 olarak al.
- [x] GÖRSELLER (toplu mod, tek varyant): `tools/resim/w1228_toplu.json` → 48 kare (12 Short × 4), run **51288243850** (TOPLU_AD batches/g9xl8e7wtviopanujqw7vb28e1kpzml5qy9l), 48/48.
  - Gözle kontrol: 7 bozuk — yazı çıkmış: tacmucevher_a (takvimde "1907"), valentich_b (camda yazı), shaffer_a ("BAR"), pizza_c (kutuda "PIZZA"); ace_a (modern Türk bayrağı, yıldızlı); elisalam_d (çatıda insan silueti — hassas); shaffer_c (kalabalıkta çocuk gibi figürler).
  - Bir kez toplu yeniden üretildi: `w1228_toplu_fix.json`, run **51289763225** (batches/38k1vq86v69kr6pflcyigszklsjepinx0t5p), 7/7, **hepsi iyi**.
  - **Bu hafta şimdiye kadar istenen kare: 55 (48 + 7). Kullanılacak: 48.** Kareler yalnız run artifact'larında (`ses-<run_id>/resim/`, 14 gün; düzeltilmiş 7 kare 51289763225'ten alınacak). kanal/img'ye konmadı.
  - Sahne→kare eşlemesi: `sahne_plani.json` (anahtar = slug, sahne no → kare adı). Bilmecelerde 1. sahne cevabı göstermiyor (Napolyon_a: tavşan yok; Mona Lisa_a: boş duvar).

## Bitti (24 Ara, 2. gün)
- [x] Seslendirme 4 istek (Bodi, gemini-3.8-flash-tts): run **51545042866** `w1228-tarih-uzun-1/2/3` (167/110/130 sn; ilk cümle tarih_41 pizza hook düzeltmesi) · run **51545057661** `w1228-uzun-tr` (Earhart, 279 sn). Tam kayıtlar `ses/*.flac`.
  - Bölme: tools/split_bodi.py → `sahne_hizalama/uzun/` (tu1/tu2/tu3/ea json + satır dosyaları). tu3 son iki satır (14–15) Whisper'da eşleşmedi → enerjiyle elle kesildi (json'da not var). Düşük eşleşmeler (tu1_09, tu2_03, tu2_09, ea_12, ea_15, ea_21) Whisper ile dinlendi: sayı/özel ad yazımı farkı, okuma doğru.
  - tarih_41 artık doğru okunuyor (t6-pizza Whisper eşleşmesi 0.81).
- [x] Kareler: `tools/resim/w1228_uzun_toplu.json` (16:9, 8 kare, Earhart), toplu run **51545169813** (batches/0fjsdl4i207h87tygds38x38dniypuo1nr0b), 8/8. ea_b'de siyah bant vardı → yeniden üretmeden kırpıldı. Tarih derlemesi Short karelerini tekrar kullandı (yeni kare yok).
  - **Bu hafta istenen toplam kare: 63 (55 + 8).**
- [x] Render: 12 Short (render_anim.py; kelime altyazısı, hook, çip, teaser, maskot, döngü sonu, sahneye göre hafif efekt) + 2 uzun (render_anim16.py: Earhart 4:36, tarih derleme 6:42). Betikler `kanal/anim/w1228/`, planlar `kanal/anim/planlar/w1228_*`.
  - Not: tarih derlemesi 6:42 (PIPELINE 8–10 dk diyor) — metin 870 kelimeydi; ek seslendirme yapılmadı (bütçe).
- [x] verify (Whisper, eşleşme>0.75): 14 konuşmalı video OK; burst_check hepsi temiz.
- [x] Kapaklar 1280x720 (Earhart, tarih derleme).
- [x] Pop Physics 7: crusher 4 bıçak (ARMS=4, seed 52, ps .35, 37.2 sn'de ezildi), grow seed2 g3.0, ringrace 74 (foto finiş), colorwar 62 (25 lider değişimi), crusher 2 bıçak (ARMS=2, seed 62), grow seed1 g4.0, colorwar6 60. crusher.py'ye ARMS ortam değişkeni eklendi. Baş/son soru bandı qtext.py. volumedetect: ortalama −14.8…−16.4 dB, tepe ≤ −0.2 dB (normal).
- [x] Teslim (SendUserFile, teslim_20261224) + yükleme listesi (SendUserMessage).
- [ ] Hâlâ yapılacak: Tarihin Dipnotu tip karşılaştırma raporu (PIPELINE, 25 Aralık civarı) — bu çalıştırmada yapılmadı.

## Doğruluk notları
- Krakatoa: "172 dB" Batavia gazhanesindeki basınç ölçerin kaydı (~160 km); Rodrigues ~4.800 km ("uzak ağır top sesleri"); dalga "her iki yönde 3–4 kez" dolaştı; ölü sayısı tahminleri 36.417 (Hollanda) – 120.000+ → metin "on binlerce" diyor.
- Napolyon tavşanları: kaynak Thiébault'nun anıları; sayı "yüzlerce – 3.000" arası; metin "anlatılana göre" diyor.
- Liberya 1927: resmi sonuç King 229.527, Faulkner 8.992, kayıtlı seçmen ~19.000 (yaygın anlatıdaki "15.000 seçmen, 243.000 oy" yerine Wikipedia'daki resmi rakamlar kullanıldı). Guinness "en hileli seçim". King'in istifası 1930.
- Açe: kaynaklar çelişkili (elçi 1562/1564/1565; filo 1566–67 ya da 1568–69) → metin "1560'lar" diyor. "Lada Secupak" efsanesi doğrulanamadığı için KULLANILMADI. ~1.200 tunç top (17. yy başı).
- Mona Lisa: çalınma tarihi kaynaklarda 20/21 Ağustos 1911 → metin sadece "Ağustos 1911". Picasso sorgulandı, Apollinaire tutuklandı, ikisi de aklandı. Yakalanma Aralık 1913 Floransa.
- Pizza: 22 Mayıs 2010, 10.000 BTC ≈ 41 $; alıcı ~25 $ ödedi (Guinness); Mayıs 2025'te ~1,1 milyar $ (Fortune/AP).
- Taç Mücevherleri: Vicars'ın uyanınca mücevherleri boynunda bulması "anlatılana göre"; Shackleton komisyonca aklandı.
- Valentich: "17 saniyelik metalik ses" ve kontrolör adı doğrulanamadı → metinde süre yok. Flinders Adası'ndaki parça (motor kaporta kapağı) 1983 BASI: aynı seri aralığından bir Cessna 182'ye ait olabilir.
- Elisa Lam: ölüm kaza (boğulma) olarak kayda geçti; ayrıntı verilmedi, ruh sağlığı konusu geçmiyor. Kareler kişi/ceset göstermiyor.
- Hoffa: Giants Stadyumu söylentisi doğrulanmadı; FBI 2013 tarla, 2021 New Jersey eski çöp alanı kazıları.
- Crater: çekler toplam 5.150 $; Stella'nın bulduğu zarflar 20 Ocak 1931; hukuken ölü 1939.
- Earhart: son mesaj 08:43 "We are on the line 157 337"; Nikumaroro kemikleri 1940 (Fiji'de doktor "muhtemelen erkek" dedi, kemikler kayboldu; 2018 yeniden değerlendirme Earhart lehine); 2017 Saipan fotoğrafı 1935 tarihli bir kitapta çıktı; 2026 Taraia nesnesi seferi: kesin kanıt yok, bir metal boru incelemeye alındı (Newsweek, Ekim 2026). Ölü ilan: "bir buçuk yıl sonra" (Ocak 1939).

## Kaynaklar
- https://nautil.us/the-sound-so-loud-that-it-circled-the-earth-four-times-235101
- https://en.wikipedia.org/wiki/1927_Liberian_general_election
- https://fortune.com/article/pizza-bitcoin-day-story-laszlo-hanyecz-papa-johns-pizzas-value · https://guinnessworldrecords.com/world-records/696240-first-commercial-bitcoin-transaction
- https://www.mentalfloss.com/article/51364/time-napoleon-was-attacked-rabbits
- https://en.wikipedia.org/wiki/Vincenzo_Peruggia · https://www.history.com/news/the-heist-that-made-the-mona-lisa-famous
- https://en.wikipedia.org/wiki/Ottoman_expeditions_to_Aceh · https://en.wikipedia.org/wiki/Kurto%C4%9Flu_H%C4%B1z%C4%B1r_Reis
- https://en.wikipedia.org/wiki/Irish_Crown_Jewels · https://www.nationalgeographic.com/culture/article/ireland-crown-jewels-heist-unsolved-mystery
- https://en.wikipedia.org/wiki/Disappearance_of_Frederick_Valentich
- https://www.cbsnews.com/losangeles/news/death-of-canadian-tourist-found-in-hotel-water-tank-deemed-accident/ · https://globalnews.ca/news/395438/timeline-the-mysterious-disappearance-of-elisa-lam
- https://www.cbsnews.com/detroit/news/jimmy-hoffa-disappearance-50-years · https://www.upi.com/Top_News/US/2025/07/31/fbi-jimmy-hoffa/1561754004311/
- https://en.wikipedia.org/wiki/Disappearance_of_Brian_Shaffer
- https://en.wikipedia.org/wiki/Joseph_Force_Crater
- https://www.history.com/articles/amelia-earhart-disappearance-theories · https://www.newsweek.com/amelia-earhart-search-setback-expedition-rules-out-taraia-object-theory-12586588
