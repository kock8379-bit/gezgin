# -*- coding: utf-8 -*-
Z = lambda a, b, p, q: [a, b, list(p), list(q)]
K0 = Z(1.0, 1.08, (0.5, 0.5), (0.5, 0.5))
R = [  # img, kb, big, cap_tr, cap_en, k_tr, h_tr, k_en, h_en
 ("j8.jpg", K0, None, "Illustrated London News, 13 Ekim 1888", "Illustrated London News, Oct 13, 1888", "1888 · LONDRA", "Karındeşen Jack", "1888 · LONDON", "Jack the Ripper"),
 (None, None, "?", None, None, "DOSYA", "Gerçek ve efsane", "THE FILE", "Fact and legend"),
 ("j10.jpg", Z(1.0, 1.1, (0.4, 0.5), (0.6, 0.5)), None, "Dorset Street, Spitalfields, 1902", "Dorset Street, Spitalfields, 1902", "WHITECHAPEL", "Zengin şehrin en yoksul köşesi", "WHITECHAPEL", "The poorest corner of the richest city"),
 ("j10.jpg", Z(1.15, 1.05, (0.6, 0.5), (0.45, 0.5)), None, "Dorset Street, 1902", "Dorset Street, 1902", "YOKSULLUK", "Bir yatak için birkaç peni", "POVERTY", "A few pennies for a bed"),
 ("j10.jpg", Z(1.2, 1.3, (0.75, 0.5), (0.8, 0.5)), None, "Dorset Street, 1902", "Dorset Street, 1902", "31 AĞUSTOS 1888", "Mary Ann Nichols, 43", "AUGUST 31, 1888", "Mary Ann Nichols, 43"),
 ("j8.jpg", Z(1.25, 1.35, (0.3, 0.4), (0.3, 0.45)), None, "Illustrated London News, 1888", "Illustrated London News, 1888", "8 EYLÜL 1888", "Annie Chapman", "SEPTEMBER 8, 1888", "Annie Chapman"),
 ("j1.jpg", K0, None, "Punch, 29 Eylül 1888", "Punch, Sep 29, 1888", "BASIN", "Gazeteler hikâyeye sarıldı", "THE PRESS", "The papers seized the story"),
 ("j2.jpg", Z(1.0, 1.1, (0.5, 0.3), (0.5, 0.4)), None, "\"Dear Boss\" mektubu, 1888", "The \"Dear Boss\" letter, 1888", "27 EYLÜL 1888", "\"Sevgili Patron\"", "SEPTEMBER 27, 1888", "\"Dear Boss\""),
 ("j2.jpg", Z(1.3, 1.4, (0.5, 0.8), (0.5, 0.85)), None, "\"Dear Boss\" mektubu, 1888", "The \"Dear Boss\" letter, 1888", "İMZA", "\"Jack the Ripper\"", "THE SIGNATURE", "\"Jack the Ripper\""),
 ("j2.jpg", Z(1.1, 1.0, (0.5, 0.5), (0.5, 0.5)), None, "\"Dear Boss\" mektubu, 1888", "The \"Dear Boss\" letter, 1888", "ŞÜPHE", "Mektubu bir gazeteci mi yazdı?", "DOUBT", "Written by a journalist?"),
 ("j12c.jpg", Z(1.0, 1.12, (0.5, 0.5), (0.45, 0.5)), None, "Mitre Square planı, 1888", "Plan of Mitre Square, 1888", "30 EYLÜL 1888", "Elizabeth Stride ve Catherine Eddowes", "SEPTEMBER 30, 1888", "Elizabeth Stride and Catherine Eddowes"),
 (None, None, "“…”", None, None, "DUVAR YAZISI", "Fotoğraflanmadan silindi", "THE CHALK MESSAGE", "Erased before it was photographed"),
 ("j3.jpg", Z(1.0, 1.1, (0.5, 0.2), (0.5, 0.35)), None, "\"From Hell\" mektubu, 16 Ekim 1888", "The \"From Hell\" letter, Oct 16, 1888", "16 EKİM 1888", "\"Cehennemden\"", "OCTOBER 16, 1888", "\"From Hell\""),
 ("j3.jpg", Z(1.15, 1.05, (0.5, 0.7), (0.5, 0.55)), None, "\"From Hell\" mektubu", "The \"From Hell\" letter", "TEK GERÇEK MEKTUP?", "Kanıtlanamadı", "THE ONLY GENUINE LETTER?", "Never proven"),
 ("j10.jpg", Z(1.2, 1.3, (0.3, 0.5), (0.25, 0.5)), None, "Dorset Street, 1902", "Dorset Street, 1902", "9 KASIM 1888", "Mary Jane Kelly, yaklaşık 25", "NOVEMBER 9, 1888", "Mary Jane Kelly, around 25"),
 (None, None, "5", None, None, "KANONİK BEŞLİ", "Beş kadın, tek katil?", "THE CANONICAL FIVE", "Five women, one killer?"),
 ("j8.jpg", Z(1.0, 1.1, (0.6, 0.4), (0.7, 0.4)), None, "Illustrated London News, 1888", "Illustrated London News, 1888", "SORUŞTURMA", "Yüzlerce sorgu, hiçbir isim", "THE INVESTIGATION", "Hundreds questioned, no name"),
 ("j5.jpg", Z(1.0, 1.1, (0.5, 0.3), (0.5, 0.45)), None, "Macnaghten notu, 1894", "The Macnaghten memorandum, 1894", "1894", "Macnaghten'in gizli notu", "1894", "The Macnaghten memo"),
 ("j11.jpg", Z(1.0, 1.08, (0.5, 0.4), (0.5, 0.35)), None, "Montague John Druitt", "Montague John Druitt", "ŞÜPHELİ 1", "Montague Druitt", "SUSPECT 1", "Montague Druitt"),
 ("j6.jpg", Z(1.0, 1.08, (0.5, 0.45), (0.5, 0.4)), None, "Michael Ostrog", "Michael Ostrog", "ŞÜPHELİ 2 VE 3", "Kosminski ve Ostrog", "SUSPECTS 2 AND 3", "Kosminski and Ostrog"),
 (None, None, "100+", None, None, "YÜZ YIL", "Yüzü aşkın şüpheli", "A CENTURY", "Over a hundred suspects"),
 (None, None, "DNA?", None, None, "2014", "Bir şal, tartışmalı bir sonuç", "2014", "A shawl, a disputed result"),
 ("j1.jpg", Z(1.15, 1.0, (0.5, 0.4), (0.5, 0.5)), None, "Punch, 1888", "Punch, 1888", "KURBANLAR", "Tek bir etikete indirgendiler", "THE VICTIMS", "Reduced to a single label"),
 (None, None, "2019", None, None, "HALLIE RUBENHOLD", "\"The Five\"", "HALLIE RUBENHOLD", "\"The Five\""),
 ("j10.jpg", Z(1.0, 1.1, (0.5, 0.5), (0.55, 0.45)), None, "Dorset Street, 1902", "Dorset Street, 1902", "HAYATLAR", "Anneler, eşler, işçiler", "THEIR LIVES", "Mothers, wives, workers"),
 ("j2.jpg", Z(1.2, 1.05, (0.5, 0.3), (0.5, 0.5)), None, "\"Dear Boss\" mektubu, 1888", "The \"Dear Boss\" letter, 1888", "EFSANE", "Manşetler ve sahte mektuplar", "THE LEGEND", "Headlines and hoax letters"),
 ("j1.jpg", Z(1.0, 1.12, (0.5, 0.3), (0.5, 0.35)), None, "Punch, 29 Eylül 1888", "Punch, Sep 29, 1888", "MEDYA KATİLİ", "Adını bile gazeteler verdi", "A MEDIA KILLER", "Even his name came from the press"),
 ("j8.jpg", Z(1.1, 1.0, (0.5, 0.45), (0.5, 0.5)), None, "Illustrated London News, 1888", "Illustrated London News, 1888", "SORU", "Karındeşen Jack kimdi?", "THE QUESTION", "Who was Jack the Ripper?"),
 (None, None, None, None, None, "ONLARI HATIRLA", "Mary Ann · Annie · Elizabeth · Catherine · Mary Jane", "REMEMBER THEM", "Mary Ann · Annie · Elizabeth · Catherine · Mary Jane"),
 (None, None, "?", None, None, "SIRADAKİ DOSYA", "Hangi vakayı açalım? Yorumlara yaz.", "NEXT FILE", "Which case next? Tell us in the comments."),
]
def build(lang):
    L = 0 if lang == "tr" else 1; sc = []
    for img, kb, big, ctr, cen, ktr, htr, ken, hen in R:
        d = {"dur": 6.0, "kicker": ktr if L == 0 else ken, "head": htr if L == 0 else hen, "big": big}
        if img: d.update(img=img, kb=kb, cap=ctr if L == 0 else cen)
        sc.append(d)
    return sc
JACK = [
 {"slug": "j-jack-tr", "root": 50.0, "channel": "KAPANMAYAN DOSYALAR", "scenes": build("tr"),
  "title": "Karındeşen Jack: Gerçekte Ne Oldu? | Whitechapel 1888 Dosyası",
  "description": "1888 sonbaharında Londra'nın Whitechapel semtinde beş kadın öldürüldü ve katil hiç yakalanmadı. Bu videoda Karındeşen Jack dosyasını baştan açıyoruz: olayların zaman çizelgesi, 'Dear Boss' ve 'From Hell' mektupları, Macnaghten notundaki şüpheliler, 2014 DNA iddiası ve kurbanların hayatları.\n\nBölümler:\n0:00 Giriş\n0:24 Whitechapel, 1888\n0:41 İlk cinayetler\n1:05 'Dear Boss' mektubu\n1:26 Çifte olay ve 'From Hell'\n2:37 Şüpheliler\n3:27 Kurbanlar kimdi?\n3:54 Efsane nasıl doğdu?\n\nKaynaklar: Hallie Rubenhold, 'The Five' (2019); Britannica; The National Archives (MEPO 3/140, MEPO 3/142); Casebook: Jack the Ripper.\nGörseller: Punch (1888), Illustrated London News (1888), 'Dear Boss' ve 'From Hell' mektupları, Macnaghten notu (1894), Dorset Street (1902) – kamu malı.\n\nKurbanlara saygıyla, kanlı ayrıntılara girmeden anlatıyoruz.\n\n#gerçeksuç #karındeşenjack #tarih #gizem #belgesel",
  "tags": "karındeşen jack, jack the ripper, whitechapel, 1888, londra, gerçek suç, belgesel, çözülemeyen vaka, kapanmayan dosyalar"},
 {"slug": "j-jack-en", "root": 50.0, "channel": "OLD CASE FILES ARCHIVE", "scenes": build("en"),
  "title": "Jack the Ripper: What Really Happened? | The Whitechapel File, 1888",
  "description": "In autumn 1888, five women were murdered in Whitechapel, London, and the killer was never caught. In this file we open the Jack the Ripper case from the beginning: the timeline, the 'Dear Boss' and 'From Hell' letters, the suspects in the Macnaghten memo, the 2014 DNA claim, and the lives of the victims.\n\nChapters:\n0:00 Intro\n0:26 Whitechapel, 1888\n0:44 The first murders\n1:06 The 'Dear Boss' letter\n1:27 The double event and 'From Hell'\n2:36 The suspects\n3:20 Who were the victims?\n3:42 How the legend was born\n\nSources: Hallie Rubenhold, 'The Five' (2019); Britannica; The National Archives (MEPO 3/140, MEPO 3/142); Casebook: Jack the Ripper.\nImages: Punch (1888), Illustrated London News (1888), the 'Dear Boss' and 'From Hell' letters, the Macnaghten memorandum (1894), Dorset Street (1902) – public domain.\n\nTold with respect for the victims, without gore.\n\n#truecrime #jacktheripper #history #mystery #documentary",
  "tags": "jack the ripper, whitechapel, 1888, london, true crime, documentary, unsolved, cold case, old case files"},
]
