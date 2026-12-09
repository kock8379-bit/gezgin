# Hafta 2026-12-14 → 2026-12-20 — Durum (1. gün: 2026-12-09)

## ✅ TÜM VİDEOLAR TESLİM EDİLDİ (2026-12-09, ana sohbette)
7 tarih, 6+6 suç Shorts, 2 uzun D.B. Cooper (TR/EN, kapaklarıyla), 7 Pop Physics üretildi, sesleri Whisper ile kontrol edildi ve kullanıcıya
yükleme listeleriyle gönderildi. Somerton tekrarı yerine Jim Thompson (1967) vakası yazıldı ve seslendirildi. Bu hafta uyku/ninni videosu YOK
(kullanıcı kararı: pazartesi raporuna göre yeniden değerlendirilecek). Bu hafta için yapılacak başka iş yok.
İçerik modülleri: kanal/shorts/contentW1214.py, content_cooper.py.

## ÖNEMLİ: ortam sorunu ve geçici çözüm
Bu çalıştırmada bulut konteynerinde /home/claude altında yalnızca `gezgin` reposu vardı.
**Bulunamayanlar:** /home/claude/PIPELINE.md, topics_used.txt, tts_batch.sh, önceki week/ klasörleri, contentW*.py şablonları.
Konteyner her çalıştırmada sıfırlanıyor; bu yüzden HER ŞEY gezgin reposunun `seslendirme` dalında tutuluyor:
`week/2026-12-14/` (metinler, tam kayıtlar .flac, hizalama .json), `topics_used.txt`, `tools/split_bodi.py`.
**Yarınki görev önce:** `git fetch origin seslendirme && git worktree add ../ses origin/seslendirme`

**Seslendirme nasıl yapıldı (tts_batch.sh yerine):** `seslendirme` dalındaki `.github/workflows/ses.yml`
(Gemini anahtarı GitHub secret `GEMINI_API_KEY_YT`'de). Girdi: `tools/ses/<dosya>.txt`, her bölüm `# <ad>` ile başlar,
her bölüm = 1 istek. Tetikleme:
`gh api -X POST repos/kock8379-bit/gezgin/actions/workflows/ses.yml/dispatches -f ref=seslendirme -f 'inputs[metin]=DOSYA.txt' -f 'inputs[ses]=Bodi' -f 'inputs[stil]=...'`
Sonuç: çalıştırmanın artifact'ı (`ses-<run_id>`, 14 gün saklanır), `gh api .../actions/runs/<id>/artifacts` ile indirilir.
Bölüm başına ~3–3,5 dk ses sorunsuz üretildi (gemini-3.8-flash-tts).

**Bölme:** `tools/split_bodi.py ses.wav metin.txt cikti onek ilk_no [tr|en]` — faster-whisper (small) kelime zamanlarıyla
metne hizalar (`pip install --break-system-packages faster-whisper`). Kesim zamanları `sahne_hizalama/*.json` içinde
(`bas`, `sure`); whisper olmadan da `ffmpeg -ss bas -t sure` ile yeniden kesilebilir.

## Bitti
- [x] Konu seçimi (Tarihin Dipnotu'nun eski konuları YouTube'dan kontrol edildi; suç kanalının eski listesi yok, çakışma kontrolü yapılamadı)
- [x] tarih_tr.txt — 56 satır (7 konu × 8 sahne), konu başına ~100 kelime ≈ 50–60 sn
- [x] suc_tr.txt, suc_en.txt — 48 satır (6 vaka × 8 sahne)
- [x] uzun_tr.txt, uzun_en.txt — 31 sahne, D.B. Cooper (TR ~476, EN ~611 kelime ≈ 4 dk)
- [x] topics_used.txt yeniden oluşturuldu ve bu haftanın konuları eklendi

- [x] Seslendirme (ses: Bodi, model gemini-3.8-flash-tts) — 4 istek (+1 otomatik yeniden denenen 429):
  - tarih_tr → `w1214-tarih-1` (satır 1–32, 207 sn), `w1214-tarih-2` (satır 33–56, 158 sn) — stil: canlı anlatıcı
  - suc_tr → `w1214-suc-tr-1` (satır 1–24, 192 sn), `w1214-suc-tr-2` (satır 25–48, 192 sn) — stil: gizemli belgesel
  - Video başına süre ≈ 50–65 sn (tarih), ≈ 60–64 sn (suç)
- [x] Sahnelere bölme: 56 tarih + 48 suç sahnesi, hepsi metinle hizalı. Her sahnenin ilk/son kelimesi ayrıca Whisper ile
  kontrol edildi; yalnızca isim/sayı yazım farkları (Le Prince→"Löprens", "On sekiz"→"18") ve tarih_12/13'te kısa klipte
  Whisper'ın uydurma çıktısı çıktı — tam kayıttaki hizalamada bu iki satır %73 / %100 eşleşiyor, ses düzeyleri normal.

## EK NOT (2026-12-09, ana sohbetten)
1. **Somerton Adamı TEKRAR:** Bu vaka 8 Aralık'ta zaten yayınlandı (TR ve EN). suc_tr.txt satır 25–32 (Per 17 Ara) yerine YENİ bir vaka yaz
   (öneri: 1909 SS Waratah'ın kayboluşu ya da 1872 Mary Celeste), suc_en.txt'te de aynı değişikliği yap. TR için sadece bu 8 satırı ayrı bir bölüm
   olarak yeniden seslendir (1 istek), EN zaten yarın seslendirilecek.
2. **Görseller:** Bu haftanın konuları için Wikimedia Commons görselleri ana sohbette indirildi ve `kanal/img/w1214/` altına kondu (49 görsel, gözle kontrol edildi; Max Headroom için sadece WGN-TV tabelası var, gerisini metin kartı/statik efektle yap — karakterin kendisini ÇİZME; Le Prince için 2 görsel; Cooper için 2)
   (credits.json kredi listesi). Konteynerden Commons'a erişim yoksa bunları kullan.
3. **Araçlar:** Tüm üretim kodları `kanal/` altında (shorts/render.py, landscape.py, sound.py, bounce/, sleep/, kanal3/art.py).
   Kurulum: `cp -r kanal/shorts /home/claude/shorts; cp -r kanal/bounce /home/claude/bounce; cp -r kanal/sleep /home/claude/sleep; cp -r kanal/kanal3 /home/claude/kanal3;
   mkdir -p /home/claude/shorts/arch && cp kanal/img/w1214/*.jpg /home/claude/shorts/arch/` (kodlar bu yollara göre yazılmış). Talimatlar: `kanal/PIPELINE.md`.

## Kalan
- [ ] Seslendirme: suc_en, uzun_tr, uzun_en (yarın; stil önerisi: suc_en/uzun_en "mysterious documentary narrator", uzun_tr "gizemli belgesel"). uzun_* tek bölümde ~4 dk — tek istek yeter.
- [ ] Wikimedia Commons görselleri + kredi listesi (bu çalıştırmada konteynerden Commons isteği izin denetiminden geçmedi)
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
