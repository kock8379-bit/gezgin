# -*- coding: utf-8 -*-
import json
Z = lambda a, b, p, q: [a, b, list(p), list(q)]
K0 = Z(1.0, 1.08, (0.5, 0.5), (0.5, 0.5))
P = "cooper_0.jpg"; T = "cooper_1.jpg"
CP = ("Northwest Orient Boeing 727 (kamu malı)", "Northwest Orient Boeing 727 (public domain)")
CT = ("Cooper'ın uçak bileti – FBI (kamu malı)", "Cooper's plane ticket – FBI (public domain)")
R = [  # img, kb, big, (cap), k_tr, h_tr, k_en, h_en
 (T, K0, None, CT, "24 KASIM 1971", "Portland Havalimanı", "NOVEMBER 24, 1971", "Portland Airport"),
 (T, Z(1.1, 1.3, (0.3, 0.4), (0.25, 0.45)), None, CT, "TEK YÖN BİLET", "\"Dan Cooper\" · Uçuş 305", "ONE-WAY TICKET", "\"Dan Cooper\" · Flight 305"),
 (P, K0, None, CP, "BOEING 727", "Arka sıralarda sakin bir yolcu", "BOEING 727", "A calm man in the back rows"),
 (None, None, "305", None, "BİR NOT", "Hostese katlanmış bir kâğıt", "A NOTE", "A folded note for the flight attendant"),
 (None, None, "!", None, "\"BENDE BOMBA VAR\"", "Notu okusanız iyi olur", "\"I HAVE A BOMB\"", "You'd better read that note"),
 (None, None, "?", None, "EVRAK ÇANTASI", "Kablolar ve kırmızı silindirler", "THE BRIEFCASE", "Wires and red cylinders"),
 (None, None, "$200.000", None, "TALEPLER", "Nakit, dört paraşüt, yakıt", "THE DEMANDS", "Cash, four parachutes, fuel"),
 (P, Z(1.1, 1.25, (0.5, 0.5), (0.6, 0.5)), None, CP, "KABUL", "Havayolu bütün talepleri kabul ediyor", "AGREED", "The airline agrees to everything"),
 (None, None, "?", None, "YOLCULAR", "\"Küçük bir teknik sorun\"", "THE PASSENGERS", "\"A minor mechanical problem\""),
 (P, Z(1.2, 1.35, (0.4, 0.5), (0.6, 0.5)), None, CP, "2 SAAT", "Seattle üzerinde daireler", "2 HOURS", "Circling over Seattle"),
 (None, None, "$20", None, "SEATTLE-TACOMA", "Yirmi dolarlık banknotlar", "SEATTLE-TACOMA", "Twenty-dollar bills"),
 (None, None, "#", None, "SERİ NUMARALARI", "FBI hepsini kaydetti", "SERIAL NUMBERS", "The FBI recorded every one"),
 (None, None, "36", None, "SERBEST", "Yolcular ve iki hostes iniyor", "RELEASED", "Passengers and two attendants walk free"),
 (P, Z(1.0, 1.15, (0.5, 0.5), (0.5, 0.45)), None, CP, "MÜRETTEBAT", "Pilotlar ve Tina Mucklow", "THE CREW", "The pilots and Tina Mucklow"),
 (None, None, "MEX", None, "YENİ ROTA", "Meksiko · alçak ve yavaş", "NEW ROUTE", "Mexico City · low and slow"),
 (None, None, "RENO", None, "ARA İNİŞ", "Reno, Nevada", "A STOP", "Reno, Nevada"),
 (P, Z(1.25, 1.1, (0.6, 0.5), (0.4, 0.5)), None, CP, "19:40", "Yeniden havada", "7:40 PM", "Airborne again"),
 (None, None, "?", None, "SON GÖREN", "Tina Mucklow kabine gönderiliyor", "THE LAST TO SEE HIM", "Tina Mucklow is sent to the cockpit"),
 (None, None, "20:13", None, "SARSINTI", "Arka merdiven açıldı", "THE JOLT", "The rear stairs are down"),
 (None, None, "?", None, "DIŞARIDA", "Karanlık, yağmur, orman", "OUTSIDE", "Darkness, rain, forest"),
 (P, Z(1.0, 1.15, (0.5, 0.5), (0.5, 0.5)), None, CP, "RENO", "Kabin boş. Para yok.", "RENO", "The cabin is empty. The money is gone."),
 (None, None, "?", None, "GERİDE KALANLAR", "İzmaritler, paraşütler, bir kravat", "LEFT BEHIND", "Cigarette butts, parachutes, a tie"),
 (None, None, "NORJAK", None, "FBI", "Tarihinin en büyük aramalarından", "THE FBI", "One of its largest manhunts"),
 (None, None, "D.B.", None, "BİR HATA", "Ve bir isim doğdu", "A MISTAKE", "And a name was born"),
 (None, None, "9", None, "DOKUZ YIL", "Tek bir somut iz yok", "NINE YEARS", "Not a single solid lead"),
 (None, None, "1980", None, "TENA BAR", "Kuma gömülü para desteleri", "TENA BAR", "Bundles of cash in the sand"),
 (None, None, "$5.800", None, "EŞLEŞME", "Seri numaraları tutuyor", "A MATCH", "The serial numbers match"),
 (T, Z(1.2, 1.0, (0.5, 0.5), (0.5, 0.5)), None, CT, "2016", "FBI aktif soruşturmayı durdurdu", "2016", "The FBI stood down"),
 (None, None, "?", None, "AMATÖR DEDEKTİFLER", "Titanyum, belgeler, bir paraşüt", "ARMCHAIR DETECTIVES", "Titanium, files, a parachute"),
 (P, Z(1.0, 1.12, (0.5, 0.5), (0.5, 0.5)), None, CP, "SORU", "Öldü mü, kaçtı mı?", "THE QUESTION", "Did he die, or disappear?"),
 (None, None, "?", None, "SIRADAKİ DOSYA", "Ne düşünüyorsun? Yorumlara yaz.", "NEXT FILE", "What do you think? Tell us below."),
]
CH = [(0, "Giriş", "Intro"), (3, "Bomba notu", "The bomb note"), (9, "Seattle'da fidye", "The ransom in Seattle"), (14, "Yeni rota", "The new route"),
      (18, "Atlayış", "The jump"), (22, "Soruşturma", "The investigation"), (25, "Tena Bar'daki para", "The money at Tena Bar"), (27, "Dosya bugün", "The file today")]
def build(lang):
    L = 0 if lang == "tr" else 1; sc = []
    for img, kb, big, cap, ktr, htr, ken, hen in R:
        d = {"dur": 6.0, "kicker": ktr if L == 0 else ken, "head": htr if L == 0 else hen, "big": big}
        if img: d.update(img=img, kb=kb, cap=cap[L])
        sc.append(d)
    return sc
def chapters(slug, lang):
    d = json.load(open("/home/claude/shorts/vo/durs.json"))[slug]
    st = [0.0]
    for x in d: st.append(st[-1] + round(max(3.5, x + 1.0), 2))
    return "\n".join(f"{int(st[i]//60)}:{int(st[i]%60):02d} {(t if lang=='tr' else e)}" for i, t, e in CH)
DTR = ("24 Kasım 1971'de 'Dan Cooper' adını kullanan bir adam Portland'dan Seattle'a giden bir yolcu uçağını kaçırdı, 200.000 dolar fidye aldı ve "
       "gece karanlığında paraşütle atladı. Amerikan sivil havacılığında hiç çözülememiş tek uçak kaçırma: D.B. Cooper dosyası.\n\nBölümler:\n{ch}\n\n"
       "Kaynaklar: FBI (D.B. Cooper Hijacking / NORJAK), Wikipedia (D. B. Cooper), Cowboy State Daily (2026), Yahoo News – FBI dosyaları.\n"
       "Görseller (Wikimedia Commons): Northwest Orient Boeing 727 (kamu malı); Cooper'ın uçak bileti – FBI (kamu malı).\n\n"
       "#dbcooper #gerçeksuç #çözülemeyenvakalar #belgesel #kapanmayandosyalar")
DEN = ("On November 24, 1971, a man calling himself 'Dan Cooper' hijacked a Portland-to-Seattle airliner, collected a $200,000 ransom and parachuted "
       "into the night. The only unsolved hijacking in US commercial aviation history: the D.B. Cooper file.\n\nChapters:\n{ch}\n\n"
       "Sources: FBI (D.B. Cooper Hijacking / NORJAK), Wikipedia (D. B. Cooper), Cowboy State Daily (2026), Yahoo News – FBI files.\n"
       "Images (Wikimedia Commons): Northwest Orient Boeing 727 (public domain); Cooper's plane ticket – FBI (public domain).\n\n"
       "#dbcooper #truecrime #unsolved #documentary #oldcasefiles")
COOPER = [
 {"slug": "j-cooper-tr", "root": 52.0, "channel": "KAPANMAYAN DOSYALAR", "scenes": build("tr"),
  "title": "D.B. Cooper: Fidyeyi Aldı ve Gökyüzünde Kayboldu | 1971 Uçak Kaçırma Dosyası",
  "tags": "db cooper, d.b. cooper, uçak kaçırma, 1971, fbi, norjak, gerçek suç, belgesel, çözülemeyen vaka, kapanmayan dosyalar"},
 {"slug": "j-cooper-en", "root": 52.0, "channel": "OLD CASE FILES ARCHIVE", "scenes": build("en"),
  "title": "D.B. Cooper: He Took the Ransom and Vanished Into the Sky | The 1971 Hijacking File",
  "tags": "db cooper, d.b. cooper, hijacking, 1971, fbi, norjak, true crime, documentary, unsolved, old case files"},
]
COOPER[0]["description"] = DTR.format(ch=chapters("j-cooper-tr", "tr"))
COOPER[1]["description"] = DEN.format(ch=chapters("j-cooper-en", "en"))
