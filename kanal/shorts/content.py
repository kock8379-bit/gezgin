# -*- coding: utf-8 -*-
# Video içerikleri: her sahne = (süre, üst etiket, ana metin, alt metin, çizim, sayaç)

CHANNEL = "TARİHİN DİPNOTU"

VIDEOS = [
  dict(
    slug="01-emu-savasi",
    title="Avustralya Ordusu Kuşlara Savaş Açtı… ve Kaybetti 🐦",
    palette=dict(bg1=(38, 24, 16), bg2=(12, 8, 6), accent=(232, 142, 62), ink=(246, 236, 222), dim=(190, 160, 130)),
    root=110.0,
    scenes=[
      dict(dur=4.2, kicker="1932 · BATI AVUSTRALYA", head="Bir ordu, kuşlara savaş açtı.", sub="Ve bu savaşı kaybetti.", ill=None, img="emu1.png", kb=(1.0,1.15,(0.5,0.55),(0.35,0.45))),
      dict(dur=5.6, kicker="SORUN", head="Binlerce emu buğday tarlalarına dadandı.", sub="Çiftçilerin çoğu I. Dünya Savaşı'ndan dönmüş askerlerdi.", ill=None, img="emu2.png", kb=(1.0,1.14,(0.45,0.6),(0.6,0.4))),
      dict(dur=5.0, kicker="ÇÖZÜM (!)", head="Hükümet orduyu gönderdi.", sub="2 makineli tüfek ve 10.000 mermiyle.", counter=(0, 10000, "", " mermi"), ill=None, img="emu3.png", kb=(1.05,1.2,(0.5,0.6),(0.5,0.5))),
      dict(dur=4.6, kicker="2 KASIM 1932", head="Binbaşı Meredith harekete geçti.", sub="Plan: emuları sürü hâlinde yakalamak.", ill=None, img="emu4.png", kb=(1.0,1.18,(0.4,0.6),(0.55,0.45))),
      dict(dur=5.8, kicker="İLK HAFTA", head="Vurulan emu: 50 ile 200 arası.", sub="Kaynaklar farklı rakamlar veriyor.", counter=(0, 2500, "~", " mermi"), img="emu3.png", kb=(1.3,1.45,(0.5,0.35),(0.45,0.3))),
      dict(dur=5.2, kicker="NEDEN?", head="Emular dağıldı, kaçtı, vurulsa bile koşmaya devam etti.", sub="Meredith bile onların çevikliğine hayran kaldı.", ill=None, img="emu1.png", kb=(1.35,1.2,(0.25,0.55),(0.4,0.5))),
      dict(dur=5.6, kicker="10 ARALIK 1932 · SONUÇ", head="Meredith'in raporu: 9.860 mermi, 986 emu.", sub="Yani her kuş için yaklaşık 10 mermi.", ill="bullets10", img="emu4.png", kb=(1.25,1.35,(0.75,0.3),(0.7,0.35))),
      dict(dur=4.8, kicker="EMULAR 1 · ORDU 0", head="Emular bugün hâlâ Avustralya'da yaşıyor.", sub="Unutulan tarih için takip et.", ill=None, img="emu2.png", kb=(1.3,1.0,(0.65,0.35),(0.5,0.5))),
    ],
    description=("1932'de Avustralya, buğday tarlalarını talan eden emulara karşı orduyu gönderdi. "
                 "Makineli tüfekler, binlerce mermi… ve beklenmedik bir sonuç. Büyük Emu Savaşı'nın gerçek hikâyesi.\n\n"
                 "Kaynaklar: Britannica, National Geographic, Australian Geographic.\n\n"
                 "#tarih #emusavaşı #avustralya #ilginçbilgiler #shorts"),
    tags="emu savaşı, great emu war, avustralya tarihi, ilginç tarih, az bilinen tarih, tarih shorts",
  ),
  dict(
    slug="02-dans-vebasi",
    title="1518'de Bir Şehir Durmadan Dans Etti 💃 Dans Vebası",
    palette=dict(bg1=(44, 14, 26), bg2=(10, 4, 8), accent=(232, 194, 106), ink=(248, 238, 228), dim=(196, 160, 168)),
    root=98.0,
    scenes=[
      dict(dur=4.2, kicker="1518 · STRAZBURG", head="Bir şehir, durmadan dans etti.", sub="Hem de ortada müzik yokken.", ill=None, img="d0.jpg", kb=(1.05,1.25,(0.5,0.6),(0.45,0.5)), cap="Hondius gravürü, 1642 · Wellcome Collection"),
      dict(dur=5.6, kicker="14 TEMMUZ 1518", head="Frau Troffea adlı bir kadın sokakta dans etmeye başladı.", sub="Kimse nedenini bilmiyordu.", ill=None, img="d1.jpg", fit=True, kb=(1.35,1.6,(0.25,0.5),(0.6,0.5)), cap="Strazburg, Schedel Kroniği, 1493"),
      dict(dur=4.8, kicker="GÜNLERCE", head="Kaynaklara göre 4 ile 6 gün boyunca durmadı.", sub="Ayakları kanasa bile.", ill=None, img="d2.jpg", kb=(1.2,1.45,(0.5,0.62),(0.45,0.55)), cap="Hondius gravürü, 1642"),
      dict(dur=4.6, kicker="BİR HAFTA SONRA", head="Ona katılanlar oldu.", sub="Dans, bir salgın gibi yayılıyordu.", counter=(1, 30, "", "+ kişi"), ill=None, img="d7.jpg", kb=(1.0,1.15,(0.5,0.6),(0.5,0.5)), cap="Bruegel'den gravür, 1642"),
      dict(dur=5.2, kicker="AĞUSTOS 1518", head="Sokaklar dans edenlerle doldu.", sub="Bazı kaynaklar 50 diyor, bazıları 400.", counter=(0, 400, "", " kişi"), ill=None, img="d4.jpg", fit=True, kb=(1.6,1.9,(0.2,0.5),(0.75,0.5)), cap="Pieter Brueghel (Genç), Molenbeek hacıları"),
      dict(dur=5.4, kicker="YETKİLİLERİN \"ÇÖZÜMÜ\"", head="Daha fazla müzik, daha fazla dans alanı.", sub="Salgını söndürmek isterken körüklediler.", ill=None, img="d5.jpg", kb=(1.15,1.35,(0.5,0.35),(0.5,0.3)), cap="Hondius, gaydacılar, 1642"),
      dict(dur=5.0, kicker="EYLÜL 1518", head="En ağır vakalar Aziz Vitus mabedine götürüldü.", sub="Ve salgın yavaş yavaş söndü.", ill=None, img="d6.jpg", kb=(1.0,1.2,(0.5,0.55),(0.5,0.45)), cap="Hondius, hacı alayı, 1642"),
      dict(dur=5.6, kicker="PEKİ NEDEN?", head="En güçlü açıklama: kitlesel psikojenik hastalık.", sub="Kıtlık, salgın ve korku… Sence ne oldu? Yorumlara yaz.", ill="question", img="d0.jpg", kb=(1.5,1.3,(0.4,0.45),(0.5,0.5)), cap="Hondius gravürü, 1642 · Wellcome Collection"),
    ],
    description=("Temmuz 1518'de Strazburg'da bir kadın sokakta dans etmeye başladı ve durmadı. "
                 "Haftalar içinde yüzlerce kişi ona katıldı. Tarihin en tuhaf salgınlarından biri: Dans Vebası.\n\n"
                 "Kaynaklar: Britannica, History.com, The Public Domain Review.\n\n"
                 "#tarih #dansvebası #1518 #gizem #ilginçbilgiler #shorts"),
    tags="dans vebası, dancing plague 1518, strazburg, tarih gizemleri, az bilinen tarih, tarih shorts",
  ),
  dict(
    slug="03-piri-reis-haritasi",
    title="Amerika'nın En Eski Haritalarından Biri Bir Osmanlı Denizcisine Ait 🗺️",
    palette=dict(bg1=(16, 32, 46), bg2=(5, 10, 16), accent=(222, 186, 122), ink=(244, 236, 220), dim=(160, 178, 190)),
    root=104.0,
    scenes=[
      dict(dur=4.8, kicker="1513 · GELİBOLU", head="Amerika'nın en eski haritalarından biri bir Osmanlı denizcisine ait.", sub="Adı: Piri Reis.", ill=None, img="p0.jpg", kb=(1.0,1.2,(0.5,0.5),(0.45,0.45)), cap="Piri Reis, Kitab-ı Bahriye: Gelibolu"),
      dict(dur=5.0, kicker="HARİTADA NE VAR?", head="Avrupa, Afrika ve Güney Amerika kıyıları.", sub="Kolomb'un ilk yolculuğundan sadece 21 yıl sonra.", ill=None, img="p1.jpg", kb=(1.0,1.15,(0.5,0.45),(0.5,0.55)), cap="Piri Reis haritası, 1513 · Topkapı Sarayı"),
      dict(dur=4.6, kicker="MALZEME", head="Ceylan derisi üzerine çizildi.", sub="Portolan tarzı bir deniz haritası.", ill=None, img="p1.jpg", kb=(1.9,2.2,(0.62,0.3),(0.58,0.34)), cap="Piri Reis haritası, ayrıntı"),
      dict(dur=5.6, kicker="GİZLİ KAYNAK", head="İçinde Kolomb'un kayıp bir haritasının izleri var.", sub="Bugün o haritanın aslı kayıp.", ill=None, img="p3.jpg", kb=(1.0,1.2,(0.5,0.4),(0.5,0.5)), cap="Dönemin bir İspanyol haritası: Juan de la Cosa, 1500"),
      dict(dur=4.6, kicker="1517", head="Harita Yavuz Sultan Selim'e sunuldu.", sub="Mısır seferinin ardından.", ill=None, img="p4.jpg", kb=(1.0,1.15,(0.5,0.45),(0.45,0.4)), cap="Yavuz Sultan Selim, Mısır seferi (temsilî)"),
      dict(dur=4.6, kicker="SONRA…", head="Harita unutuldu.", sub="Sarayın arşivlerinde, sessizce.", counter=(0, 400, "~", " yıl"), img="p5.jpg", kb=(1.0,1.15,(0.5,0.6),(0.5,0.45)), cap="Topkapı Sarayı, 16. yüzyıl minyatürü"),
      dict(dur=5.6, kicker="9 EKİM 1929 · TOPKAPI", head="Saray müzeye dönüşürken eski bir paketin içinden çıktı.", sub="Ama haritanın yalnızca üçte biri günümüze ulaştı.", ill=None, img="p6.jpg", fit=True, kb=(1.3,1.5,(0.5,0.5),(0.5,0.5)), cap="Topkapı Sarayı, Bâb-ı Hümâyun, 1890 · Library of Congress"),
      dict(dur=5.2, kicker="ANTARKTİKA İDDİASI?", head="Haritada Antarktika olduğuna dair bir kanıt yok.", sub="Gerçek hikâye zaten yeterince ilginç. Takip et.", ill=None, img="p1.jpg", kb=(1.5,1.7,(0.35,0.8),(0.4,0.85)), cap="Piri Reis haritası, güney kıyıları"),
    ],
    description=("1513'te Gelibolu'da Piri Reis, Amerika kıyılarını gösteren ilk haritalardan birini ceylan derisine çizdi. "
                 "Harita yaklaşık 400 yıl unutuldu, 1929'da Topkapı Sarayı'nda yeniden bulundu.\n\n"
                 "Kaynaklar: Wikipedia (Piri Reis map), Ohio State University harita arşivi.\n\n"
                 "#tarih #pirireis #osmanlı #harita #ilginçbilgiler #shorts"),
    tags="piri reis haritası, piri reis, osmanlı tarihi, topkapı sarayı, az bilinen tarih, tarih shorts",
  ),
]
