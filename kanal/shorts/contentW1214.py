# -*- coding: utf-8 -*-
# Hafta 2026-12-14: Tarihin Dipnotu (TR) + Kapanmayan Dosyalar (TR) / Old Case Files Archive (EN)
PALH = dict(bg1=(30,22,16), bg2=(8,6,4), accent=(232,180,90), ink=(246,238,226), dim=(196,180,160))
PALC = {"bg1": (26, 16, 16), "bg2": (6, 4, 4), "accent": (214, 64, 52), "ink": (244, 238, 230), "dim": (190, 176, 168)}
Z = lambda a, b, p, q: [a, b, list(p), list(q)]
DEFKB = [1.0, 1.18, [0.5, 0.45], [0.5, 0.5]]

def H(k, h, s, img=None, cap=None, kb=None, ill=None, counter=None):
    d = dict(dur=5.0, kicker=k, head=h, sub=s, kb=kb or DEFKB, fit=True, ill=ill)
    if img: d["img"] = img; d["cap"] = cap
    if counter: d["counter"] = counter
    return d

HT = "\n\n#tarih #ilginçbilgiler #aziliktarih #tarihindipnotu #shorts"
HIST = [
 dict(slug="t14-domuz-savasi", root=98.0,
  title="Bir Domuz Yüzünden Neredeyse Savaş Çıkıyordu 🐖 Domuz Savaşı 1859",
  description="1859'da San Juan Adası'nda vurulan bir domuz, ABD ile İngiltere'yi savaşın eşiğine getirdi. Tek kaybı bir domuz olan 'savaşın' hikâyesi.\n\nKaynaklar: Britannica (Pig War), National Park Service – San Juan Island NHP, Wikipedia (Pig War).\nGörseller (Wikimedia Commons): İngiliz birliklerinin adadan ayrılışı 1872 (kamu malı); sınır haritası (Pfly, CC BY-SA 3.0); George Pickett (kamu malı); San Juan Adası (Buidhe, CC BY-SA 4.0)." + HT,
  tags="domuz savaşı, pig war, san juan adası, abd ingiltere, ilginç tarih, az bilinen tarih, tarih shorts",
  scenes=[
   H("1859","Bir domuz, iki ülkeyi savaşın eşiğine getirdi.","ABD ve İngiltere karşı karşıya.","pig_0.jpg","San Juan Adası, 1872",Z(1.0,1.2,(0.5,0.5),(0.45,0.5))),
   H("SAN JUAN ADASI","İki ülke de adayı sahipleniyordu.","Yerleşimciler yan yana yaşıyordu.","pig_1.jpg","Sınır anlaşmazlığı haritası (Pfly, CC BY-SA)",Z(1.0,1.25,(0.5,0.5),(0.5,0.55))),
   H("15 HAZİRAN","Çiftçi Lyman Cutlar bir domuz vurdu.","Domuz patates tarlasını eşeliyordu.","pig_3.jpg","San Juan Adası (Buidhe, CC BY-SA)",ill=None),
   H("SAHİBİ","Domuz bir İngiliz şirketine aitti.","Tazminat kavgası tutuklama tehdidine döndü.",None,None,ill="question"),
   H("ASKERLER","Pickett komutasında 64 Amerikan askeri.","İngilizler savaş gemileri gönderdi.","pig_4.jpg","George Pickett",Z(1.0,1.2,(0.5,0.35),(0.5,0.3)),counter=(0,64,""," asker")),
   H("BİRKAÇ HAFTA SONRA","2.000'den fazla İngiliz askeri ve denizcisi.","Karşılarında yüzlerce Amerikalı.","pig_0.jpg","İngiliz kampı, San Juan",Z(1.3,1.5,(0.4,0.5),(0.6,0.5)),counter=(0,2000,""," kişi")),
   H("AMİRAL BAYNES","Bir domuz için savaş? Asla.","İngiliz amiral ateş açmayı reddetti.",None,None,ill="question"),
   H("1872","Ada hakemlikle ABD'ye verildi.","Savaşın tek kaybı: o domuz.","pig_1.jpg","San Juan Adaları",Z(1.25,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(slug="t15-yazsiz-yil", root=88.0,
  title="Yazın Ortasında Kar Yağdı ❄️ Yazsız Yıl 1816",
  description="1815'te Tambora Yanardağı patladı ve 1816'da Kuzey Yarımküre'ye yaz gelmedi. Kıtlık, isyanlar ve Frankenstein'ın doğuşu.\n\nKaynaklar: Britannica (Year Without a Summer), NASA Earth Observatory, Wikipedia (Year Without a Summer).\nGörseller (Wikimedia Commons): Rotterdam balık pazarı 1816, J.A. Langendijk (kamu malı); 1816 yaz sıcaklık anomalisi haritası (Giorgiogp2, CC BY-SA 3.0); Skansen Kronan 1816, C.G. Ulfsparre (kamu malı); Wörgl 1816 anma plaketi (Renardo la vulpo, CC BY-SA 4.0)." + HT,
  tags="yazsız yıl, 1816, tambora, frankenstein, mary shelley, ilginç tarih, tarih shorts",
  scenes=[
   H("1816","Kuzey Yarımküre'ye yaz hiç gelmedi.","Takvim yazdı. Hava kıştı.","summer1816_4.jpg","Wörgl, 1816 anma plaketi (CC BY-SA)",Z(1.0,1.2,(0.5,0.45),(0.5,0.5))),
   H("NİSAN 1815","Tambora Yanardağı patladı.","Kayıtlı tarihin en güçlülerinden biri.",None,None,ill="question"),
   H("KÜL VE KÜKÜRT","Güneş ışığı perdelendi.","Bütün dünyada.","summer1816_1.jpg","1816 yaz sıcaklık anomalisi (Giorgiogp2, CC BY-SA)",Z(1.0,1.2,(0.5,0.5),(0.4,0.5))),
   H("HAZİRAN 1816","Amerika'da kar yağdı.","Yazın ortasında göller buz tuttu.","summer1816_3.jpg","Skansen Kronan, 1816 – C.G. Ulfsparre",Z(1.0,1.2,(0.5,0.5),(0.5,0.4))),
   H("AVRUPA","Hasat çöktü, fiyatlar fırladı.","Kıtlık ve açlık isyanları.","summer1816_0.jpg","Rotterdam balık pazarı, 1816 – J.A. Langendijk",Z(1.0,1.3,(0.3,0.5),(0.7,0.5))),
   H("CENEVRE GÖLÜ","Yağmura mahsur kalan yazarlar…","…bir korku hikâyesi yarışması yaptı.",None,None,ill="question"),
   H("MARY SHELLEY","18 yaşında Frankenstein'ı yazmaya başladı.","O yağmurlu günlerde.","summer1816_1.jpg","1816 yazı",Z(1.3,1.5,(0.3,0.5),(0.35,0.45)),counter=(0,18,""," yaşında")),
   H("SONUÇ","En ünlü canavar bir yanardağın gölgesinde doğdu.","Takip et, tarih sandığından tuhaf.","summer1816_4.jpg","Wörgl, 1816",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(slug="t16-lagari-hasan-celebi", root=92.0,
  title="Roketle Uçan İlk İnsan Bir Osmanlı mıydı? 🚀 Lâgari Hasan Çelebi 1633",
  description="Evliya Çelebi'ye göre 1633'te Lâgari Hasan Çelebi, barutla dolu bir fişeğe binip İstanbul semalarına yükseldi. Efsane mi, gerçek mi?\n\nKaynaklar: Evliya Çelebi, Seyahatname; TDV İslâm Ansiklopedisi (Hasan Çelebi, Lâgarî); Wikipedia (Lagâri Hasan Çelebi). Not: Olayın tek kaynağı Seyahatname'dir.\nGörseller (Wikimedia Commons): Sultan IV. Murad portreleri – John Young ve 17. yy Osmanlı minyatürü (Topkapı Sarayı Müzesi Kütüphanesi) (kamu malı); Amurat IV gravürü (Musea Brugge, CC0); 17. yy Osmanlı yastık kılıfı, Sakıp Sabancı Müzesi (Dosseman, CC BY-SA 4.0)." + HT,
  tags="lagari hasan çelebi, evliya çelebi, ilk roket, osmanlı, 4. murad, ilginç tarih, tarih shorts",
  scenes=[
   H("1633 · İSTANBUL","Bir adam kendini gökyüzüne fırlattı.","…anlatılana göre.","lagari_4.jpg","17. yy Osmanlı kumaşı (Dosseman, CC BY-SA)",Z(1.0,1.2,(0.5,0.5),(0.5,0.4))),
   H("LÂGARİ HASAN ÇELEBİ","Tek kaynak: Evliya Çelebi.","Seyahatname.","lagari_3.jpg","Amurat IV gravürü (Musea Brugge, CC0)",Z(1.0,1.15,(0.5,0.4),(0.5,0.35))),
   H("ŞENLİK","Kaya Sultan'ın doğumu kutlanıyordu.","Sultan IV. Murad'ın kızı.","lagari_1.jpg","IV. Murad – John Young",Z(1.0,1.2,(0.5,0.35),(0.5,0.3))),
   H("FİŞEK","Yedi kollu dev bir fişek.","Elli okka barut macunu.",None,None,ill="question"),
   H("SARAYBURNU","Fitil ateşlendi.","Padişahın gözü önünde.","lagari_2.jpg","IV. Murad, 17. yy minyatürü (Topkapı)",Z(1.0,1.25,(0.5,0.4),(0.5,0.35))),
   H("KARTAL KANATLARI","Süzülerek denize indi.","Yüzerek padişahın huzuruna çıktı.","lagari_4.jpg","17. yy Osmanlı kumaşı",Z(1.3,1.5,(0.5,0.4),(0.5,0.6))),
   H("ÖDÜL","Bir kese akçe ve sipahilik dirliği.","Padişah memnun kaldı.","lagari_1.jpg","IV. Murad – John Young",Z(1.2,1.4,(0.5,0.4),(0.5,0.3))),
   H("EFSANE Mİ?","Kanıtlanamıyor.","Ama doğruysa, roketle uçan ilk insan bir Osmanlı'ydı.",None,None,ill="question"),
  ]),
 dict(slug="t17-buyuk-pis-koku", root=84.0,
  title="Londra Kendi Kokusunda Boğuldu 🤢 Büyük Pis Koku 1858",
  description="1858 yazında Thames Nehri dev bir lağım çukuruna döndü. Koku Parlamento'ya ulaşınca Londra'nın modern kanalizasyonu doğdu.\n\nKaynaklar: Britannica (Great Stink), UK Parliament (The Great Stink), Wikipedia (Great Stink).\nGörseller (Wikimedia Commons): Punch dergisi karikatürleri, 1855–1858 – John Leech ve diğerleri (kamu malı)." + HT,
  tags="büyük pis koku, great stink, londra 1858, thames, bazalgette, ilginç tarih, tarih shorts",
  scenes=[
   H("YAZ 1858","Londra kendi kokusunda boğuldu.","Ve bu bir mecaz değil.","stink_3.jpg","Punch, 1858",Z(1.0,1.2,(0.5,0.4),(0.5,0.5))),
   H("THAMES","Lağımlar doğrudan nehre akıyordu.","Yüzyıllardır.","stink_1.jpg","Punch karikatürü (kamu malı)",Z(1.0,1.25,(0.5,0.5),(0.6,0.6))),
   H("BÜYÜK PİS KOKU","Nehir, güneşte kaynayan bir lağım çukuru.","Gazeteler böyle adlandırdı.","stink_0.jpg","Faraday ve Thames Baba – Punch, 1855",Z(1.0,1.25,(0.4,0.5),(0.3,0.5))),
   H("PARLAMENTO","Koku meclise kadar ulaştı.","Pencerelere kireçli perdeler asıldı.",None,None,ill="question"),
   H("KARAR","Yıllardır ertelenen karar…","…birkaç haftada alındı.","stink_3.jpg","Punch, 1858",Z(1.3,1.5,(0.5,0.3),(0.5,0.4))),
   H("BAZALGETTE","Şehrin altına dev bir kanalizasyon ağı.","Mühendis Joseph Bazalgette'in görevi.",None,None,ill="question"),
   H("TÜNELLER","Yüzlerce kilometre tuğla tünel.","Kolera salgınları sona erdi.","stink_1.jpg","Punch karikatürü",Z(1.3,1.1,(0.5,0.5),(0.4,0.4))),
   H("BUGÜN","Sistemin büyük kısmı hâlâ çalışıyor.","Bir koku, bir şehri kurtardı.","stink_0.jpg","Punch, 1855",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(slug="t18-gulme-salgini", root=104.0,
  title="Bir Okul Gülme Yüzünden Kapandı 😂 Tanganyika 1962",
  description="1962'de Tanganyika'da bir kız okulunda başlayan gülme krizleri yayıldı, okullar kapandı. Tarihin en tuhaf salgınlarından biri.\n\nKaynaklar: Wikipedia (Tanganyika laughter epidemic); Rankin & Philip, Central African Journal of Medicine (1963); Radiolab.\nGörseller (Wikimedia Commons): Kashasha okulu ve Kashasha'daki bir yapı (Tanzania, CC BY-SA 4.0); Bukoba, Victoria Gölü, 1910'lar (kamu malı)." + HT,
  tags="gülme salgını, tanganyika 1962, kitlesel psikojenik hastalık, kashasha, ilginç tarih, tarih shorts",
  scenes=[
   H("1962 · AFRİKA","Bir okul gülme yüzünden kapandı.","Gerçek bir salgın.","laughter_1.jpg","Kashasha okulu (Tanzania, CC BY-SA)",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   H("30 OCAK","Kashasha kız yatılı okulu.","Üç öğrenci durmadan gülmeye başladı.","laughter_1.jpg","Kashasha (CC BY-SA)",Z(1.3,1.5,(0.4,0.5),(0.6,0.5))),
   H("KRİZLER","Birkaç saatten 16 güne kadar.","Sınıftan sınıfa yayıldı.",None,None,ill="question"),
   H("159 ÖĞRENCİ","95'i etkilendi.","Öğretmenlere hiç bulaşmadı.",None,None,ill="question"),
   H("MART","Okul kapatıldı.","Gülme köylere de yayıldı.","laughter_0.jpg","Kashasha (Tanzania, CC BY-SA)",Z(1.0,1.2,(0.5,0.5),(0.5,0.5))),
   H("YAKLAŞIK 1.000 KİŞİ","14 okul geçici olarak kapandı.","Kaynaklara göre.","laughter_4.jpg","Bukoba, Victoria Gölü (kamu malı)",Z(1.0,1.25,(0.5,0.5),(0.5,0.5)),counter=(0,1000,""," kişi")),
   H("AÇIKLAMA","Kitlesel psikojenik hastalık.","Stres ve büyük toplumsal değişim.",None,None,ill="question"),
   H("18 AY SONRA","Salgın kendiliğinden söndü.","Takip et, tarih sandığından tuhaf.","laughter_1.jpg","Kashasha",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(slug="t19-kova-savasi", root=94.0,
  title="Bir Tahta Kova İçin Savaş mı? 🪣 Kova Savaşı 1325",
  description="1325'te Bologna ile Modena arasındaki Zappolino Savaşı'nın sembolü bir tahta kova oldu. Kova hâlâ Modena'da duruyor.\n\nKaynaklar: Britannica (Battle of Zappolino), Wikipedia (War of the Bucket), Alessandro Tassoni – La secchia rapita (1622).\nGörseller (Wikimedia Commons): Ghirlandina Kulesi, Modena (SIG SG 510, CC0; Libera latino, CC BY-SA 4.0; Capry26, CC BY-SA 4.0); Ghirlandina sütun başlığı (Alien life form, CC BY-SA 3.0)." + HT,
  tags="kova savaşı, zappolino, modena, bologna, secchia rapita, ilginç tarih, tarih shorts",
  scenes=[
   H("ORTA ÇAĞ İTALYASI","Bir tahta kova savaş sembolü oldu.","Evet, bir kova.","bucket_3.jpg","Ghirlandina, Modena (Libera latino, CC BY-SA)",Z(1.0,1.2,(0.5,0.3),(0.5,0.5))),
   H("1325","Bologna ve Modena.","Yıllardır birbirine düşman iki komşu.","bucket_4.jpg","Modena (Capry26, CC BY-SA)",Z(1.0,1.2,(0.5,0.4),(0.5,0.6))),
   H("EFSANE","Modenalılar bir kuyudan kova çaldı.","Savaş bu yüzden çıktı… mı?",None,None,ill="question"),
   H("GERÇEK","Modena bir Bologna kalesini aldı.","Asıl sebep buydu.","bucket_0.jpg","Ghirlandina sütun başlığı (CC BY-SA)",Z(1.0,1.2,(0.5,0.4),(0.5,0.5))),
   H("15 KASIM 1325","Zappolino'da iki ordu karşılaştı.","Bologna kat kat kalabalıktı.",None,None,ill="question"),
   H("SÜRPRİZ","Sayıca az olan Modena kazandı.","Bologna'nın kapılarına dayandı.","bucket_4.jpg","Modena",Z(1.3,1.5,(0.5,0.5),(0.5,0.4))),
   H("GANİMET","Kova Modena'ya götürüldü.","Alaycı bir destanla efsaneleşti.","bucket_2.jpg","Ghirlandina Kulesi (CC0)",Z(1.0,1.2,(0.5,0.5),(0.5,0.4))),
   H("BUGÜN","Kova hâlâ Modena'da.","Bologna onu hiç geri alamadı.","bucket_3.jpg","Ghirlandina, Modena",Z(1.2,1.0,(0.5,0.4),(0.5,0.5))),
  ]),
 dict(slug="t20-lale-cilginligi", root=100.0,
  title="Bir Lale Soğanı Bir Ev Fiyatına mı Satıldı? 🌷 Lale Çılgınlığı 1637",
  description="17. yüzyıl Hollanda'sında lale soğanları servet değerindeydi. Şubat 1637'de fiyatlar bir anda çöktü. Tarihin ilk büyük spekülatif balonu.\n\nKaynaklar: Britannica (Tulip mania), Anne Goldgar – Tulipmania (2007), Wikipedia (Tulip mania).\nGörseller (Wikimedia Commons): Jan Brueghel the Younger – Lale Çılgınlığı Hicvi (kamu malı); Hendrik Pot – Flora'nın Ahmaklar Arabası (kamu malı); Tooneel van Flora, 1637 (kamu malı); lale fiyat endeksi grafiği (Encik Tekateki, CC BY-SA 4.0)." + HT,
  tags="lale çılgınlığı, tulip mania, hollanda 1637, ekonomik balon, ilginç tarih, tarih shorts",
  scenes=[
   H("17. YÜZYIL","Bir lale soğanı, bir ev değerinde.","Öyle anlatılırdı.","tulip_3.jpg","Lale Çılgınlığı Hicvi – Jan Brueghel II",Z(1.0,1.2,(0.5,0.5),(0.4,0.5))),
   H("OSMANLI'DAN","Lale Avrupa'ya Osmanlı'dan gitti.","Adı bile 'tülbent'ten geliyor.","tulip_0.jpg","Lale Çılgınlığı Alegorisi – Jan Brueghel II",Z(1.0,1.25,(0.5,0.5),(0.6,0.5))),
   H("1593 · LEIDEN","Carolus Clusius soğanları yetiştirdi.","Her şey bir bahçede başladı.",None,None,ill="question"),
   H("SEMPER AUGUSTUS","Beyaz yapraklar, kırmızı alevler.","En gözde lale.","tulip_0.jpg","Jan Brueghel II",Z(1.3,1.5,(0.4,0.4),(0.6,0.5))),
   H("KIŞ 1636","Soğanlar meyhanelerde satılıyordu.","Daha topraktan çıkmadan, senetle.","tulip_4.jpg","Tooneel van Flora, 1637",Z(1.0,1.2,(0.5,0.3),(0.5,0.6))),
   H("ŞUBAT 1637","Haarlem'de alıcılar ortadan kayboldu.","Fiyatlar çöktü.","tulip_1.jpg","Lale fiyat endeksi (Encik Tekateki, CC BY-SA)",Z(1.0,1.2,(0.4,0.5),(0.6,0.5))),
   H("ABARTI MI?","Broşürler iflas hikâyeleriyle doldu.","Tarihçiler: yıkım daha küçüktü.","tulip_2.jpg","Flora'nın Ahmaklar Arabası – Hendrik Pot",Z(1.0,1.25,(0.5,0.5),(0.4,0.5))),
   H("MİRAS","Tarihin ilk büyük spekülatif balonu.","Takip et, tarih sandığından tuhaf.","tulip_3.jpg","Jan Brueghel II",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
]
for v in HIST:
    v["palette"] = PALH; v["lang"] = "tr"; v["channel"] = "TARİHİN DİPNOTU"

# ---------------- SUÇ ----------------
def S(img, cap, k, h, s, kb=None, ill=None):
    d = {"dur": 5.0, "kicker": k, "head": h, "sub": s, "img": img, "cap": cap, "ill": ill, "kb": kb or DEFKB, "fit": True}
    if img is None: d.pop("img"); d.pop("cap")
    return d
CT = "\n\n#gerçeksuç #gizem #çözülemeyenvakalar #kapanmayandosyalar #shorts"
CE = "\n\n#truecrime #unsolved #mystery #coldcase #shorts"
CASES = [
 dict(key="gardner", root=55.0,
  tr=dict(title="Sahte Polisler Müzeden 13 Eser Çaldı 🖼️ Gardner Soygunu 1990",
   desc="18 Mart 1990 gecesi polis kılığındaki iki adam Boston'daki Isabella Stewart Gardner Müzesi'nden Rembrandt ve Vermeer dahil 13 eser çaldı. Tarihin en büyük çözülmemiş sanat soygunu.\n\nKaynaklar: FBI (Gardner Museum Theft), Isabella Stewart Gardner Museum, Guinness World Records (2026).\nGörseller (Wikimedia Commons): Müze avlusu (Sintakso, CC BY-SA 4.0; King of Hearts, CC BY-SA 4.0)." + CT,
   tags="gardner müzesi soygunu, sanat soygunu, rembrandt, vermeer, çözülemeyen vaka, gerçek suç, kapanmayan dosyalar"),
  en=dict(title="Fake Cops Stole 13 Masterpieces 🖼️ The Gardner Heist, 1990",
   desc="On the night of March 18, 1990, two men dressed as police officers stole 13 works, including a Rembrandt and a Vermeer, from Boston's Isabella Stewart Gardner Museum. The biggest unsolved art theft in history.\n\nSources: FBI (Gardner Museum Theft), Isabella Stewart Gardner Museum, Guinness World Records (2026).\nImages (Wikimedia Commons): museum courtyard (Sintakso, CC BY-SA 4.0; King of Hearts, CC BY-SA 4.0)." + CE,
   tags="gardner museum heist, art theft, rembrandt, vermeer, unsolved, true crime, old case files"),
  sc=[
   ("gardner_3.jpg","Isabella Stewart Gardner Müzesi (CC BY-SA)","Isabella Stewart Gardner Museum (CC BY-SA)","18 MART 1990","Kapıda iki polis.","Boston, gece yarısını geçiyor.","MARCH 18, 1990","Two police officers at the door.","Boston, after midnight.",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   (None,None,None,"İHBAR","Bekçi kapıyı açtı.","Ama onlar polis değildi.","A CALL","The guard let them in.","They were not police.","question"),
   ("gardner_1.jpg","Müze avlusu (Sintakso, CC BY-SA)","Museum courtyard (Sintakso, CC BY-SA)","81 DAKİKA","Bekçiler bodruma bağlandı.","Hırsızlar müzede dolaştı.","81 MINUTES","The guards were tied up.","The thieves walked the halls.",Z(1.0,1.25,(0.5,0.5),(0.5,0.4))),
   ("gardner_2.jpg","Müze avlusu (Sintakso, CC BY-SA)","Museum courtyard (Sintakso, CC BY-SA)","13 ESER","Rembrandt'ın tek deniz manzarası.","Ve Vermeer'in Konser'i.","13 WORKS","Rembrandt's only seascape.","And Vermeer's The Concert.",Z(1.0,1.2,(0.5,0.5),(0.5,0.55))),
   (None,None,None,"KAYITLAR","Kamera kayıtlarını da aldılar.","İz bırakmadılar.","THE TAPES","They took the security tapes too.","No trace left behind.","question"),
   ("gardner_4.jpg","Gardner Müzesi (CC BY-SA)","Gardner Museum (CC BY-SA)","REKOR","Yüz milyonlarca dolar.","Çözülmemiş en büyük sanat soygunu.","A RECORD","Hundreds of millions of dollars.","The biggest unsolved art theft.",Z(1.0,1.25,(0.5,0.5),(0.5,0.5))),
   (None,None,None,"ÖDÜL","10 milyon dolar.","Eserleri geri getirecek bilgiye.","REWARD","$10 million.","For information that returns the art.","question"),
   ("gardner_3.jpg","Gardner Müzesi","Gardner Museum","DOSYA AÇIK","Boş çerçeveler hâlâ duvarda.","Geri dönecekleri günü bekliyor.","CASE OPEN","The empty frames still hang.","Waiting for the art to come home.",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(key="maxheadroom", root=60.0,
  tr=dict(title="Chicago'da Televizyonu Maskeli Bir Adam Ele Geçirdi 📺 1987",
   desc="22 Kasım 1987'de Chicago'da iki televizyon kanalının yayınına maskeli bir adam sızdı. Faili hiç bulunamayan yayın korsanlığı.\n\nKaynaklar: Wikipedia (Max Headroom signal hijacking), Chicago Tribune arşivi (1987), Vice/Motherboard.\nGörsel (Wikimedia Commons): WGN-TV tabelası (Arvell Dorsey Jr., CC BY 2.0)." + CT,
   tags="max headroom olayı, yayın korsanlığı, chicago 1987, wgn, çözülemeyen vaka, gerçek suç, kapanmayan dosyalar"),
  en=dict(title="A Masked Man Hijacked Chicago TV 📺 1987",
   desc="On November 22, 1987, a masked man broke into the broadcasts of two Chicago TV stations. The hijacker was never found.\n\nSources: Wikipedia (Max Headroom signal hijacking), Chicago Tribune archive (1987), Vice/Motherboard.\nImage (Wikimedia Commons): WGN-TV sign (Arvell Dorsey Jr., CC BY 2.0)." + CE,
   tags="max headroom incident, signal hijacking, chicago 1987, wgn, unsolved, true crime, old case files"),
  sc=[
   ("maxheadroom_2.jpg","WGN-TV tabelası (A. Dorsey Jr., CC BY)","WGN-TV sign (A. Dorsey Jr., CC BY)","22 KASIM 1987","Ekranda tuhaf bir yüz.","Chicago, akşam haberleri.","NOVEMBER 22, 1987","A strange face on screen.","Chicago, evening news.",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   (None,None,None,"WGN","Spor haberleri kesildi.","Yerine maskeli bir adam.","WGN","The sports news cut out.","A masked man appeared.","question"),
   (None,None,None,"30 SANİYE","Ses yok. Sadece uğultu.","Frekans değişti, adam kayboldu.","UNDER 30 SECONDS","No sound. Just a buzz.","Engineers switched frequency.","question"),
   ("maxheadroom_2.jpg","WGN-TV","WGN-TV","İKİ SAAT SONRA","Yine aynı maske.","Bu kez başka bir kanalda.","TWO HOURS LATER","The same mask.","On another channel.",Z(1.3,1.5,(0.5,0.4),(0.5,0.6))),
   (None,None,None,"90 SANİYE","Anlamsız sözler, şarkılar.","Kameraya garip hareketler.","90 SECONDS","Rambling, humming.","Strange gestures to the camera.","question"),
   (None,None,None,"UZMANLIK","Yayını ele geçirmek zordu.","Teknik bilgi ve ekipman gerekiyordu.","EXPERTISE","Hijacking a signal is hard.","It took skill and equipment.","question"),
   ("maxheadroom_2.jpg","WGN-TV","WGN-TV","SORUŞTURMA","FCC ve FBI devrede.","Yüzlerce ipucu incelendi.","INVESTIGATION","The FCC and FBI stepped in.","Hundreds of leads.",Z(1.0,1.2,(0.5,0.5),(0.5,0.5))),
   (None,None,None,"DOSYA AÇIK","Maskenin ardındaki kişi?","Hâlâ bilinmiyor.","CASE OPEN","Who was behind the mask?","Still unknown.","question"),
  ]),
 dict(key="isdal", root=52.0,
  tr=dict(title="Sekiz Sahte Kimlikli Gizemli Kadın 🧳 Isdal Kadını 1970",
   desc="29 Kasım 1970'te Norveç'te Isdalen vadisinde bulunan kadının etiketleri sökülmüş eşyaları, sahte kimlikleri ve şifreli notları vardı. Gerçek adı hâlâ bilinmiyor.\n\nKaynaklar: NRK ve BBC – Death in Ice Valley (2018), Wikipedia (Isdal Woman).\nGörseller (Wikimedia Commons): Isdalen, Bergen – eski kartpostallar (kamu malı); J.C. Dahl – Isdalen (1842, kamu malı); Ulriken'den Bergen (Ciara Ní Riain, CC BY-SA 4.0)." + CT,
   tags="isdal kadını, isdalen, bergen 1970, casus, çözülemeyen vaka, gerçek suç, kapanmayan dosyalar"),
  en=dict(title="The Woman With Eight Fake Identities 🧳 The Isdal Woman, 1970",
   desc="On November 29, 1970, a woman was found in Norway's Isdalen valley. Labels removed, fake identities, coded notes. Her real name is still unknown.\n\nSources: NRK & BBC – Death in Ice Valley (2018), Wikipedia (Isdal Woman).\nImages (Wikimedia Commons): Isdalen, Bergen – vintage postcards (public domain); J.C. Dahl – Isdalen (1842, public domain); Bergen from Ulriken (Ciara Ní Riain, CC BY-SA 4.0)." + CE,
   tags="isdal woman, isdalen, bergen 1970, spy, unsolved, true crime, old case files"),
  sc=[
   ("isdal_1.jpg","Isdalen, Bergen (kamu malı)","Isdalen, Bergen (public domain)","29 KASIM 1970","Isdalen vadisi, Norveç.","Yürüyüşçüler bir kadın buldu.","NOVEMBER 29, 1970","Isdalen valley, Norway.","Hikers found a woman.",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   (None,None,None,"ETİKETLER","Hepsi sökülmüş ya da silinmiş.","Kim olduğu belli değildi.","THE LABELS","All removed or scrubbed.","No way to tell who she was.","question"),
   ("isdal_4.jpg","Bergen (C. Ní Riain, CC BY-SA)","Bergen (C. Ní Riain, CC BY-SA)","TREN GARI","İki bavul.","Astarda gizli Alman markı.","THE STATION","Two suitcases.","German marks hidden in the lining.",Z(1.0,1.25,(0.5,0.5),(0.5,0.6))),
   (None,None,None,"ŞİFRELİ NOTLAR","Peruklar, haritalar, kodlar.","Notlar şehirleri ve tarihleri gösteriyordu.","CODED NOTES","Wigs, maps, codes.","The notes listed cities and dates.","question"),
   ("isdal_2.jpg","Isdalen – J.C. Dahl, 1842","Isdalen – J.C. Dahl, 1842","8 KİMLİK","En az sekiz sahte isim.","Her otelde başka biri.","8 IDENTITIES","At least eight false names.","Someone new at every hotel.",Z(1.0,1.2,(0.5,0.5),(0.4,0.5))),
   (None,None,None,"RESMÎ SONUÇ","İntihar.","Ama casusluk iddiaları hiç bitmedi.","OFFICIAL VERDICT","Suicide.","But the spy theories never stopped.","question"),
   ("isdal_0.jpg","Isdalen, Bergen (kamu malı)","Isdalen, Bergen (public domain)","2017","Diş analizi: 1930 civarı doğum.","Nürnberg yakınları, Almanya.","2017","Tooth analysis: born around 1930.","Near Nuremberg, Germany.",Z(1.0,1.2,(0.5,0.5),(0.5,0.5))),
   ("isdal_1.jpg","Isdalen, Bergen","Isdalen, Bergen","DOSYA AÇIK","Yarım asır geçti.","Gerçek adı hâlâ bilinmiyor.","CASE OPEN","Half a century later.","Her real name is still unknown.",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(key="jim", root=57.0,
  tr=dict(title="İpek Kralı Yürüyüşe Çıktı ve Bir Daha Görülmedi 🌿 Jim Thompson 1967",
   desc="26 Mart 1967'de 'Tay İpeği Kralı' Jim Thompson, Malezya'nın Cameron Dağları'nda kısa bir yürüyüşe çıktı ve bir daha hiç görülmedi.\n\nKaynaklar: Wikipedia (Disappearance of Jim Thompson), TIME (1967), Bangkok Post, New Straits Times (2017).\nGörseller (Wikimedia Commons): Cameron Dağları yosun ormanı (G. Mannaerts, CC BY-SA 4.0; Pro QueeNia, CC BY-SA 4.0; Adam Jones, CC BY-SA 2.0)." + CT,
   tags="jim thompson, ipek kralı, cameron highlands, kayıp, çözülemeyen vaka, gerçek suç, kapanmayan dosyalar"),
  en=dict(title="The Silk King Went for a Walk and Vanished 🌿 Jim Thompson, 1967",
   desc="On March 26, 1967, 'Thai Silk King' Jim Thompson went for a short walk in Malaysia's Cameron Highlands and was never seen again.\n\nSources: Wikipedia (Disappearance of Jim Thompson), TIME (1967), Bangkok Post, New Straits Times (2017).\nImages (Wikimedia Commons): Cameron Highlands mossy forest (G. Mannaerts, CC BY-SA 4.0; Pro QueeNia, CC BY-SA 4.0; Adam Jones, CC BY-SA 2.0)." + CE,
   tags="jim thompson, thai silk king, cameron highlands, missing, unsolved, true crime, old case files"),
  sc=[
   ("jim_1.jpg","Cameron Dağları (G. Mannaerts, CC BY-SA)","Cameron Highlands (G. Mannaerts, CC BY-SA)","26 MART 1967","Paskalya Pazarı.","Cameron Dağları, Malezya.","MARCH 26, 1967","Easter Sunday.","Cameron Highlands, Malaysia.",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   ("jim_0.jpg","Cameron Dağları ormanı (Pro QueeNia, CC BY-SA)","Cameron Highlands forest (Pro QueeNia, CC BY-SA)","JIM THOMPSON","Kısa bir yürüyüşe çıktı.","Öğleden sonra.","JIM THOMPSON","A short afternoon walk.","Nothing unusual.",Z(1.0,1.2,(0.5,0.5),(0.5,0.4))),
   (None,None,None,"GEÇMİŞİ","Savaşta OSS için çalıştı.","Amerikan istihbaratı.","HIS PAST","He served with the OSS.","America's wartime intelligence.","question"),
   (None,None,None,"İPEK KRALI","Tay ipeğini dünyaya tanıttı.","Bangkok'ta bir efsane.","THE SILK KING","He took Thai silk to the world.","A legend in Bangkok.","question"),
   (None,None,None,"O GÜN","Evden çıktı.","Bir daha hiç görülmedi.","THAT DAY","He walked out.","He was never seen again.","question"),
   ("jim_1.jpg","Cameron Dağları (G. Mannaerts, CC BY-SA)","Cameron Highlands (G. Mannaerts, CC BY-SA)","500+ KİŞİ","Takip köpekleri, günlerce arama.","Tek bir iz bile yok.","500+ SEARCHERS","Tracker dogs, days of searching.","Not a single trace.",Z(1.3,1.5,(0.4,0.5),(0.6,0.5))),
   (None,None,None,"TEORİLER","Kayboldu mu? Kaçırıldı mı?","2017: bir belgesel gerillaları işaret etti.","THEORIES","Lost? Kidnapped? Targeted?","2017: a film blamed guerrillas.","question"),
   ("jim_4.jpg","Cameron Dağları (Adam Jones, CC BY-SA)","Cameron Highlands (Adam Jones, CC BY-SA)","DOSYA AÇIK","Bangkok'taki evi bugün müze.","Ona ne olduğu hâlâ bilinmiyor.","CASE OPEN","His Bangkok house is a museum.","His fate is still unknown.",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(key="flannan", root=50.0,
  tr=dict(title="Fenerden Üç Bekçi İz Bırakmadan Kayboldu 🌊 Flannan Adaları 1900",
   desc="Aralık 1900'de İskoçya'daki Flannan Adaları fenerinin üç bekçisi ortadan kayboldu. Resmî açıklama dev bir dalga; ama hiçbiri bulunamadı.\n\nKaynaklar: Northern Lighthouse Board, Wikipedia (Flannan Isles Lighthouse), Joseph Moore'un raporu (1900).\nGörseller (Wikimedia Commons / geograph.org.uk): Chris Downer ve JJM, CC BY-SA 2.0." + CT,
   tags="flannan adaları, deniz feneri gizemi, iskoçya 1900, kayıp bekçiler, çözülemeyen vaka, kapanmayan dosyalar"),
  en=dict(title="Three Lighthouse Keepers Vanished 🌊 The Flannan Isles, 1900",
   desc="In December 1900, the three keepers of the Flannan Isles lighthouse in Scotland disappeared. The official answer was a giant wave, but none of them was ever found.\n\nSources: Northern Lighthouse Board, Wikipedia (Flannan Isles Lighthouse), Joseph Moore's report (1900).\nImages (Wikimedia Commons / geograph.org.uk): Chris Downer and JJM, CC BY-SA 2.0." + CE,
   tags="flannan isles, lighthouse mystery, scotland 1900, missing keepers, unsolved, old case files"),
  sc=[
   ("flannan_0.jpg","Flannan Adaları feneri (C. Downer, CC BY-SA)","Flannan Isles lighthouse (C. Downer, CC BY-SA)","ARALIK 1900","Fener karanlıkta kaldı.","Issız Flannan Adaları, İskoçya.","DECEMBER 1900","The light went dark.","The remote Flannan Isles, Scotland.",Z(1.0,1.2,(0.5,0.5),(0.5,0.45))),
   (None,None,None,"ÜÇ BEKÇİ","Ducat, Marshall, MacArthur.","Fenerde görevliydiler.","THREE KEEPERS","Ducat, Marshall, MacArthur.","On duty at the light.","question"),
   ("flannan_3.jpg","Eilean Mòr (C. Downer, CC BY-SA)","Eilean Mòr (C. Downer, CC BY-SA)","FIRTINA","Yardım gemisi geç kaldı.","Ancak 26 Aralık'ta ulaştı.","THE STORM","The relief ship was delayed.","It arrived on December 26.",Z(1.0,1.25,(0.5,0.5),(0.6,0.5))),
   ("flannan_1.jpg","Fener, kuzeyden (C. Downer, CC BY-SA)","The lighthouse (C. Downer, CC BY-SA)","JOSEPH MOORE","Fenere girdi.","İçeride kimse yoktu.","JOSEPH MOORE","He went inside.","No one was there.",Z(1.0,1.3,(0.5,0.5),(0.5,0.3))),
   (None,None,None,"YAĞMURLUK","Biri hâlâ askıdaydı.","Biri korunmasız dışarı çıkmıştı.","THE OILSKIN","One coat still on its hook.","One man went out unprotected.","question"),
   ("flannan_4.jpg","Eilean Mòr (C. Downer, CC BY-SA)","Eilean Mòr (C. Downer, CC BY-SA)","BATI İSKELESİ","Korkuluklar bükülmüştü.","Ağır bir kaya yerinden oynamıştı.","WEST LANDING","Railings were bent.","A heavy rock had moved.",Z(1.0,1.25,(0.5,0.5),(0.5,0.5))),
   ("flannan_2.jpg","St. Flannan hücresi ve fener (JJM, CC BY-SA)","St Flannan's Cell and the light (JJM, CC BY-SA)","RESMÎ SONUÇ","Dev bir dalga.","Ama hiçbiri bulunamadı.","OFFICIAL VERDICT","A giant wave.","But none was ever found.",Z(1.0,1.2,(0.5,0.5),(0.5,0.4))),
   ("flannan_0.jpg","Flannan Adaları feneri","Flannan Isles lighthouse","DOSYA AÇIK","Günlükler uydurmaydı.","Gerçeği kimse bilmiyor.","CASE OPEN","The spooky logbooks were made up.","The truth is still unknown.",Z(1.2,1.0,(0.5,0.5),(0.5,0.5))),
  ]),
 dict(key="leprince", root=62.0,
  tr=dict(title="Sinemanın Mucidi Trenden Hiç İnmedi 🎞️ Louis Le Prince 1890",
   desc="16 Eylül 1890'da sinemanın öncülerinden Louis Le Prince, Dijon'dan Paris'e giden trene bindi ve bir daha görülmedi. Bavulu bile bulunamadı.\n\nKaynaklar: Wikipedia (Louis Le Prince), Science and Media Museum, BBC.\nGörseller (Wikimedia Commons): Louis Le Prince, 1880'ler (kamu malı); Leeds mavi plaketi (Rcsprinter123, CC BY 3.0)." + CT,
   tags="louis le prince, sinema tarihi, kayıp mucit, edison, çözülemeyen vaka, kapanmayan dosyalar"),
  en=dict(title="The Inventor of Film Never Got Off the Train 🎞️ Louis Le Prince, 1890",
   desc="On September 16, 1890, film pioneer Louis Le Prince boarded a train from Dijon to Paris and was never seen again. Not even his luggage was found.\n\nSources: Wikipedia (Louis Le Prince), Science and Media Museum, BBC.\nImages (Wikimedia Commons): Louis Le Prince, 1880s (public domain); Leeds blue plaque (Rcsprinter123, CC BY 3.0)." + CE,
   tags="louis le prince, film history, missing inventor, edison, unsolved, old case files"),
  sc=[
   ("leprince_0.jpg","Louis Le Prince, 1880'ler","Louis Le Prince, 1880s","16 EYLÜL 1890","Dijon'dan Paris'e bir tren.","Mucit Louis Le Prince yolda.","SEPTEMBER 16, 1890","A train from Dijon to Paris.","Inventor Louis Le Prince aboard.",Z(1.0,1.2,(0.5,0.35),(0.5,0.3))),
   (None,None,None,"PARİS","Kardeşini ziyaretten dönüyordu.","Trenden hiç inmedi.","PARIS","Returning from his brother's.","He never got off.","question"),
   (None,None,None,"HİÇBİR İZ","Ne kendisi, ne bavulu.","Sanki buharlaştı.","NO TRACE","Not him. Not his luggage.","As if he evaporated.","question"),
   ("leprince_1.jpg","Leeds mavi plaketi (CC BY)","Leeds blue plaque (CC BY)","LEEDS, 1888","Bilinen en eski film görüntüleri.","Onun kamerasıyla.","LEEDS, 1888","Some of the oldest film ever.","Shot with his camera.",Z(1.0,1.25,(0.5,0.5),(0.5,0.55))),
   ("leprince_0.jpg","Louis Le Prince","Louis Le Prince","AMERİKA","Buluşunu tanıtmaya hazırlanıyordu.","Sonra kayboldu.","AMERICA","He was about to unveil it.","Then he vanished.",Z(1.3,1.5,(0.5,0.35),(0.5,0.3))),
   (None,None,None,"EDISON","Ün Edison'a gitti.","Patent savaşları başladı.","EDISON","Edison took the fame.","The patent wars began.","question"),
   ("leprince_1.jpg","Leeds mavi plaketi","Leeds blue plaque","ADOLPHE","Oğlu mahkemede tanıklık etti.","Babasının hakkını savundu.","ADOLPHE","His son testified in court.","To defend his father's claim.",Z(1.3,1.1,(0.5,0.5),(0.5,0.4))),
   ("leprince_0.jpg","Louis Le Prince","Louis Le Prince","DOSYA AÇIK","Ona ne oldu?","Sinema tarihinin en büyük sırrı.","CASE OPEN","What happened to him?","Cinema's greatest mystery.",Z(1.2,1.0,(0.5,0.35),(0.5,0.4))),
  ]),
]
CRIME = []
for i, c in enumerate(CASES, 1):
    for lang in ("tr", "en"):
        L = 0 if lang == "tr" else 1
        scenes = []
        for row in c["sc"]:
            img = row[0]; cap = row[1 + L]; k, h, s = row[3 + 3*L: 6 + 3*L]; ex = row[9]
            if isinstance(ex, str): scenes.append(S(img, cap, k, h, s, ill=ex))
            else: scenes.append(S(img, cap, k, h, s, kb=ex))
        CRIME.append({"slug": f"c14{i}-{c['key']}-{lang}", "root": c["root"], "palette": PALC, "lang": lang,
                      "channel": "KAPANMAYAN DOSYALAR" if lang == "tr" else "OLD CASE FILES ARCHIVE",
                      "title": c[lang]["title"], "description": c[lang]["desc"], "tags": c[lang]["tags"], "scenes": scenes})
V = HIST + CRIME
