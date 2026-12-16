# Hafta 2026-12-21 → 2026-12-27 — Durum (1. gün: 2026-12-16)

BÜTÇE MODU geçerli (1 Ocak 2027'ye kadar): resimler yalnız `kontrol=toplu`, Short başına ≤4 kare, uzun başına ≤8 kare, video üretimi yok.
OLD CASE FILES ARCHIVE durduruldu: İngilizce metin/ses/video yok.

## Yayın planı
| Gün | Tarihin Dipnotu 19:00 (satır, tip) | Kapanmayan Dosyalar 19:00 (satır) |
|---|---|---|
| Pzt 21 Ara | 335 Yıl Savaşı — Scilly/Hollanda (1–8) — **Tarihin en...** (en uzun) | Mary Celeste 1872 (1–8) |
| Sal 22 Ara | Wojtek, onbaşı ayı (9–16) — **Bilmece** | Alcatraz kaçışı 1962 (9–16) |
| Çar 23 Ara | Mariner 1, en pahalı tire (17–24) — **Tarihin en...** (en pahalı) | Kehribar Oda (17–24) |
| Per 24 Ara | Goeben/Breslau → Yavuz ve Midilli 1914 (25–32) — **Osmanlı/Türkiye** | The Watcher / Gözcü 2014 (25–32) |
| Cum 25 Ara | Hiroo Onoda, 29 yıl (33–40) — **Bilmece** | Yuba County Five 1978 (33–40) |
| Cmt 26 Ara | Louis XIX, 20 dakikalık kral (41–48) — **Tarihin en...** (en kısa) | Ricky McCormick'in şifreli notları (41–48) |
| Paz 27 Ara | 21:00 **UZUN derleme** (16:9, ~8 dk): tarih_uzun_tr.txt, 6 bölüm + giriş/kapanış | 21:00 **UZUN**: MH370 (uzun_tr.txt, 30 sahne) |

Teaser (YARIN kutusu) önerileri: her video bir sonrakinin hook cümlesini kullansın; Cumartesi videoları Pazar uzun videoyu tanıtsın.

## Bitti (16 Ara)
- [x] Konular web aramasıyla doğrulandı (kaynaklar aşağıda), topics_used.txt güncellendi.
- [x] Metinler: `tarih_tr.txt` (48 satır), `suc_tr.txt` (48 satır), `uzun_tr.txt` (MH370, 30 sahne, ~495 kelime), `tarih_uzun_tr.txt` (## başlıklı 8 bölüm, ~930 kelime ≈ 8 dk).
- [x] Seslendirme — 4 istek (Bodi, gemini-3.8-flash-tts), her bölüm sonunda atılacak "Görüşmek üzere.":
  - `w1221-tarih-1` (satır 1–24, 178 sn), `w1221-tarih-2` (25–48, 180 sn) — stil: canlı, sıcak, merak uyandıran tarih anlatıcısı — run 49752961492
  - `w1221-suc-tr-1` (1–24, 201 sn), `w1221-suc-tr-2` (25–48, 208 sn) — stil: gizemli belgesel — run 49753265389
  - Tam kayıtlar: `ses/*.flac` (24 kHz). Hizalama: `sahne_hizalama/*.json` (bas/sure; render'da `-ar 44100 -ac 1 pcm_s16le` ile kes).
- [x] Hizalama kontrolü: Whisper ile her sahne + bütün sayılar kontrol edildi.
  - Bilmece videolarında "Üç, iki, bir!" sonraki sahneye kaymıştı → sınır elle düzeltildi (tarih 9|10 ve 33|34, json güncel).
  - **Sorun 1 — suç satır 19 (Kehribar Oda):** TTS "1716" yerine "1916" okudu (iki Whisper modeli + akustik karşılaştırma). json'da `gecersiz` işaretli.
  - **Sorun 2 — suç satır 37 (Yuba):** metin dosyasında satır kayması oldu, kayıtta 38. satır iki kez okundu, "Araba çalışır durumdaydı..." okunmadı. 37 `gecersiz`; 38 geçerli (metin kayıttakiyle eşitlendi).
  - İkisi de yarın, MH370 isteğinin BAŞINA eklendi (`tools/ses/w1221_uzun_tr.txt`, ilk 2 cümle) → ekstra istek harcamaz. Bölerken ilk 2 parçayı suc_19 ve suc_37 olarak al.
- [x] GÖRSELLER (toplu mod, tek varyant): `tools/resim/w1221_toplu.json` → 48 kare (12 Short × 4), run **49753682806** (TOPLU_AD batches/f6ondf1zzyfqv1t11npyvlg2aghuz57hirok), 48/48.
  - İlk deneme run 49753135699 istek 29.6 MB olduğu için açılmadan durdu (ücret yok). Çözüm: stil referansı küçültüldü → `tools/resim/ref/elif_b_kucuk.jpg` (768 px, 39 KB); toplu istek 2.5 MB.
  - Gözle kontrol: 5 bozuk (yazı/sayı çıkmış: kehribar_c "1944", mccormick_b "CRIME SCENE", wojtek_a "AMMUNITION"; yuba_b formada sayı; watcher_c'de istenmeyen çocuk silueti).
  - Bir kez toplu yeniden üretildi: `w1221_toplu_fix.json`, run **49754602239** (batches/glvmo9aohjjtz0swkz1bj29eoax7kb12nhig), 5/5. 4'ü iyi; mccormick_b yine bozuk (yerde oyuncak ayı) → kullanılmıyor, sahne 2 ve 5 başka kareye dağıtıldı.
  - **Bu hafta istenen kare: 53 (48 + 5). Kullanılan: 47.** Kareler yalnız run artifact'larında (`ses-<run_id>/resim/`, 14 gün). kanal/img'ye konmadı.
  - Sahne→kare eşlemesi: `sahne_plani.json` (anahtar = slug, sahne no → kare adı; düzeltilmiş kareler 49754602239'dan alınacak).

## Kalan (yarın, 17 Ara)
- [ ] Seslendirme (4 istek):
  - `w1221_uzun_tr.txt` (1 istek, stil gizemli belgesel): önce 2 düzeltme cümlesi (suc_37, suc_19), sonra MH370 30 sahne. `split_bodi.py` metni: [suc 37 satırı, suc 19 satırı] + uzun_tr.txt.
  - `w1221_tarih_uzun.txt` (3 bölüm = 3 istek, stil canlı tarih anlatıcısı). Bölüm 1–2 sonundaki "Devam edelim." ve 3 sonundaki "Görüşmek üzere." atılacak. Bölüm başlıkları (## satırları) okunmaz, ekranda kart olarak gösterilir.
- [ ] Uzun videolar için kareler (16:9, ≤8 kare/uzun, toplu mod): tarih uzun derlemesi büyük ölçüde Short karelerini kullanabilir (9:16 kareleri bulanık arka planla 16:9'a yerleştir) + 2–4 yeni 16:9 kare; MH370 için ≤8 yeni 16:9 kare (uçak siluetleri, okyanus, radar ekranı; gerçek yüz yok, yolcu/aile görseli yok).
- [ ] Render (render_anim.py, plan json'ları; kelime altyazısı, döngü sonu, teaser, maskot) + verify_audio.py + burst_check.py, teslim.
- [ ] Kapaklar 1280x720 (iki uzun video).

## Doğruluk notları
- 335 Yıl Savaşı: savaşın hukuki geçerliliği tartışmalı (Tromp'un yetkisi yoktu, 1654 Westminster) — metin bunu söylüyor. Barış: 17 Nisan 1986, büyükelçi Rein Huydecoper.
- Louis XIX: "20 dakika" tartışmalı (Guinness kabul ediyor, tarihçiler itiraz ediyor) — metin "anlatılana göre" ve "tartışılıyor" diyor.
- Wojtek: Monte Cassino'da mermi taşıması anlatıya dayalı ("anlatılanlara göre").
- Mariner 1: eksik karakter aslında üst çizgi (overbar); gazeteler "tire" dedi. 293 sn, 18,5 milyon $ (1962).
- Yavuz/Midilli: Alman denizcilerin fes takması yaygın anlatı; fetched sayfada geçmiyor, yaygın kaynaklarda var.
- Alcatraz: 2013 mektubu FBI incelemesinde sonuçsuz; US Marshals ipucunu "değersiz" saydı.
- McCormick: ölüm "olası cinayet" olarak ele alındı (kesin cinayet hükmü yok) — metin böyle.
- Mary Celeste: kaybolanlar arasında kaptanın küçük kızı da var (suç kurbanı değil, kayıp) — PIPELINE'ın önerdiği vaka; görsellerde kişi yok.
- MH370: Ocean Infinity 2025–26 aramasında ~7.571 km² tarandı, Mart 2026'da doğrulanmış iz yok (NPR).

## Kaynaklar
- https://en.wikipedia.org/wiki/Three_Hundred_and_Thirty_Five_Years%27_War
- https://www.mentalfloss.com/science/space/day-1962-nasa-launched-and-destroyed-mariner-1 · https://simple.wikipedia.org/wiki/Mariner_1
- https://en.wikipedia.org/wiki/Louis_XIX
- https://en.wikipedia.org/wiki/Wojtek_(bear)
- https://en.wikipedia.org/wiki/Hiroo_Onoda · https://www.nippon.com/en/articles/-/20288
- https://en.wikipedia.org/wiki/Pursuit_of_Goeben_and_Breslau · https://en.wikipedia.org/wiki/TCG_Yavuz
- https://en.wikipedia.org/wiki/Mary_Celeste
- https://www.history.com/articles/alcatraz-escape-new-evidence-anglin-brothers · https://time.com/5116223/alcatraz-escape-letter/
- https://en.wikipedia.org/wiki/Amber_Room
- https://en.wikipedia.org/wiki/The_Watcher_of_Westfield,_New_Jersey
- https://en.wikipedia.org/wiki/Yuba_County_Five
- https://en.wikipedia.org/wiki/Ricky_McCormick%27s_encrypted_notes
- https://www.npr.org/2026/03/09/g-s1-112960/12-years-missing-flight-mh370

## 16 Ara akşam ek: İLK VİDEO RENDER EDİLDİ (kullanıcı istedi)
- Pzt 21 Ara Tarihin Dipnotu — 335 Yıl Savaşı: 62,4 sn, render_anim.py, Whisper eşleşme 0.90, burst_check temiz. Kullanıcıya gönderildi.
- Üretim betiği: kanal/anim/build_w1221.py (sesleri cut/ dizininden birleştirir, müzik+dalga, loudnorm -15, plan.json yazar). Plan: kanal/anim/planlar/w1221_t1-scilly.json.
- Not: yer haritası animasyonu render_anim.py'de yok; şimdilik yer/yıl çipi kullanıldı.
