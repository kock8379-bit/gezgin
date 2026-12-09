# Hafta 2026-12-14 → 2026-12-20 — Durum (1. gün: 2026-12-09)

## ÖNEMLİ: ortam sorunu
Bu çalıştırmada bulut konteynerinde /home/claude altında yalnızca `gezgin` reposu vardı.
**Bulunamayanlar:** /home/claude/PIPELINE.md, topics_used.txt, tts_batch.sh, split_bodi.py, önceki week/ klasörleri, contentW*.py şablonları.
**GEMINI_API_KEY ortam değişkeni de tanımlı değil.** Konteynerden Wikimedia Commons'a erişim de bu çalıştırmada engellendi.
Bu yüzden 2–4. adımlar yapılamadı. Bu klasör kalıcı olsun diye gezgin reposunun `seslendirme` dalına kaydedildi
(`week/2026-12-14/`, `topics_used.txt`). Yarınki görev: önce `git fetch origin seslendirme` ile bunları geri alsın.

## Bitti
- [x] Konu seçimi (Tarihin Dipnotu'nun eski konuları YouTube'dan kontrol edildi; suç kanalının eski listesi yok, çakışma kontrolü yapılamadı)
- [x] tarih_tr.txt — 56 satır (7 konu × 8 sahne), konu başına ~100 kelime ≈ 50–60 sn
- [x] suc_tr.txt, suc_en.txt — 48 satır (6 vaka × 8 sahne)
- [x] uzun_tr.txt, uzun_en.txt — 31 sahne, D.B. Cooper (TR ~476, EN ~611 kelime ≈ 4 dk)
- [x] topics_used.txt yeniden oluşturuldu ve bu haftanın konuları eklendi

## Kalan
- [ ] Seslendirme: tarih_tr (canlı anlatıcı), suc_tr (gizemli belgesel), suc_en, uzun_tr, uzun_en — 0 istek harcandı
- [ ] split_bodi.py ile sahnelere bölme + hizalama kontrolü
- [ ] Wikimedia Commons görselleri + kredi listesi
- [ ] contentW2026-12-14.py içerik modülleri ve render
- [ ] Teslim

## Yayın sırası (öneri)
| Gün | Tarihin Dipnotu (satır) | Kapanmayan Dosyalar (satır) |
|---|---|---|
| Pzt 14 Ara | Domuz Savaşı 1859 (1–8) | Gardner Müzesi soygunu (1–8) |
| Sal 15 Ara | Yazsız Yıl 1816 (9–16) | Max Headroom korsan yayını (9–16) |
| Çar 16 Ara | Lâgari Hasan Çelebi 1633 (17–24) | Isdal Kadını (17–24) |
| Per 17 Ara | Büyük Pis Koku 1858 (25–32) | Somerton Adamı (25–32) |
| Cum 18 Ara | Tanganyika gülme salgını 1962 (33–40) | Flannan Adaları feneri (33–40) |
| Cmt 19 Ara | Kova Savaşı 1325 (41–48) | Louis Le Prince (41–48) |
| Paz 20 Ara | Lale çılgınlığı 1637 (49–56) | UZUN: D.B. Cooper |

## Doğruluk notları
- Lâgari Hasan Çelebi: tek kaynak Evliya Çelebi; metin bunu açıkça söylüyor.
- Kova Savaşı: kova hikâyesi efsane; metin savaşın gerçek sebebini (Monteveglio kalesi) belirtiyor.
- Somerton: 2022 kimlik tespiti araştırmacıların (Abbott/Fitzpatrick) açıklaması; "araştırmacılar açıkladı" diye anlatılıyor.
- D.B. Cooper: McCoy paraşütü konusunda FBI bağlantı kurmadı; metin yalnızca "ortaya çıkan eski bir paraşüt" diyor.

## Kaynaklar
- https://en.wikipedia.org/wiki/Lag%C3%A2ri_Hasan_%C3%87elebi · https://islamansiklopedisi.org.tr/hasan-celebi-lagari
- https://en.wikipedia.org/wiki/War_of_the_Bucket · https://en.wikipedia.org/wiki/Battle_of_Zappolino
- https://en.wikipedia.org/wiki/Tanganyika_laughter_epidemic
- https://en.wikipedia.org/wiki/Isdal_Woman
- https://www.guinnessworldrecords.com/news/2026/3/missing-have-you-seen-this-painting-the-greatest-art-robbery-remains-unsolved
- https://cowboystatedaily.com/2026/02/22/fbis-one-in-a-billion-parachute-returns-and-revives-d-b-cooper-mystery/
- https://www.yahoo.com/news/articles/fbi-files-reveal-d-b-220002534.html
- Domuz Savaşı, Yazsız Yıl, Büyük Pis Koku, Lale çılgınlığı, Max Headroom, Somerton, Flannan, Le Prince: genel kabul görmüş bilgiler; bu çalıştırmada ilgili Wikipedia sayfaları gözetimsiz modda açılamadı — seslendirme öncesi hızlı bir kontrol önerilir.
