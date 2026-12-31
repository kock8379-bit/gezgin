# Hafta 2027-01-04 → 2027-01-10 — Durum (üretim: 2026-12-31)

**TÜM VİDEOLAR TESLİM EDİLDİ (31 Ara 2026)**: 7 Pop Physics Short gönderildi (teslim_20270104), yükleme listesi de gönderildi (`yukleme_listesi.md`). Bu hafta için başka iş yok.
Kullanıcı kararı (27 Ara 2026): yalnız Pop Physics üretiliyor. Tarihin Dipnotu, Kapanmayan Dosyalar ve uyku/ninni videoları üretilmedi.

## vidIQ (1 çağrı, popüler Shorts, 31 Ara)
En iyi gidenler: "Every Bounce = A New String" web (2.595), Pi çarpışmaları (1.591), Crusher (1.588 / 1.392 / 1.293), Bigger Ball (1.481 / 1.452 / 1.269), Color War 4 (1.440 / 1.416), Ring (1.370 / 1.233). 6 renk (27 Ara) 3 gün sonra 81 izlenmedeydi.
Bu yüzden ağırlık: crusher ×2, bigger ball ×2, string web ×1 (yeni araç), color war 4 ×1, ring ×1.

## Kullanılan format/seed
| # | Gün | Format | Seed / ayar | Sonuç |
|---|---|---|---|---|
| 1 | Pzt 4 | crusher ARMS=5 (yeni varyasyon) | seed 71, ps 0.35 | 37.2 sn'de ezildi (tepe 162 top) |
| 2 | Sal 5 | grow | seed 8, g 3.5 | 119 sekmede POP, 39.6 sn |
| 3 | Çar 6 | web (YENİ: `kanal/bounce/web.py`) | seed 30 | 44 sn'de 101 ip |
| 4 | Per 7 | colorwar 4 (render.py+audio.py) | seed 72 | BLUE kazandı 396/333/270/127, 13 lider değişimi |
| 5 | Cum 8 | crusher ARMS=3 | seed 94, ps 0.35 | 73 top hayatta kaldı |
| 6 | Cmt 9 | grow | seed 9, g 2.5 | 167 sekmede POP, 48.9 sn |
| 7 | Paz 10 | ringrace | seed 94 | RED 24.4 sn'de 1., GREEN 2. |

Önceden kullanılanlar (tekrar etme): w1221 crusher 23/31, grow 14/15, ringrace 28, colorwar 45, colorwar6 42 · w1228 crusher 52 (ARMS4) / 62 (ARMS2), grow seed2 g3.0 / seed1 g4.0, ringrace 74, colorwar 62, colorwar6 60 · w0104 yukarıdaki tablo.

## Kontrol
- Her videodan 3 kontrol karesi (baş/orta/son) alınıp bakıldı: baş ve sonda sarı soru bandı, 1080x1920, kayma ya da taşma yok.
- volumedetect: ortalama −15.0…−16.8 dB, tepe −0.5…−1.2 dB (normal). 50 ms RMS'te ani sıçrama yok. Crusher/colorwar'daki keskin geçişler bilerek konan "pop" efektleri.
- Baş/son soru bandı qtext.py ile eklendi. Ringrace'te son bant y=1500'e kondu ki WINNER kutusunun üstüne binmesin.
