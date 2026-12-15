# Haftalık Video Üretim Hattı (Abdulkadir'in 6 YouTube kanalı)

## !! BÜTÇE MODU (15 Aralık 2026, kullanıcı kararı — 1 Ocak'a kadar ZORUNLU) !!
Gemini API faturası aylık ₺1.500 limitine yaklaştı (harcamanın ~%70'i resim üretimi). Limit dolarsa API durur ve hafta yarım kalır. Bu yüzden:
- RESİMLER YALNIZ TOPLU MODLA: `ses.yml` ile `kontrol=toplu` ve `metin=<json>` (img.mjs ile aynı JSON biçimi; %50 ucuz). Bütün kareleri TEK JSON'da TEK iste. Çalışma "Henüz bitmedi" ile çıkarsa (exit 2), loglardaki `TOPLU_AD: batches/...` değerini `metin` olarak verip `kontrol=toplu` ile tekrar çalıştır: o işin sonucunu alır, yeniden ücret ödemez. Sonuç dosyaları artifact'ın resim/ klasöründe.
- Her kare TEK varyant. Aynı JSON'u iki kez gönderme.
- Short başına EN FAZLA 4 kare (8 sahne → kareleri tekrar kullan; aynı kareyi farklı kırpma/yakınlaştırma ile 2 sahnede göster). Uzun video başına EN FAZLA 8 kare.
- Bozuk kare yalnız bir kez yeniden üretilir (yine toplu modda, sadece bozuk kareler). İkinci kez de bozuksa önceki iyi bir kareyi tekrar kullan.
- Video üretimi (kontrol=video, Veo/Omni) YOK.
- Seslendirme istek sayısı mevcut sınırlarda kalır; aynı metni yeniden seslendirme.
- DURUM.md'ye bu hafta kaç kare istendiğini yaz.

## !! SES KONTROLÜ (2026-12-09 hatası) !!
- sound.py read_wav örnekleme hızına BAKMAZ, 44100 Hz varsayar. Sahne sesleri (vo/{slug}_{i}.wav) MUTLAKA `-ar 44100 -ac 1 pcm_s16le` olmalı.
  Gemini kayıtları 24000 Hz'dir; .flac/.wav'dan kesim yaparken `-ar 44100` ver. (24 kHz kesilen sesler hızlı ve tiz çıktı, kullanıcı fark etti.)
- TESLİMDEN ÖNCE her videoyu kontrol et: `cd /home/claude/shorts && python3 verify_audio.py slug1,slug2,...`
  (faster-whisper ile çözümler; metinle eşleşme > 0.75, konuşma videonun sonuna kadar sürmeli, ~2 kelime/sn). BAD çıkan videoyu GÖNDERME.
- Sesi bozuk ama görüntüsü doğru video: sesi düzelt, `python3 remux_w.py slug,...` ile sadece sesi yeniden birleştir (contentW modülünü düzenle).
- Uyku/ninni üretimi kullanıcı kararıyla şimdilik DURDURULDU (pazartesi raporuna göre karar verilecek). Sorulmadan üretme.

## !! GEMINI TTS SONUNDAKİ CIZIRTI (2026-12-09) !!
- Gemini TTS her kaydın SONUNA 0.1–0.6 sn yüksek sesli gürültü (cızırtı) ekleyebiliyor. Bu, her kaydın son sahnesine/son cümlesine biner.
- KESİN ÇÖZÜM: Her seslendirme metninin SONUNA atılacak bir cümle ekle (ör. "Görüşmek üzere."). Cızırtı bazen son kelimenin üstüne biniyor
  (03.17'de "yaz" kelimesini yedi). Bölerken bu ekstra satırı ayrı bir sahne say ve kullanma.
- Her kaydın son sahnesini kesince sondaki gürültüyü at (son 0.5 sn'de rms>0.2 olan ilk pencereden 20 ms önce kes, 8 ms fade).
- TESLİMDEN ÖNCE ZORUNLU: `python3 burst_check.py work/<slug>/voice.wav ...` — "CIZIRTI" çıkan videoyu gönderme.
- Parçaları birleştirirken her parçanın başına/sonuna 8 ms fade koy (tık sesi olmasın). ffmpeg alimiter kullanırsan `level=0` ver (yoksa sesi 0 dB'e şişirip patlatır).

## SEN OLSAN (eski Little Moon Lullabies, UCb5unhic3nIcVCDDGMMaoUQ) — 2026-12-09
- Kanal çocuk kanalı DEĞİL artık; adı "Sen Olsan" (@senolsan). Aynı isimle Instagram + TikTok. Ninni üretimi iptal.
- Format: 3D çizgi film tarzı (Gemini resim, ses.yml kontrol=resim, tools/resim/*.json, ref: tools/resim/ref/elif_b.png), ~15 kare, her cümlede kare değişir,
  anlatıcı Bodi + karakter sesi (Elif = Leda), altında tek hafif fon, efekt sadece gerektiğinde. Sonunda "Sen olsan ne yapardın? A/B" — yorumda kazanan şık sonraki bölüm.
- Dizi 1: "03.17" (Elif). Bölüm 1 üretildi (hikaye/ep1). Bölüm 2: A = arkasına döner, B = mesaja cevap yazar. Uyku kanalı (Slow Night Sounds) uyku olarak kalıyor.

## SES EFEKTLERİ
- Kalem/tüy kalem (quill) sesi AZ olacak (kullanıcı isteği 2026-12-09). sound.py'de varsayılan tarih videosu sadece 1. sahnede 3 kısa, kısık çizik kullanır.
  Sürekli kalem sesi ekleme; yeni efekt eklerken de abartma.

## 0. KURULUM (her zamanlanmış çalıştırmada ÖNCE bunu yap — konteyner her seferinde sıfırdır)
Her şey `kock8379-bit/gezgin` reposunun `seslendirme` dalında. Ana dala ASLA dokunma.
```
cd /home/claude/gezgin && git fetch origin seslendirme && git checkout seslendirme && git pull
cp -r kanal/shorts /home/claude/shorts; cp -r kanal/bounce /home/claude/bounce; cp -r kanal/sleep /home/claude/sleep; cp -r kanal/kanal3 /home/claude/kanal3
mkdir -p /home/claude/shorts/arch /home/claude/shorts/vo && cp kanal/img/*/*.jpg /home/claude/shorts/arch/ 2>/dev/null
```
Haftalık iş klasörü: `week/<pazartesi-tarihi>/` (DURUM.md, metinler, ses/*.flac, sahne_hizalama/*.json). Konular: `topics_used.txt` (dal kökünde).
Bitince yaptığın her şeyi (metin, DURUM.md, hizalama, küçük dosyalar) bu dala commit+push et; büyük wav/mp4'leri repoya koyma.
Seslendirme: `.github/workflows/ses.yml` (secret GEMINI_API_KEY_YT), tetikleme `gh workflow run ses.yml -R kock8379-bit/gezgin --ref seslendirme -f metin=<dosya> -f ses=Bodi -f stil="..."`;
`kanal/tts_batch.sh` aynı işi yapar (yolları /home/claude'a göre). Commons erişimi yoksa görseller `kanal/img/` altında hazır olabilir; yoksa kullanıcıya söyle.


Kullanıcı: Abdulkadir (Türkçe konuşur; tüm mesajlar Türkçe). Saat dilimi Europe/Istanbul.
Kullanıcı videoları kendisi YouTube'a yükler ve planlar; sen ÜRETİR, TESLİM EDERSİN. YouTube'da hiçbir şeyi değiştirme.

## Kanallar ve haftalık ihtiyaç (Pazartesi–Pazar, her gün)
| Kanal | Dil | Format | Haftalık | Saat |
|---|---|---|---|---|
| Tarihin Dipnotu (@tarihidipnot) | TR | ~60 sn dikey Shorts, az bilinen tarih | 7 | 19:00 |
| Kapanmayan Dosyalar (@KapanmayanDosyalar1) | TR | gerçek suç Shorts (6 gün) + Pazar 21:00 uzun video (~4–6 dk, 16:9) | 6+1 | 19:00 |
| Old Case Files Archive (@OldCaseFilesArchive) | EN | yukarıdakilerin İngilizcesi | 6+1 | 19:00 |
| Slow Night Sounds (@SlowNightSoundsTV) | EN | 3 saatlik uyku sesi, seslendirmesiz | 2 (Çar+Cmt 20:00) | 20:00 |
| Little Moon Lullabies (@LittleMoonLullabiesKids) | EN | 1 saatlik müzik kutusu ninnisi, made for kids | 2 | 20:00 |
| Pop Physics (@PopPhysicsTV) | EN | fizik simülasyonu "satisfying" Shorts, seslendirmesiz | 7 | 19:00 |

NOT: Little Moon Lullabies ve Pop Physics telefonla DOĞRULANMAMIŞ: Little Moon 15 dk üstü video yükleyemez (kullanıcı ninnileri kısaltmayı REDDETTİ — 1 saatlik üret, ama bekleyen ninniler olduğunu hatırlat), Pop Physics günde ~4 yükleme sınırlı (kullanıcıya iki güne bölerek yüklemesini söyle).

## Seslendirme (Bodi sesi, Gemini TTS, GitHub üzerinden)
- Anahtar GitHub Secret olarak `kock8379-bit/gezgin` reposunda (GEMINI_API_KEY). Anahtarı ASLA okumaya/yazdırmaya çalışma.
- Repo klonu: /home/claude/gezgin, dal `seslendirme` (ana dala ASLA dokunma; o kullanıcının sitesi).
- Kullanım: `/home/claude/tts_batch.sh <ad> <satir_dosyasi> [stil]` → /home/claude/shorts/vo_bodi/<ad>.wav
  - Her satır bir sahne. Ad "-en" ile bitiyorsa İngilizce. TEK istek harcar.
  - Ücretsiz kota: ~3 istek/dk, ~10 istek/gün, 11:00 TR'de sıfırlanır. Haftada ~6 istek kullan. 429 alırsan ertesi güne bırak ve kullanıcıya söyle.
  - Stil önerileri: tarih → "Merakla, canlı ve sıcak bir anlatıcı gibi, Türkçe oku"; suç TR → "Sakin, alçak sesli, gizemli bir belgesel anlatıcısı gibi, Türkçe oku"; suç EN → "Read in a calm, low, suspenseful documentary narrator voice".
- Böl: `cd /home/claude/shorts && python3 split_bodi.py vo_bodi/<ad>.wav <satir_dosyasi> x slug1,slug2,...` (satır sayısı slug sayısına tam bölünmeli; her video 8 satır). Sahne wav'ları vo/{slug}_{i}.wav, süreler vo/durs.json. "<<" işaretli satır çok sapmışsa hizalamayı kontrol et.
  Uzun videoda tek slug: `split_bodi.py vo_bodi/x.wav metin.txt x j-<konu>-tr`.

## Görseller
- Wikimedia Commons, SADECE kamu malı/CC0/CC BY (kredi ver). /home/claude/shorts/commons.py (arama), fetch_crime.py / fetch_small.py (indirme örnekleri). Sadece standart küçük resim genişlikleri (1280/960/640/500/330/250, orijinalden küçük olan) — aksi 429. Hız sınırı için 2 sn bekle.
- Cesed/otopsi/kanlı görsel KULLANMA; kurbanları saygıyla anlat. Çocuk kurbanlı vakalardan kaçın.
- Tarih görselleri /home/claude/shorts/arch/, suç görselleri crimearch/ (arch/ altına c_ önekiyle kopyala).

## Render
- Dikey Shorts (tarih + suç): /home/claude/shorts/render.py
  - İçerik modülü yaz (örnek: content2.py = tarih, content3.py = suç). Yeni haftalık modül: `contentW<YYYYMMDD>.py`, içinde `V = [...]` listesi; her video sözlüğünde slug, root, palette, title, description, tags, scenes ve `channel` ("TARİHİN DİPNOTU" / "KAPANMAYAN DOSYALAR" / "OLD CASE FILES ARCHIVE"). Sahne alanları için content2.py ve content3.py'yi örnek al (kicker/head/sub/img/cap/kb/fit/ill).
  - Kontrol: `python3 render.py checkm <modul> <i>` → work/<slug>/check_*.jpg kontrol et. Tam: `python3 render.py fullm <modul> <i>` → out/<slug>.mp4 (arka planda nohup ile, sırayla).
  - Ses tasarımı sound.py (slug önekine göre efekt; suç için "c" ile başlayan slug kullan; tarih için yeni önek eklersen sfx_track'e dal ekle, yoksa else dalı çalışır).
- Uzun suç videosu (16:9): /home/claude/shorts/landscape.py + content_jack.py örneği (JACK listesi). Yeni konu için content_long<tarih>.py yaz, landscape.py'yi o modülü okuyacak şekilde kullan (gerekirse kopyala). Bölüm zamanlarını vo/durs.json'dan hesaplayıp açıklamaya yaz.
- Pop Physics: /home/claude/bounce/ — sim.py+render.py (Renk Savaşı 4 renk), sim6.py+render6.py (6 renk 2 çıkış), crusher.py, ringrace.py, grow.py, engine.py. Her video için seed ara (search alt komutları), çekişmeli/dramatik olanı seç, render et. Formatları karıştır; yeni varyasyonlar (renk sayısı, boşluk sayısı, halka sayısı, büyüme hızı) ekle ki tekrar etmesin. Her videoya farklı başlık.
- Uyku: /home/claude/sleep/ — audio.py (rain/brown), musicbox.py (brahms/twinkle), vis.py (rain/brown/sky), build.sh örnek. Her hafta FARKLI bir ses/ninni yap (ör. okyanus dalgaları, şömine, çadırda yağmur, beyaz/pembe gürültü; ninniler: Rock-a-bye Baby, Hush Little Baby, Frère Jacques, Mozart "Ah vous dirai-je" — sadece 1929 öncesi kamu malı ezgiler, notaları doğru yaz). Dosya 500 MB altında olmalı (SendUserFile sınırı): video döngüsünü crf ~37 ile kodla, sesi kopyala.
- Kapak resmi: uzun videolar ve uyku videoları için 1280x720 jpg.

## Konu kuralları
- 13 Aralık 2026 (kullanıcı kararı): OLD CASE FILES ARCHIVE (İngilizce suç kanalı) DURDURULDU — 28 günde 35 izlenme. suc_en / uzun_en metinleri, İngilizce seslendirme ve EN render ÜRETİLMEZ. Kanal silinmez; daha önce zamanlanmış videolar olduğu gibi kalır. Tekrar açılması için kullanıcının açık kararı gerekir.
- Tarihin Dipnotu (11 Aralık, kullanıcı onayladı) — HAFTALIK KARIŞIM: 3× "Tarihin en..." (en kısa/en garip/en pahalı...; başlıkta "en" + sayı), 2× bilmece, 1× Osmanlı/Türkiye bağlantılı az bilinen olay, Pazar 21:00 1× uzun derleme (16:9, 8–10 dk). 2 hafta sonra (25 Aralık civarı) hangi tip tuttu, verilerle karşılaştır ve kullanıcıya rapor et.
  - Görsel: gerçek arşiv/kamu malı görsel varsa ÖNCE o. Bulunamayan sahnede "?" kartı KULLANMA; Gemini ile (ses.yml kontrol=resim, tools/resim/<json>) sahneye özel çizim üret, stil hep aynı: "antique engraving / old oil painting, muted sepia and gold, no text". Çizimin köşesine küçük "temsili çizim" yaz; yüklemede YZ beyanı = Evet. Kota yetmezse görselleri iki güne böl.
  - İlk kare: videonun en çarpıcı görseli + tek şok cümlesi (ör. "1633'te bir adam roketle uçtu."); normal anlatım ondan sonra.
  - Bilmece kalıbı: başta soru + 2–3 şık ekranda, "3…2…1" geri sayım, sonra cevap ve hikâye; sonda "Doğru bildin mi? Yorumlara yaz."
  - Yer/tarih: olayın yerini gösteren 2 sn'lik animasyonlu harita işareti + yıl (kodla çiz, harita kamu malı/kendi çizimin olsun).
  - Her Short sonda izleyiciye kısa soru sorsun (yorum için).
  - Pazar uzun video: haftanın Short'larını + yeni sahneleri birleştir, landscape.py ile 16:9, bölüm başlıkları + açıklamada zaman damgaları, kapak 1280x720.
- Pop Physics (11 Aralık verisi: her video ~1.000–1.500 izlenme, yorum 0): soruyu videonun İÇİNE koy. İlk 2 sn ekranda kısa yazı: "Pick a color 👇 comment it!" (yarışlı formatlarda) ya da "Guess before it ends 👇"; son 2 sn: "Did your color win? 👇" / "Did you guess right? 👇". Açıklamadaki soru yetmiyor. Büyüme+melodi (Bigger Ball) ve gerilimli "dayanabilecek mi" (Crusher) formatları en iyi gidenler; bunların yeni varyasyonlarını öne al.
- Kapanmayan Dosyalar / Old Case Files (11 Aralık verisinden, kullanıcı onayladı): ünlü + ÇÖZÜLMEMİŞ + tek garip ayrıntılı olaylar en iyi gidiyor (Dyatlov 739 izlenme; çözülmüş davalar daha düşük). Konu seçerken bunları öne al (ör. Elisa Lam, Mary Celeste, Zodiac şifreleri). Kırmızı + soru işaretli kapak tarzı korunacak.
- Her suç Short'unun SON cümlesi izleyiciye kısa bir soru olsun ("Sence ... ? Yorumlara yaz.") — 11 Aralık'a kadar hiçbir videoda yorum yoktu. Açıklamanın ilk satırına da aynı soruyu yaz. İngilizce kanalda: "What do you think happened? Comment below."
- Gerçek, doğrulanabilir olaylar; tarih/sayıları web aramasıyla doğrula. Açıklamaya kaynak + görsel kredisi yaz.
- Daha önce yapılan konular: /home/claude/topics_used.txt — TEKRAR ETME, yenilerini ekle.

## Teslim
- Bitmiş dosyaları /home/claude/teslim_<tarih>/ altına anlaşılır adlarla kopyala ve SendUserFile ile gönder (her biri < 500 MB).
- SendUserMessage ile her video için: hangi kanal, dosya adı, yayın tarihi/saati, başlık, açıklama, etiketler, ayarlar (çocuklar için, kategori, dil, AI use). Ayarlar: tarih/suç → Education, AI use No; Pop Physics → Entertainment, AI use No; uyku/ninni → Music, AI use Yes; ninniler made for kids YES.
- Paneller (isteğe bağlı, zaman kalırsa): tarih paneli /home/claude/panel (slug 83e416a8-426b-4750-9d2e-5415e3c53653), suç panelleri /home/claude/panel_crime (build.py; TR 5cce2cf2-6a34-4e2b-a258-05bcddfb1ba9, EN 93bd317c-baa4-4333-a194-1c2b5b0d093c). Artifact dosya sınırı 32 MB.

## ANİMASYONLU SİSTEM (12 Aralık 2026, kullanıcı onayladı) — Tarihin Dipnotu, Kapanmayan Dosyalar, Old Case Files Archive
21 Aralık haftasından itibaren bu üç kanalda Commons fotoğraf/gravür sistemi YERİNE Sen Olsan tarzı 3D animasyon kareleri kullanılır (Pop Physics değişmez).
- Kareler: her sahneye 1 kare, Gemini ile `ses.yml` kontrol=resim (tools/resim/<json>, aspect 9:16; uzun videolar 16:9). refs: ["tools/resim/ref/elif_b.png"] SADECE stil için; prompt başı ve kanal görünümü için kanal/anim/ornek_resim_zanzibar.json ve tools/resim/stil_testi.json'daki metni AYNEN kullan:
  - Tarihin Dipnotu: "warm historical storybook palette, golden hour light, sepia, amber and deep teal accents".
  - Kapanmayan Dosyalar / Old Case Files: "dark mysterious noir palette, cold blue-teal shadows with a single warm light source, fog, no gore, no blood, no dead bodies, no realistic faces of real people" — kurbanları ve gerçek kişileri gerçekçi yüzle gösterme; mekân, nesne, siluet kullan.
  - Old Case Files, Kapanmayan Dosyalar'ın karelerini AYNEN kullanır (ek kare yok).
  - Her prompt: "No text, no letters, no numbers" (saat/kadran gerekiyorsa "dial without numbers").
  - Haftada ~150 kare: Çarşamba ve Perşembe'ye böl; kota biterse kalan kareleri DURUM.md'ye yaz, ertesi gün tamamla. Kalitesiz kare (fazla parmak, bozuk yapı, yazı çıkmış) tekrar üretilir.
- Render: kanal/anim/render_anim.py (plan json örneği: kanal/anim/ornek_plan_zanzibar.json). Kanal etiketi sol üstte, altyazı altta, ilk sahnede büyük "hook" yazısı, yer/yıl çipi (chip), sahne geçişi 0.3 sn. Emoji KULLANMA (font göstermiyor).
- Ses: anlatım + hafif arka plan pad'i + sahneye uygun efekt (top, saat tıkırtısı, rüzgâr, dalga…), loudnorm I=-15, burst_check temiz olmalı. Anlatım metninin sonuna atılacak kısa cümle ("Görüşmek üzere.") ekle ve sessiz noktada kes.
- Yüklemede: "Yapay zekâ ile değiştirilmiş / sentetik içerik" = EVET.
- EKLER (12 Aralık, kullanıcı onayladı) — her animasyonlu Short'ta ZORUNLU:
  1. Kelime kelime altyazı: plan sahnesine "speech":[konuşma_başı, konuşma_sonu] (Whisper kelime zamanlarından) ver; render_anim.py metni 3-4 kelimelik parçalar hâlinde gösterir, o anki kelime kanal renginde yanar.
  2. Döngü sonu: metnin son cümlesi ilk sahneye bağlansın (ör. "...ve işte bu yüzden tarihin en kısa savaşı"), son kare ilk kareye benzer olsun; video baştan başlayınca kesintisiz aksın. Soru cümlesi bundan hemen önce.
  3. Ertesi gün tanıtımı: plan'a "teaser": "<yarınki videonun merak cümlesi>" (EN kanalda "lang":"en"); son 2.6 sn üstte "YARIN/TOMORROW" kutusu çıkar. Haftanın son videosunda Pazar uzun videoyu tanıt. Bunun için videonun sonuna ~1.5 sn sessiz pay bırak (apad).
  4. Maskot: plan'a "maskot": "<png yolu>"; ilk 1.2 sn ve son 2.9 sn sağ üstte yuvarlak rozet olarak görünür. Tarihin Dipnotu = kanal/anim/maskot/maskot_tarih_a.png (gözlüklü baykuş), Kapanmayan Dosyalar / Old Case Files = kanal/anim/maskot/maskot_suc_b.png (dedektif kedi) — kullanıcı farklısını seçerse burayı güncelle.
