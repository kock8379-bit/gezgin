/* Anadolu Rehberi – şehir rehberleri (arayüz metinleri i18n.js içinde) */
/* Tarihi tür adları */
window.HIST={
 castle:['Kale','Castle'],fort:['Kale','Fort'],ruins:['Harabe / ören yeri','Ruins'],archaeological_site:['Arkeolojik alan','Archaeological site'],
 monument:['Anıt','Monument'],church:['Tarihi kilise','Historic church'],mosque:['Tarihi cami','Historic mosque'],tomb:['Türbe','Tomb'],
 mausoleum:['Türbe / anıt mezar','Mausoleum'],city_gate:['Şehir kapısı','City gate'],citywalls:['Tarihi sur','City walls'],bridge:['Tarihi köprü','Historic bridge'],
 aqueduct:['Su kemeri','Aqueduct'],palace:['Saray','Palace'],manor:['Konak / köşk','Mansion'],tower:['Tarihi kule','Historic tower'],
 caravanserai:['Kervansaray','Caravanserai'],bath:['Tarihi hamam','Historic bath'],monastery:['Manastır','Monastery'],temple:['Antik tapınak','Ancient temple'],
 fountain:['Tarihi çeşme','Historic fountain'],castle_wall:['Kale suru','Castle wall'],theatre:['Antik tiyatro','Ancient theatre'],amphitheatre:['Antik tiyatro','Amphitheatre'],
 lighthouse:['Tarihi deniz feneri','Historic lighthouse'],madrasa:['Medrese','Madrasa'],cistern:['Sarnıç','Cistern'],synagogue:['Sinagog','Synagogue'],
 necropolis:['Nekropol','Necropolis'],building:['Tarihi yapı','Historic building'],house:['Tarihi ev','Historic house'],memorial:['Anıt','Memorial']
};

/* Şehir rehberleri: [ad TR, ad EN, kategori, enlem, boylam, not TR, not EN] */
window.GUIDES=[
{id:'istanbul',il:'İstanbul',n:['İstanbul','Istanbul'],r:['Tarihi Yarımada ve Boğaz','Historic Peninsula & Bosphorus'],c:[41.0110,28.9760],col:'#7a2e1d',p:[
 ['Ayasofya','Hagia Sophia','hist',41.0086,28.9802,'537’de Bizans İmparatoru I. Justinianus döneminde tamamlanan dev kubbeli yapı; kilise, müze ve cami olarak kullanıldı.','Completed in 537 under Emperor Justinian I; its vast dome served as church, museum and mosque.'],
 ['Topkapı Sarayı','Topkapı Palace','museum',41.0131,28.9839,'Yaklaşık 400 yıl Osmanlı padişahlarının yönetim merkezi ve konutu; bugün müze.','Seat and home of Ottoman sultans for about 400 years; now a museum.'],
 ['Sultan Ahmed Camii','Blue Mosque','hist',41.0054,28.9768,'1609–1617 arasında yapıldı; altı minaresi ve mavi İznik çinileriyle “Mavi Cami” olarak bilinir.','Built 1609–1617; known as the Blue Mosque for its six minarets and blue İznik tiles.'],
 ['Yerebatan Sarnıcı','Basilica Cistern','hist',41.0084,28.9779,'6. yüzyıl Bizans yeraltı su deposu; yüzlerce sütunu ve Medusa başlarıyla ünlü.','6th-century Byzantine underground reservoir, famous for its forest of columns and Medusa heads.'],
 ['Süleymaniye Camii','Süleymaniye Mosque','hist',41.0162,28.9639,'Mimar Sinan’ın 1550–1557’de Kanuni Sultan Süleyman için yaptığı külliye; Haliç manzarası muhteşem.','Mimar Sinan’s complex built 1550–1557 for Suleiman the Magnificent, overlooking the Golden Horn.'],
 ['Kapalıçarşı','Grand Bazaar','hist',41.0107,28.9681,'15. yüzyılda kurulan, dünyanın en eski ve büyük kapalı çarşılarından biri.','Founded in the 15th century; one of the oldest and largest covered markets in the world.'],
 ['Galata Kulesi','Galata Tower','hist',41.0256,28.9742,'Cenevizlilerin 1348’de inşa ettiği kule; tepesinden İstanbul’u 360 derece görürsün.','Built by the Genoese in 1348; a 360-degree view over Istanbul from the top.'],
 ['Dolmabahçe Sarayı','Dolmabahçe Palace','museum',41.0392,29.0007,'1856’da tamamlanan Boğaz kıyısındaki saray; Atatürk 1938’de burada vefat etti.','Bosphorus palace completed in 1856; Atatürk died here in 1938.']]},
{id:'kapadokya',il:'Nevşehir',n:['Kapadokya','Cappadocia'],r:['Nevşehir','Nevşehir'],c:[38.6431,34.8289],col:'#b9542f',p:[
 ['Göreme Açık Hava Müzesi','Göreme Open-Air Museum','museum',38.6400,34.8450,'Kayaya oyulmuş, freskli kiliseler ve manastırlar; UNESCO Dünya Mirası.','Rock-cut churches and monasteries with frescoes; UNESCO World Heritage.'],
 ['Uçhisar Kalesi','Uçhisar Castle','hist',38.6297,34.8050,'Bölgenin en yüksek noktası olan, içi oyulmuş dev kaya kale; gün batımı için ideal.','A huge hollowed-out rock castle at the region’s highest point; great at sunset.'],
 ['Derinkuyu Yeraltı Şehri','Derinkuyu Underground City','hist',38.3814,34.7361,'Yerin katlarca altına inen, binlerce kişiyi barındırabilen yeraltı şehri.','An underground city descending many levels, able to shelter thousands.'],
 ['Kaymaklı Yeraltı Şehri','Kaymaklı Underground City','hist',38.4600,34.7510,'Dar tüneller, ahırlar ve depolarla dolu bir başka büyük yeraltı şehri.','Another large underground city of narrow tunnels, stables and storerooms.'],
 ['Zelve Açık Hava Müzesi','Zelve Open-Air Museum','museum',38.6710,34.8640,'1950’lere kadar yaşanan, kayalara oyulmuş evler ve kiliselerle dolu vadiler.','Valleys of rock-cut homes and churches, inhabited until the 1950s.'],
 ['Paşabağları','Paşabağı','hist',38.6740,34.8540,'Şapkalı peri bacaları ve keşiş hücreleriyle ünlü vadi.','Valley famous for multi-capped fairy chimneys and hermit cells.']]},
{id:'efes',il:'İzmir',n:['İzmir & Efes','İzmir & Ephesus'],r:['Selçuk ve Konak','Selçuk & Konak'],c:[37.9411,27.3419],col:'#2f6b5e',p:[
 ['Efes Antik Kenti','Ephesus','hist',37.9411,27.3419,'Roma döneminin en görkemli kentlerinden; UNESCO Dünya Mirası.','One of the grandest cities of the Roman era; UNESCO World Heritage.'],
 ['Celsus Kütüphanesi','Library of Celsus','hist',37.9393,27.3403,'2. yüzyılda yapılan, Efes’in simgesi olmuş iki katlı cephe.','The two-storey façade from the 2nd century AD that became Ephesus’s symbol.'],
 ['Artemis Tapınağı','Temple of Artemis','hist',37.9497,27.3639,'Antik Dünyanın Yedi Harikası’ndan biri; bugün tek bir sütunu ayakta.','One of the Seven Wonders of the Ancient World; a single column still stands.'],
 ['Meryem Ana Evi','House of the Virgin Mary','hist',37.9120,27.3330,'Hz. Meryem’in son yıllarını geçirdiğine inanılan ev; önemli bir hac yeri.','Believed to be where the Virgin Mary spent her last years; a pilgrimage site.'],
 ['İsa Bey Camii','İsa Bey Mosque','hist',37.9520,27.3660,'1375’te Aydınoğulları döneminde yapılan, Anadolu beylikler mimarisinin önemli örneği.','Built in 1375 under the Aydınids; a key example of Anatolian beylik architecture.'],
 ['İzmir Saat Kulesi','İzmir Clock Tower','hist',38.4189,27.1287,'1901’de Konak Meydanı’na yapılan, İzmir’in simgesi saat kulesi.','Built in 1901 on Konak Square; the symbol of İzmir.']]},
{id:'ankara',il:'Ankara',n:['Ankara','Ankara'],r:['Ulus ve Kale','Ulus & the Citadel'],c:[39.9334,32.8597],col:'#1d2a44',p:[
 ['Anıtkabir','Anıtkabir','hist',39.9250,32.8369,'Atatürk’ün anıt mezarı; 1953’te tamamlandı, içinde müzesi de var.','Atatürk’s mausoleum, completed in 1953, with a museum inside.'],
 ['Anadolu Medeniyetleri Müzesi','Museum of Anatolian Civilizations','museum',39.9385,32.8618,'Osmanlı bedesteni ve hanında; Paleolitik’ten Hititlere uzanan eşsiz koleksiyon.','In an Ottoman bazaar and inn; a unique collection from the Palaeolithic to the Hittites.'],
 ['Ankara Kalesi','Ankara Citadel','hist',39.9410,32.8640,'Roma ve Bizans izleri taşıyan surlar ve içindeki eski Ankara evleri.','Walls bearing Roman and Byzantine traces, with old Ankara houses inside.'],
 ['Augustus Tapınağı','Temple of Augustus','hist',39.9447,32.8574,'Duvarlarında İmparator Augustus’un yaptıklarını anlatan ünlü yazıt bulunur.','Its walls carry the famous inscription of Emperor Augustus’s deeds.'],
 ['Roma Hamamı','Roman Baths of Ankara','hist',39.9464,32.8531,'3. yüzyıldan kalan büyük Roma hamamının kalıntıları.','Remains of a large 3rd-century Roman bath complex.'],
 ['Hacı Bayram Camii','Hacı Bayram Mosque','hist',39.9448,32.8572,'15. yüzyıldan kalma cami; Augustus Tapınağı’nın hemen yanında.','15th-century mosque right beside the Temple of Augustus.']]},
{id:'mardin',il:'Mardin',n:['Mardin','Mardin'],r:['Eski şehir','Old town'],c:[37.3130,40.7360],col:'#8a5a1f',p:[
 ['Zinciriye Medresesi','Zinciriye Madrasa','hist',37.3142,40.7397,'1385’te Artuklular döneminde yapılan medrese; teras manzarası çok güzel.','Artuqid madrasa built in 1385, with a beautiful terrace view.'],
 ['Kasımiye Medresesi','Kasımiye Madrasa','hist',37.3076,40.7201,'Akkoyunlular döneminde tamamlanan, avlulu ve havuzlu medrese.','Madrasa completed under the Aq Qoyunlu, with a courtyard and pool.'],
 ['Deyrulzafaran Manastırı','Deyrulzafaran Monastery','hist',37.2994,40.7926,'Süryani Ortodoks manastırı; yüzyıllarca patrikhane merkezi oldu.','Syriac Orthodox monastery that served for centuries as the patriarchal seat.'],
 ['Mardin Ulu Camii','Great Mosque of Mardin','hist',37.3127,40.7380,'12. yüzyıl Artuklu yapısı; kabartmalı minaresi şehrin silüetinde öne çıkar.','12th-century Artuqid mosque whose carved minaret stands out on the skyline.'],
 ['Mardin Müzesi','Mardin Museum','museum',37.3133,40.7360,'19. yüzyıl sonundan kalma eski Süryani Katolik patrikhanesi binasında.','Housed in a late-19th-century former Syriac Catholic patriarchate building.'],
 ['Dara Antik Kenti','Dara','hist',37.1770,40.9450,'Doğu Roma garnizon şehri; kaya mezarları ve dev sarnıçlarıyla.','Eastern Roman garrison city with rock tombs and huge cisterns.']]},
{id:'safranbolu',il:'Karabük',n:['Safranbolu','Safranbolu'],r:['Karabük · UNESCO','Karabük · UNESCO'],c:[41.2440,32.6920],col:'#5a3e7a',p:[
 ['Cinci Hanı','Cinci Inn','hist',41.2440,32.6920,'17. yüzyıldan kalma büyük kervansaray; çarşının kalbinde.','A large 17th-century caravanserai in the heart of the bazaar.'],
 ['Kaymakamlar Evi','Kaymakamlar House','museum',41.2425,32.6930,'Geleneksel Safranbolu evinin tüm odalarıyla gezilebildiği müze ev.','A museum house where you can tour every room of a traditional Safranbolu home.'],
 ['İzzet Mehmet Paşa Camii','İzzet Mehmet Paşa Mosque','hist',41.2483,32.6858,'18. yüzyıl sonunda sadrazam İzzet Mehmet Paşa tarafından yaptırıldı.','Commissioned by Grand Vizier İzzet Mehmet Paşa in the late 18th century.'],
 ['Hıdırlık Tepesi','Hıdırlık Hill','hist',41.2410,32.6950,'Eski şehri tepeden gören seyir noktası; Hasan Paşa türbesi de burada.','Viewpoint over the old town, home to the tomb of Hasan Paşa.'],
 ['Safranbolu Kent Tarihi Müzesi','Safranbolu City History Museum','museum',41.2460,32.6890,'Eski hükümet konağında; kentin tarihini ve zanaatlarını anlatır.','In the old government house; tells the town’s history and crafts.'],
 ['İncekaya Su Kemeri','İncekaya Aqueduct','hist',41.2822,32.685,'Tokatlı Kanyonu üzerindeki su kemeri; 18. yüzyılda onarıldı.','Aqueduct over Tokatlı Canyon, restored in the 18th century.']]}
,{id:'bursa',il:'Bursa',n:['Bursa','Bursa'],r:['İlk Osmanlı başkenti','First Ottoman capital'],c:[40.1830,29.0660],col:'#3f6b3a',p:[
 ['Bursa Ulu Camii','Grand Mosque of Bursa','hist',40.1840,29.0617,'1399’da tamamlanan, 20 kubbeli dev cami; içindeki şadırvanıyla ünlü.','Completed in 1399; a vast mosque with 20 domes and an indoor fountain.'],
 ['Yeşil Camii','Green Mosque','hist',40.1822,29.0755,'Çelebi Mehmed döneminde yapılan, yeşil-mavi çinileriyle erken Osmanlı şaheseri.','Built under Mehmed I; an early Ottoman masterpiece of green-blue tiles.'],
 ['Yeşil Türbe','Green Tomb','hist',40.1817,29.0738,'Çelebi Mehmed’in turkuaz çinilerle kaplı türbesi.','The turquoise-tiled tomb of Sultan Mehmed I.'],
 ['Koza Han','Koza Han','hist',40.1836,29.0632,'15. yüzyıl sonunda yapılan han; asırlardır ipek ticaretinin merkezi.','Late-15th-century inn that has been the centre of the silk trade for centuries.'],
 ['Osman Gazi Türbesi','Tomb of Osman I','hist',40.1868,29.0573,'Osmanlı Devleti’nin kurucusu Osman Gazi’nin türbesi, Tophane’de.','Tomb of Osman I, founder of the Ottoman state, at Tophane.'],
 ['Cumalıkızık','Cumalıkızık','hist',40.1745,29.1735,'Osmanlı dönemi evleriyle korunmuş köy; UNESCO listesinde.','A village of preserved Ottoman-era houses; UNESCO-listed.']]},
{id:'konya',il:'Konya',n:['Konya','Konya'],r:['Selçuklu başkenti','Seljuk capital'],c:[37.8720,32.4950],col:'#2b5d6e',p:[
 ['Mevlana Müzesi','Mevlana Museum','museum',37.8705,32.5048,'Mevlana Celaleddin Rumi’nin türbesi ve dergâhı; yeşil kubbesiyle şehrin simgesi.','Tomb and lodge of Rumi; its green dome is the city’s symbol.'],
 ['Alaeddin Camii','Alaeddin Mosque','hist',37.8740,32.4930,'Alaeddin Tepesi’ndeki Anadolu Selçuklu dönemi camisi.','Anatolian Seljuk-era mosque on Alaeddin Hill.'],
 ['Karatay Medresesi','Karatay Madrasa','museum',37.875,32.4929,'13. yüzyıl Selçuklu medresesi; bugün çini eserleri müzesi.','13th-century Seljuk madrasa, now a museum of tiles.'],
 ['İnce Minareli Medrese','İnce Minareli Madrasa','museum',37.8728,32.4906,'Taş işçiliğiyle ünlü taç kapısı olan Selçuklu medresesi; taş ve ahşap eserler müzesi.','Seljuk madrasa famed for its carved stone portal; now a stone and wood museum.'],
 ['Çatalhöyük','Çatalhöyük','hist',37.6666,32.8282,'Dünyanın bilinen en eski yerleşimlerinden Neolitik köy; UNESCO Dünya Mirası.','One of the world’s oldest known Neolithic settlements; UNESCO World Heritage.'],
 ['Sille','Sille','hist',37.9993,32.418,'Taş evleri ve Aya Elenia Kilisesi’yle tarihi köy.','Historic village of stone houses and the Church of St Helena.']]},
{id:'trabzon',il:'Trabzon',n:['Trabzon','Trabzon'],r:['Karadeniz','Black Sea'],c:[41.0040,39.7200],col:'#2f5f4f',p:[
 ['Sümela Manastırı','Sümela Monastery','hist',40.6900,39.6584,'Altındere Vadisi’nde sarp kayalığa kurulmuş, freskli Rum Ortodoks manastırı.','Greek Orthodox monastery with frescoes, set into a cliff in the Altındere Valley.'],
 ['Trabzon Ayasofya Camii','Hagia Sophia of Trabzon','hist',41.0028,39.6959,'13. yüzyıl Trabzon İmparatorluğu dönemi yapısı; zengin freskleriyle ünlü.','13th-century building of the Empire of Trebizond, famed for its frescoes.'],
 ['Atatürk Köşkü','Atatürk Pavilion','museum',40.9798,39.6975,'Bahçeler içinde 20. yüzyıl başı köşk; Atatürk burada kaldı, bugün müze.','Early-20th-century villa in gardens where Atatürk stayed; now a museum.'],
 ['Gülbahar Hatun Camii','Gülbahar Hatun Mosque','hist',41.0033,39.7161,'Yavuz Sultan Selim’in annesi Gülbahar Hatun adına yapılan cami ve türbe.','Mosque and tomb built in honour of Gülbahar Hatun, mother of Selim I.'],
 ['Trabzon Müzesi','Trabzon Museum','museum',41.005,39.7267,'Kostaki Konağı’nda; bölgenin arkeolojik ve etnografik eserleri.','In the Kostaki Mansion; archaeological and ethnographic finds from the region.']]},
{id:'antalya',il:'Antalya',n:['Antalya','Antalya'],r:['Kaleiçi ve antik kentler','Old town & ancient cities'],c:[36.8850,30.7050],col:'#1f6f8b',p:[
 ['Kaleiçi','Kaleiçi','hist',36.881,30.7037,'Dar sokakları ve eski evleriyle Antalya’nın tarihi limanı ve surlar içi.','Antalya’s historic harbour and walled old town of narrow lanes.'],
 ['Hadrian Kapısı','Hadrian’s Gate','hist',36.8853,30.7085,'İmparator Hadrianus’un ziyareti için 2. yüzyılda yapılan üç kemerli kapı.','Triple-arched gate built in the 2nd century for Emperor Hadrian’s visit.'],
 ['Yivli Minare','Yivli Minaret','hist',36.8869,30.7046,'Selçuklu dönemine ait, yivli gövdesiyle şehrin simgesi minare.','Seljuk-era fluted minaret, a symbol of the city.'],
 ['Antalya Müzesi','Antalya Museum','museum',36.8853,30.6806,'Perge heykelleriyle ünlü, Türkiye’nin en büyük müzelerinden biri.','One of Turkey’s largest museums, famed for its statues from Perge.'],
 ['Aspendos Antik Tiyatrosu','Aspendos Theatre','hist',36.9389,31.1722,'2. yüzyıl Roma tiyatrosu; dünyanın en iyi korunmuş antik tiyatrolarından.','2nd-century Roman theatre, among the best preserved in the world.'],
 ['Perge Antik Kenti','Perge','hist',36.9614,30.8540,'Sütunlu caddesi ve stadyumuyla büyük Pamfilya kenti.','Major Pamphylian city with a colonnaded street and stadium.']]},
{id:'edirne',il:'Edirne',n:['Edirne','Edirne'],r:['Osmanlı başkenti','Ottoman capital'],c:[41.6770,26.5560],col:'#6b2d3a',p:[
 ['Selimiye Camii','Selimiye Mosque','hist',41.6779,26.5595,'Mimar Sinan’ın “ustalık eserim” dediği cami; UNESCO Dünya Mirası.','The mosque Mimar Sinan called his masterpiece; UNESCO World Heritage.'],
 ['Eski Cami','Old Mosque','hist',41.6768,26.5550,'15. yüzyıl başında tamamlanan, dev hat yazılarıyla ünlü cami.','Early-15th-century mosque famed for its giant calligraphy.'],
 ['Üç Şerefeli Cami','Üç Şerefeli Mosque','hist',41.6788,26.5541,'15. yüzyıl ortasında yapıldı; üç şerefeli minaresiyle adını aldı.','Mid-15th-century mosque named for its minaret with three balconies.'],
 ['Rüstem Paşa Kervansarayı','Rüstem Pasha Caravanserai','hist',41.6755,26.5545,'Mimar Sinan’ın yaptığı kervansaray; bugün otel olarak kullanılıyor.','Caravanserai by Mimar Sinan, now used as a hotel.'],
 ['Sultan II. Bayezid Külliyesi Sağlık Müzesi','Bayezid II Complex Health Museum','museum',41.6858,26.5436,'Osmanlı darüşşifasında müzik ve su sesiyle tedavinin anlatıldığı müze.','A museum in an Ottoman hospital that shows treatment with music and water.'],
 ['Meriç Köprüsü','Meriç Bridge','hist',41.6636,26.5522,'19. yüzyıl ortasında yapılan taş köprü; gün batımı manzarasıyla ünlü.','Mid-19th-century stone bridge, famous for its sunsets.']]},
{id:'gaziantep',il:'Gaziantep',n:['Gaziantep','Gaziantep'],r:['Mozaikler ve çarşılar','Mosaics & bazaars'],c:[37.0660,37.3830],col:'#9a4a1c',p:[
 ['Zeugma Mozaik Müzesi','Zeugma Mosaic Museum','museum',37.075,37.3861,'Zeugma antik kentinden mozaikler; ünlü “Çingene Kızı” burada.','Mosaics from ancient Zeugma, including the famous “Gypsy Girl”.'],
 ['Gaziantep Kalesi','Gaziantep Castle','hist',37.0660,37.3830,'Şehrin ortasındaki höyük üzerinde yükselen tarihi kale.','Historic castle rising on a mound in the city centre.'],
 ['Zincirli Bedesten','Zincirli Bedesten','hist',37.0645,37.3817,'18. yüzyıl sonunda yapılan kapalı çarşı.','A covered market built in the late 18th century.'],
 ['Tahmis Kahvesi','Tahmis Coffee House','hist',37.0621,37.3879,'17. yüzyıldan kalma tarihi kahvehane.','A historic coffee house dating from the 17th century.'],
 ['Bakırcılar Çarşısı','Coppersmiths’ Bazaar','hist',37.0628,37.3868,'Bakır ustalarının hâlâ çalıştığı tarihi çarşı.','Historic bazaar where coppersmiths still work.'],
 ['Zeugma Antik Kenti','Zeugma','hist',37.0586,37.8658,'Fırat kıyısında Roma dönemi kenti; villaları mozaikleriyle ünlü.','Roman-era city on the Euphrates, known for its mosaic-filled villas.']]},
{id:'sanliurfa',il:'Şanlıurfa',n:['Şanlıurfa','Şanlıurfa'],r:['Göbeklitepe ve Harran','Göbeklitepe & Harran'],c:[37.1490,38.7860],col:'#8c5a2b',p:[
 ['Göbeklitepe','Göbekli Tepe','hist',37.2232,38.9224,'Yaklaşık 12.000 yıllık dikilitaşlı tapınak alanı; UNESCO Dünya Mirası.','A sanctuary of carved pillars about 12,000 years old; UNESCO World Heritage.'],
 ['Balıklıgöl','Balıklıgöl','hist',37.1477,38.7845,'Hz. İbrahim’le ilişkilendirilen kutsal balıklı havuz ve çevresindeki camiler.','Sacred fish pool linked to Abraham, ringed by mosques.'],
 ['Şanlıurfa Kalesi','Şanlıurfa Castle','hist',37.1454,38.784,'Balıklıgöl’e bakan tepedeki kale; iki büyük sütunuyla tanınır.','Hilltop castle above Balıklıgöl, known for its two tall columns.'],
 ['Şanlıurfa Arkeoloji Müzesi','Şanlıurfa Archaeology Museum','museum',37.1580,38.7810,'Göbeklitepe buluntuları ve Urfa Adamı heykeliyle büyük müze.','Large museum with Göbekli Tepe finds and the Urfa Man statue.'],
 ['Harran','Harran','hist',36.8708,39.025,'Konik kubbeli evleri ve antik üniversite kalıntılarıyla tarihi kent.','Historic town of beehive houses and ruins of an ancient university.']]},
{id:'canakkale',il:'Çanakkale',n:['Çanakkale','Çanakkale'],r:['Troya ve Gelibolu','Troy & Gallipoli'],c:[40.1460,26.4060],col:'#2d4a6e',p:[
 ['Troya Antik Kenti','Troy','hist',39.9575,26.2390,'Binlerce yıllık katmanlarıyla efsanevi Troya; UNESCO Dünya Mirası.','Legendary Troy with millennia of layers; UNESCO World Heritage.'],
 ['Troya Müzesi','Troy Museum','museum',39.9550,26.2490,'Troya ve çevresinden buluntuların sergilendiği modern müze.','Modern museum displaying finds from Troy and its region.'],
 ['Çanakkale Şehitler Abidesi','Çanakkale Martyrs’ Memorial','hist',40.0497,26.2183,'Gelibolu Yarımadası’nda 1915 Çanakkale Savaşı şehitleri anıtı.','Memorial on the Gallipoli Peninsula to those who fell in 1915.'],
 ['Çimenlik Kalesi','Çimenlik Castle','hist',40.1467,26.3993,'Fatih Sultan Mehmed döneminde boğazı korumak için yapılan kale.','Castle built under Mehmed II to guard the strait.'],
 ['Kilitbahir Kalesi','Kilitbahir Castle','hist',40.1478,26.3794,'Boğazın Avrupa yakasında, yonca biçimli iç kalesiyle Osmanlı kalesi.','Ottoman fortress on the European shore with a clover-shaped keep.'],
 ['Assos','Assos','hist',39.4906,26.3367,'Athena Tapınağı ile denize bakan antik kent.','Ancient city overlooking the sea, crowned by the Temple of Athena.']]},
{id:'pamukkale',il:'Denizli',n:['Pamukkale','Pamukkale'],r:['Denizli · Hierapolis','Denizli · Hierapolis'],c:[37.9240,29.1250],col:'#4a7aa0',p:[
 ['Hierapolis','Hierapolis','hist',37.9255,29.1260,'Travertenlerin üstündeki antik şifa kenti; Pamukkale ile birlikte UNESCO listesinde.','Ancient spa city above the travertines; UNESCO-listed with Pamukkale.'],
 ['Hierapolis Tiyatrosu','Theatre of Hierapolis','hist',37.9267,29.1292,'Kabartmalarıyla ünlü, iyi korunmuş Roma tiyatrosu.','Well-preserved Roman theatre famous for its reliefs.'],
 ['Antik Havuz','Antique Pool','hist',37.9246,29.1257,'Devrik antik sütunların arasında yüzülebilen termal havuz.','A thermal pool where you swim among fallen ancient columns.'],
 ['Hierapolis Arkeoloji Müzesi','Hierapolis Archaeology Museum','museum',37.9230,29.1250,'Antik Roma hamamında; Hierapolis heykel ve lahitleri.','In a Roman bath; statues and sarcophagi from Hierapolis.'],
 ['Laodikeia','Laodicea','hist',37.8350,29.1070,'Sütunlu caddeleri ve tiyatrolarıyla büyük antik kent.','Large ancient city with colonnaded streets and theatres.']]},
{id:'van',il:'Van',n:['Van','Van'],r:['Urartu ve Van Gölü','Urartu & Lake Van'],c:[38.5030,43.3800],col:'#2a5f86',p:[
 ['Akdamar Kilisesi','Akdamar Church','hist',38.3410,43.0340,'Van Gölü’ndeki adada, taş kabartmalarıyla ünlü 10. yüzyıl kilisesi.','10th-century church on an island in Lake Van, famed for its stone reliefs.'],
 ['Van Kalesi','Van Fortress','hist',38.5025,43.34,'Urartu başkenti Tuşpa’nın kalesi; göl manzaralı kayalık.','Fortress of the Urartian capital Tushpa on a rock above the lake.'],
 ['Hoşap Kalesi','Hoşap Castle','hist',38.3169,43.8017,'Kayalık üzerinde 17. yüzyıl Kürt beyliği kalesi.','17th-century castle of a Kurdish lordship on a rocky crag.'],
 ['Van Müzesi','Van Museum','museum',38.5047,43.3411,'Urartu eserleri ağırlıklı arkeoloji müzesi.','Archaeology museum focused on Urartian finds.']]},
{id:'bodrum',il:'Muğla',n:['Bodrum','Bodrum'],r:['Muğla','Muğla'],c:[37.0350,27.4290],col:'#1d5f7a',p:[
 ['Bodrum Kalesi','Bodrum Castle','museum',37.0320,27.4290,'Saint Jean Şövalyeleri’nin kalesi; içinde Sualtı Arkeoloji Müzesi var.','Castle of the Knights of St John, home to the Museum of Underwater Archaeology.'],
 ['Halikarnas Mozolesi','Mausoleum at Halicarnassus','hist',37.0380,27.4240,'Antik Dünyanın Yedi Harikası’ndan biri olan anıt mezarın kalıntıları.','Remains of the tomb that was one of the Seven Wonders of the Ancient World.'],
 ['Bodrum Antik Tiyatrosu','Bodrum Ancient Theatre','hist',37.0401,27.4215,'Şehre ve kaleye bakan antik tiyatro.','Ancient theatre overlooking the town and castle.'],
 ['Myndos Kapısı','Myndos Gate','hist',37.0377,27.4134,'Antik Halikarnas surlarının batı kapısı.','The western gate of ancient Halicarnassus’s walls.']]},
{id:"adana",il:"Adana",n:["Adana", "Adana"],r:["Çukurova", "Çukurova"],c:[36.9904,35.4324],col:"#8a3b24",p:[
 ["Taşköprü","Taşköprü (Adana)","hist",36.9864,35.335,"Seyhan Nehri üzerindeki Roma dönemi taş köprü; dünyanın hâlâ kullanılan en eski köprülerinden.","Roman-era stone bridge over the Seyhan, among the oldest bridges still in use."],
 ["Büyük Saat Kulesi","Adana Clock Tower","hist",36.9862,35.326,"19. yüzyıl sonunda yapılan, şehrin simgesi saat kulesi.","Late-19th-century clock tower, a symbol of the city."],
 ["Ulu Cami (Adana)","Great Mosque of Adana","hist",36.985,35.3308,"Ramazanoğulları döneminde yapılan, çinileriyle ünlü cami.","Built under the Ramadanid dynasty, known for its tiles."],
 ["Yılanlıkale","Yılankale","hist",37.0144,35.7478,"Kayalık bir tepeye kurulmuş Ortaçağ Ermeni kalesi.","Medieval Armenian castle on a rocky hill."]]},
{id:"adiyaman",il:"Adıyaman",n:["Adıyaman", "Adıyaman"],r:["Nemrut Dağı", "Mount Nemrut"],c:[37.9361,38.6512],col:"#7a4a2a",p:[
 ["Nemrut Dağı","Mount Nemrut","hist",37.9805,38.7408,"Kommagene Kralı I. Antiochos’un dev heykelli anıt mezarı; UNESCO Dünya Mirası.","Tomb-sanctuary of King Antiochus I of Commagene with colossal statues; UNESCO World Heritage."],
 ["Cendere Köprüsü","Severan Bridge","hist",37.9331,38.6086,"İmparator Septimius Severus adına yapılan Roma köprüsü.","Roman bridge dedicated to Emperor Septimius Severus."],
 ["Arsameia","Arsameia","hist",37.9428,38.6569,"Kommagene Krallığı’nın yazlık başkenti; kabartmalarıyla ünlü.","Summer capital of Commagene, famous for its reliefs."],
 ["Karakuş Tümülüsü","Karakuş Tumulus","hist",37.8694,38.588,"Kommagene kraliyet kadınları için yapılmış tümülüs; sütunlarında kartal heykeli.","Tumulus built for Commagene royal women, with an eagle atop a column."]]},
{id:"afyon",il:"Afyonkarahisar",n:["Afyonkarahisar", "Afyonkarahisar"],r:["Frig diyarı", "Phrygian lands"],c:[38.8075,30.58],col:"#5f4a7a",p:[
 ["Afyonkarahisar Kalesi","Afyonkarahisar Castle","hist",38.7567,30.5317,"Şehrin ortasında yüksek bir kayalık üzerindeki kale.","Castle atop a tall rock in the city centre."],
 ["Afyon Ulu Camii","Great Mosque of Afyonkarahisar","hist",38.758,30.539,"13. yüzyıl Selçuklu camisi; ahşap sütunlarıyla tanınır.","13th-century Seljuk mosque known for its wooden columns."],
 ["Afyonkarahisar Arkeoloji Müzesi","Afyonkarahisar Archaeology Museum","museum",38.759,30.558,"Frig ve Roma dönemi buluntuları.","Phrygian and Roman-era finds."],
 ["Ayazini","Ayazini","hist",39.0139,30.575,"Kayaya oyulmuş Frig ve Bizans dönemi kilise ve mezarlarıyla köy.","Village of rock-cut Phrygian and Byzantine churches and tombs."]]},
{id:"agri",il:"Ağrı",n:["Ağrı", "Ağrı"],r:["Doğubayazıt", "Doğubayazıt"],c:[39.5218,44.13],col:"#6e3a2c",p:[
 ["İshak Paşa Sarayı","Ishak Pasha Palace","museum",39.521,44.129,"18. yüzyıl sonunda tamamlanan, Osmanlı, Selçuklu ve İran izlerini taşıyan saray.","Late-18th-century palace blending Ottoman, Seljuk and Persian styles."],
 ["Eski Bayezid Camii","Old Bayezid Mosque","hist",39.522,44.131,"İshak Paşa Sarayı yakınındaki eski Doğubayazıt’ın camisi.","Mosque of old Doğubayazıt near the palace."],
 ["Ahmed-i Hani Türbesi","Tomb of Ahmad Khani","hist",39.5202,44.1347,"Mem û Zîn’in şairi Ahmed-i Hani’nin türbesi.","Tomb of Ahmad Khani, poet of Mem and Zin."]]},
{id:"amasya",il:"Amasya",n:["Amasya", "Amasya"],r:["Yeşilırmak kıyısı", "Yeşilırmak valley"],c:[40.6523,35.8364],col:"#2f5e4a",p:[
 ["Kral Kaya Mezarları","Tombs of the Pontic Kings","hist",40.6536,35.8304,"Pontus krallarının kayaya oyulmuş anıt mezarları.","Rock-cut tombs of the kings of Pontus."],
 ["Amasya Kalesi","Amasya Castle","hist",40.6553,35.8267,"Harşena Dağı’ndaki, şehre bakan kale.","Castle on Mount Harşena overlooking the city."],
 ["Hazeranlar Konağı","Hazeranlar Mansion","museum",40.6523,35.8298,"19. yüzyıl Osmanlı konağı; bugün etnografya müzesi.","19th-century Ottoman mansion, now an ethnography museum."],
 ["Amasya Müzesi","Amasya Museum","museum",40.6506,35.8256,"Hitit’ten Osmanlı’ya buluntular ve İlhanlı mumyaları.","Finds from the Hittites to the Ottomans, plus Ilkhanid mummies."],
 ["II. Bayezid Külliyesi","Bayezid II Complex (Amasya)","hist",40.65,35.8276,"15. yüzyıl sonu Osmanlı külliyesi.","Late-15th-century Ottoman complex."]]},
{id:"artvin",il:"Artvin",n:["Artvin", "Artvin"],r:["Gürcü kiliseleri", "Georgian churches"],c:[41.0505,41.672],col:"#2c5a5a",p:[
 ["İşhan Manastırı","Ishan Monastery","hist",40.7856,41.7469,"Ortaçağ Gürcü manastır kilisesi; dağ köyünde.","Medieval Georgian monastery church in a mountain village."],
 ["Barhal Kilisesi","Parkhali Church","hist",40.984,41.45,"10. yüzyıl Gürcü kilisesi; Altıparmak’ta.","10th-century Georgian church in Altıparmak."],
 ["Dolishane Kilisesi","Dolishane","hist",41.1658,41.9522,"10. yüzyıl Gürcü kilisesi; cephe kabartmalarıyla.","10th-century Georgian church with façade reliefs."],
 ["Artvin Kalesi","Artvin Castle","hist",41.1883,41.8264,"Çoruh vadisine bakan kale.","Castle overlooking the Çoruh valley."]]},
{id:"aydin",il:"Aydın",n:["Aydın", "Aydın"],r:["Antik İyonya ve Karya", "Ancient Ionia & Caria"],c:[37.6364,27.7402],col:"#7a5a2a",p:[
 ["Afrodisias","Aphrodisias","hist",37.708,28.724,"Afrodit’e adanmış antik kent; stadyumu çok iyi korunmuş, UNESCO Dünya Mirası.","Ancient city of Aphrodite with a superb stadium; UNESCO World Heritage."],
 ["Didyma Apollon Tapınağı","Didyma","hist",37.385,27.256,"Antik dünyanın en büyük tapınaklarından, Apollon kehanet merkezi.","One of antiquity’s largest temples, an oracle of Apollo."],
 ["Milet","Miletus","hist",37.5256,27.2747,"Büyük tiyatrosuyla ünlü İyon kenti; Thales’in memleketi.","Ionian city with a great theatre; home of Thales."],
 ["Priene","Priene","hist",37.659,27.298,"Izgara planlı, dağ yamacındaki zarif antik kent.","Elegant grid-planned ancient city on a mountainside."],
 ["Nysa","Nysa on the Maeander","hist",37.9033,28.1456,"Vadinin iki yakasına kurulmuş antik kent ve kütüphanesi.","Ancient city spanning a ravine, with a library."]]},
{id:"balikesir",il:"Balıkesir",n:["Balıkesir", "Balıkesir"],r:["Ayvalık ve Cunda", "Ayvalık & Cunda"],c:[39.67,27.2793],col:"#3a5f7a",p:[
 ["Taksiyarhis Anıt Müzesi","Taxiarchis Church (Cunda)","museum",39.326,26.655,"Cunda’daki 19. yüzyıl kilisesi; bugün müze.","19th-century church on Cunda island, now a museum."],
 ["Ayvalık Taksiyarhis Kilisesi","Taxiarchis Church (Ayvalık)","hist",39.318,26.695,"Ayvalık’ın ara sokaklarında 19. yüzyıl kilisesi.","19th-century church in Ayvalık’s back streets."],
 ["Zağnos Paşa Camii","Zağnos Pasha Mosque","hist",39.6486,27.8797,"15. yüzyıl Osmanlı camisi ve hamamı, Balıkesir merkezde.","15th-century Ottoman mosque and bath in central Balıkesir."],
 ["Kyzikos","Cyzicus","hist",40.3878,27.8706,"Kapıdağ’daki antik kent; dev Hadrian tapınağı kalıntıları.","Ancient city on Kapıdağ with remains of a vast Hadrianic temple."]]},
{id:"bilecik",il:"Bilecik",n:["Bilecik", "Bilecik"],r:["Osmanlı’nın doğduğu yer", "Birthplace of the Ottomans"],c:[40.1013,30.0463],col:"#5a3a6e",p:[
 ["Ertuğrul Gazi Türbesi","Tomb of Ertuğrul","hist",40.0253,30.1792,"Osman Gazi’nin babası Ertuğrul Gazi’nin Söğüt’teki türbesi.","Tomb of Ertuğrul, father of Osman I, in Söğüt."],
 ["Şeyh Edebali Türbesi","Tomb of Sheikh Edebali","hist",40.1436,29.9883,"Osman Gazi’nin kayınpederi Şeyh Edebali’nin türbesi.","Tomb of Sheikh Edebali, father-in-law of Osman I."],
 ["Orhan Gazi Camii (Bilecik)","Orhan Gazi Mosque (Bilecik)","hist",40.1431,29.9878,"Erken Osmanlı dönemi camisi.","Early Ottoman mosque."]]},
{id:"bingol",il:"Bingöl",n:["Bingöl", "Bingöl"],r:["Doğu Anadolu", "Eastern Anatolia"],c:[39.0975,40.4215],col:"#4a6a3a",p:[
 ["Bingöl Müzesi","Bingöl Museum","museum",38.885,40.493,"Bölgenin arkeoloji ve etnografya eserleri.","Archaeology and ethnography of the region."],
 ["Kiğı Kalesi","Kiğı Castle","hist",39.31,40.35,"Kiğı ilçesindeki Ortaçağ kalesi kalıntıları.","Remains of a medieval castle in Kiğı."]]},
{id:"bitlis",il:"Bitlis",n:["Bitlis", "Bitlis"],r:["Ahlat ve Van Gölü", "Ahlat & Lake Van"],c:[38.5752,42.2965],col:"#3a4a6e",p:[
 ["Ahlat Selçuklu Meydan Mezarlığı","Ahlat Seljuk Cemetery","hist",38.757,42.47,"Oymalı dev mezar taşlarıyla dünyanın en büyük Türk-İslam mezarlıklarından.","One of the largest Turkic-Islamic cemeteries, with towering carved headstones."],
 ["Emir Bayındır Kümbeti","Emir Bayındır Tomb","hist",38.7472,42.4589,"15. yüzyıl Akkoyunlu dönemi, sütunlu revaklı kümbet.","15th-century Aq Qoyunlu tomb with a columned porch."],
 ["Bitlis Kalesi","Bitlis Castle","hist",38.401,42.107,"Dar vadideki şehrin ortasında yükselen kale.","Castle rising in the middle of the narrow-valley town."],
 ["İhlasiye Medresesi","İhlasiye Madrasa","hist",38.4065,42.1065,"Bitlis’te 13. yüzyıl Selçuklu medresesi.","13th-century Seljuk madrasa in Bitlis."]]},
{id:"bolu",il:"Bolu",n:["Bolu", "Bolu"],r:["Mudurnu ve Göynük", "Mudurnu & Göynük"],c:[40.583,31.301],col:"#2f5a3a",p:[
 ["Mudurnu","Mudurnu","hist",40.47,31.22,"Osmanlı konakları ve Yıldırım Bayezid Camii ile korunmuş ilçe.","Town of preserved Ottoman houses and the Bayezid I Mosque."],
 ["Göynük","Göynük","hist",40.3997,30.7853,"Ahşap evleri ve Akşemseddin Türbesi ile tarihi ilçe.","Historic town of wooden houses and the Tomb of Akşemseddin."],
 ["Bolu Müzesi","Bolu Museum","museum",40.7331,31.6069,"Bolu ve çevresinden arkeoloji eserleri.","Archaeological finds from Bolu and its region."],
 ["Yıldırım Bayezid Camii (Bolu)","Bayezid I Mosque (Bolu)","hist",40.734,31.608,"14. yüzyıl sonunda yapılan, Bolu’nun en eski camilerinden.","Late-14th-century mosque, one of Bolu’s oldest."]]},
{id:"burdur",il:"Burdur",n:["Burdur", "Burdur"],r:["Sagalassos", "Sagalassos"],c:[37.5207,30.102],col:"#6a4a2a",p:[
 ["Sagalassos","Sagalassos","hist",37.6781,30.5194,"Dağların arasında Antoninler Çeşmesi ile ünlü antik kent.","Mountain city famed for its Antonine Fountain."],
 ["Kibyra","Cibyra","hist",37.1601,29.4892,"Mozaikli konser salonu (odeon) ve stadyumuyla antik kent.","Ancient city with a mosaic-floored odeon and a stadium."],
 ["Burdur Müzesi","Burdur Museum","museum",37.7194,30.2861,"Sagalassos ve Kibyra’dan heykeller.","Statues from Sagalassos and Cibyra."]]},
{id:"cankiri",il:"Çankırı",n:["Çankırı", "Çankırı"],r:["Tuz mağarası", "Salt cave"],c:[40.609,33.6393],col:"#6a5a4a",p:[
 ["Çankırı Tuz Mağarası","Çankırı Salt Cave","hist",40.5442,33.7596,"Binlerce yıldır işletilen tuz ocağı; içinde müze ve heykeller var.","Salt mine worked for millennia, with a museum and salt sculptures."],
 ["Taş Mescit","Taş Mescit (Çankırı)","hist",40.6012,33.6032,"13. yüzyıl Selçuklu dönemi darüşşifa ve mescit.","13th-century Seljuk hospital and prayer hall."],
 ["Çankırı Kalesi","Çankırı Castle","hist",40.6085,33.6149,"Şehre hâkim tepedeki kale.","Hilltop castle above the town."]]},
{id:"corum",il:"Çorum",n:["Çorum", "Çorum"],r:["Hititlerin başkenti", "Hittite capital"],c:[40.2075,34.725],col:"#7a3a1a",p:[
 ["Hattuşa","Hattusa","hist",40.019,34.615,"Hitit İmparatorluğu’nun başkenti; Aslanlı Kapı ile UNESCO Dünya Mirası.","Capital of the Hittite Empire with its Lion Gate; UNESCO World Heritage."],
 ["Yazılıkaya","Yazılıkaya","hist",40.025,34.6328,"Hitit tanrılarının kabartmalarıyla açık hava tapınağı.","Open-air Hittite sanctuary with reliefs of the gods."],
 ["Alacahöyük","Alaca Höyük","hist",40.235,34.695,"Sfenksli Kapı’sıyla Hitit ve Tunç Çağı yerleşimi.","Hittite and Bronze Age site with the Sphinx Gate."],
 ["Çorum Müzesi","Çorum Museum","museum",40.5411,34.9511,"Hitit eserleri ve Hattuşa buluntuları.","Hittite artefacts and finds from Hattusa."]]},
{id:"diyarbakir",il:"Diyarbakır",n:["Diyarbakır", "Diyarbakır"],r:["Surlar ve Dicle", "Walls & the Tigris"],c:[37.8546,40.2743],col:"#3a3a3a",p:[
 ["Diyarbakır Surları","Walls of Diyarbakır","hist",37.91,40.239,"Dünyanın en uzun ve bütün kalmış surlarından; Hevsel Bahçeleri ile UNESCO listesinde.","Among the longest intact city walls; UNESCO-listed with the Hevsel Gardens."],
 ["Diyarbakır Ulu Camii","Great Mosque of Diyarbakır","hist",37.9122,40.2358,"Anadolu’nun en eski camilerinden.","One of the oldest mosques in Anatolia."],
 ["On Gözlü Köprü","Dicle Bridge","hist",37.8872,40.2288,"11. yüzyılda Dicle üzerine yapılan on kemerli köprü.","Ten-arched bridge built over the Tigris in the 11th century."],
 ["Hasan Paşa Hanı","Hasan Pasha Han","hist",37.9128,40.2372,"16. yüzyıl Osmanlı hanı; kahvaltı salonlarıyla dolu.","16th-century Ottoman inn, now full of breakfast cafés."],
 ["Surp Giragos Kilisesi","Surp Giragos Church","hist",37.908,40.233,"Bölgenin en büyük Ermeni kiliselerinden.","One of the largest Armenian churches in the region."],
 ["Zerzevan Kalesi","Zerzevan Castle","hist",37.6083,40.4992,"Roma sınır garnizonu; yeraltı Mithras tapınağıyla.","Roman frontier fort with an underground Mithraeum."]]},
{id:"elazig",il:"Elazığ",n:["Elazığ", "Elazığ"],r:["Harput", "Harput"],c:[38.705,39.249],col:"#5a2a3a",p:[
 ["Harput Kalesi","Harput Castle","hist",38.7033,39.2575,"Harput’u taçlandıran, Süt Kalesi de denen tarihi kale.","Historic castle crowning Harput, also called the Milk Castle."],
 ["Harput Ulu Camii","Great Mosque of Harput","hist",38.7061,39.2553,"12. yüzyıl Artuklu camisi; eğik minaresiyle ünlü.","12th-century Artuqid mosque with a famous leaning minaret."],
 ["Kurşunlu Camii (Harput)","Kurşunlu Mosque (Harput)","hist",38.704,39.249,"Harput’ta Osmanlı dönemi kubbeli cami.","Domed Ottoman mosque in Harput."]]},
{id:"erzincan",il:"Erzincan",n:["Erzincan", "Erzincan"],r:["Urartu ve Selçuklu", "Urartu & Seljuks"],c:[39.699,39.695],col:"#4a5a6e",p:[
 ["Altıntepe","Altıntepe","hist",39.6964,39.6467,"Urartu kalesi ve tapınağının bulunduğu höyük.","Mound with an Urartian fortress and temple."],
 ["Kemah Kalesi","Kemah Castle","hist",39.6033,39.0392,"Fırat vadisine bakan sarp kayalık üzerinde kale.","Castle on a sheer rock above the Euphrates valley."],
 ["Mama Hatun Kümbeti","Mama Hatun Tomb","hist",39.779,40.388,"Tercan’da 13. yüzyıl Saltuklu kümbeti ve kervansarayı.","13th-century Saltukid tomb and caravanserai in Tercan."]]},
{id:"erzurum",il:"Erzurum",n:["Erzurum", "Erzurum"],r:["Selçuklu şehri", "Seljuk city"],c:[39.9057,41.2767],col:"#3a4a5a",p:[
 ["Çifte Minareli Medrese (Erzurum)","Double Minaret Madrasa (Erzurum)","hist",39.905,41.277,"13. yüzyıl Selçuklu medresesi; çifte minaresiyle şehrin simgesi.","13th-century Seljuk madrasa whose twin minarets symbolise the city."],
 ["Yakutiye Medresesi","Yakutiye Madrasa","museum",39.9064,41.272,"1310’da İlhanlı döneminde yapıldı; bugün müze.","Built in 1310 under the Ilkhanids; now a museum."],
 ["Erzurum Kalesi","Erzurum Castle","hist",39.907,41.277,"Saat kulesi olan tarihi iç kale.","Historic citadel with a clock tower."],
 ["Üç Kümbetler","Three Tombs","hist",39.904,41.279,"Selçuklu dönemi üç kümbet.","Three Seljuk-era tombs."]]},
{id:"eskisehir",il:"Eskişehir",n:["Eskişehir", "Eskişehir"],r:["Odunpazarı ve Frigya", "Odunpazarı & Phrygia"],c:[39.6247,30.5685],col:"#7a5a3a",p:[
 ["Odunpazarı","Odunpazarı","hist",39.7589,30.5258,"Renkli Osmanlı evleriyle korunmuş tarihi mahalle.","Historic quarter of colourful Ottoman houses."],
 ["Kurşunlu Külliyesi","Kurşunlu Complex","hist",39.7628,30.5253,"16. yüzyıl Osmanlı külliyesi; içinde Lületaşı müzesi.","16th-century Ottoman complex with a meerschaum museum."],
 ["Odunpazarı Modern Müze","Odunpazarı Modern Museum","museum",39.7647,30.5225,"Kengo Kuma tasarımı çağdaş sanat müzesi.","Contemporary art museum designed by Kengo Kuma."],
 ["Midas Anıtı","Midas Monument","hist",39.2005,30.7137,"Yazılıkaya köyünde Frig dönemi anıtsal kaya cephesi.","Monumental Phrygian rock façade at Yazılıkaya village."]]},
{id:"giresun",il:"Giresun",n:["Giresun", "Giresun"],r:["Karadeniz", "Black Sea"],c:[40.924,38.4127],col:"#2a5a4a",p:[
 ["Giresun Kalesi","Giresun Castle","hist",40.9215,38.3918,"Şehre ve denize bakan tepedeki kale.","Hilltop castle overlooking the town and sea."],
 ["Giresun Adası","Giresun Island","hist",40.9289,38.4361,"Karadeniz’in en büyük adası; antik tapınak kalıntıları.","The largest Black Sea island, with ancient temple remains."],
 ["Giresun Müzesi","Giresun Museum","museum",40.9194,38.3939,"Eski Gogora Kilisesi’nde arkeoloji ve etnografya.","Archaeology and ethnography in the former Gogora Church."]]},
{id:"gumushane",il:"Gümüşhane",n:["Gümüşhane", "Gümüşhane"],r:["Santa", "Santa"],c:[40.2285,39.621],col:"#4a4a5a",p:[
 ["Santa Harabeleri","Santa ruins","hist",40.43,39.64,"Dağ yamacına dağılmış eski Rum köyü kalıntıları.","Ruins of old Greek villages scattered over a mountainside."],
 ["Satala","Satala","hist",40.05,39.6,"Kelkit’te Roma lejyon kalesi kalıntıları.","Remains of a Roman legionary fortress at Kelkit."]]},
{id:"hakkari",il:"Hakkari",n:["Hakkari", "Hakkari"],r:["Dağlar", "Mountains"],c:[37.576,43.739],col:"#3a5a5a",p:[
 ["Meydan Medresesi","Meydan Madrasa","hist",37.5675,43.7439,"17. yüzyılda yapılan tarihi medrese.","Historic madrasa built in the 17th century."],
 ["Hakkari Müzesi","Hakkari Museum","museum",37.576,43.74,"Tunç Çağı’na ait taş insan stelleri.","Bronze Age carved stone stelae of human figures."]]},
{id:"hatay",il:"Hatay",n:["Hatay", "Hatay"],r:["Antakya", "Antioch"],c:[36.1887,36.1095],col:"#6e2a2a",p:[
 ["Hatay Arkeoloji Müzesi","Hatay Archaeology Museum","museum",36.2019,36.16,"Dünyanın en zengin mozaik koleksiyonlarından biri. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","One of the world’s richest mosaic collections. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Saint Pierre Kilisesi","Church of St Peter","hist",36.21,36.175,"Kayaya oyulmuş, ilk Hristiyan topluluklarının kullandığı mağara kilise. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","Rock-cut cave church used by early Christians. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Habib-i Neccar Camii","Habib-i Neccar Mosque","hist",36.2017,36.1656,"Anadolu’nun en eski camilerinden. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","Among the oldest mosques in Anatolia. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Titus Tüneli","Titus Tunnel","hist",36.1206,35.9219,"Roma döneminde kayaya oyulmuş su tüneli, Samandağ’da.","Roman-era water tunnel cut through rock at Samandağ."]]},
{id:"isparta",il:"Isparta",n:["Isparta", "Isparta"],r:["Göller ve Pisidia", "Lakes & Pisidia"],c:[38.014,31.0485],col:"#7a3a5a",p:[
 ["Pisidia Antiokheia","Antioch of Pisidia","hist",38.306,31.189,"Yalvaç’ta Roma kolonisi; Aziz Pavlus’un ziyaret ettiği kent.","Roman colony at Yalvaç, visited by St Paul."],
 ["Yalvaç Müzesi","Yalvaç Museum","museum",38.2981,31.1783,"Pisidia Antiokheia buluntuları.","Finds from Pisidian Antioch."],
 ["Eğirdir Kalesi","Eğirdir Castle","hist",37.8758,30.8533,"Göl kıyısındaki tarihi kale kalıntıları.","Historic castle remains on the lakeshore."],
 ["Adada","Adada","hist",37.5752,30.9853,"Toros eteklerinde iyi korunmuş Pisidia kenti.","Well-preserved Pisidian city in the Taurus foothills."]]},
{id:"mersin",il:"Mersin",n:["Mersin", "Mersin"],r:["Kilikya kıyıları", "Cilician coast"],c:[36.5025,34.0253],col:"#1f5a7a",p:[
 ["Kızkalesi","Maiden’s Castle","hist",36.4564,34.1481,"Denizin içindeki adacığa kurulmuş Ortaçağ kalesi.","Medieval castle on an islet just off the shore."],
 ["Cennet ve Cehennem Obrukları","Caves of Heaven and Hell","hist",36.45,34.105,"Dev obruklar ve dibindeki Bizans kilisesi.","Huge sinkholes with a Byzantine chapel at the bottom."],
 ["Uzuncaburç","Diocaesarea","hist",36.5812,33.9253,"Zeus Olbios Tapınağı ve kulesiyle antik kent.","Ancient city with the Temple of Zeus Olbios and a tower."],
 ["Kanlıdivane","Kanytelleis","hist",36.5256,34.1794,"Büyük bir obruğun çevresine kurulmuş antik kent.","Ancient city built around a great sinkhole."],
 ["Saint Paul Kuyusu","Well of St Paul","hist",36.915,34.893,"Tarsus’ta Aziz Pavlus’un evine ait olduğuna inanılan kuyu.","Well in Tarsus believed to belong to St Paul’s house."],
 ["Mamure Kalesi","Mamure Castle","hist",36.0808,32.8944,"Anamur’da denize sıfır, en iyi korunmuş kalelerden.","Seaside fortress at Anamur, one of the best preserved."]]},
{id:"kars",il:"Kars",n:["Kars", "Kars"],r:["Ani", "Ani"],c:[40.5853,43.2172],col:"#5a3a2a",p:[
 ["Ani Örenyeri","Ani","hist",40.508,43.572,"Bin bir kilisesiyle ünlü Ortaçağ başkenti; UNESCO Dünya Mirası.","Medieval capital of “a thousand and one churches”; UNESCO World Heritage."],
 ["Kars Kalesi","Kars Castle","hist",40.6136,43.0897,"Şehre hâkim tepedeki kale.","Hilltop citadel above the city."],
 ["Kümbet Camii","Church of the Holy Apostles (Kars)","hist",40.6097,43.0935,"10. yüzyılda kilise olarak yapılan, kubbeli yapı.","Domed building built as a church in the 10th century."],
 ["Kars Müzesi","Kars Museum","museum",40.6131,43.11,"Ani ve bölge buluntuları.","Finds from Ani and the region."]]},
{id:"kastamonu",il:"Kastamonu",n:["Kastamonu", "Kastamonu"],r:["Konaklar ve ahşap camiler", "Mansions & wooden mosques"],c:[41.3985,33.779],col:"#4a3a2a",p:[
 ["Kastamonu Kalesi","Kastamonu Castle","hist",41.3744,33.7697,"Şehre bakan kayalık üzerindeki kale.","Castle on a rock overlooking the city."],
 ["Nasrullah Camii","Nasrullah Mosque","hist",41.377,33.776,"16. yüzyıl Osmanlı camisi ve meydanı.","16th-century Ottoman mosque and square."],
 ["İsmail Bey Külliyesi","İsmail Bey Complex","hist",41.3841,33.777,"15. yüzyıl Candaroğulları külliyesi.","15th-century Candarid complex."],
 ["Mahmut Bey Camii","Mahmut Bey Mosque","hist",41.4806,33.6881,"Kasaba köyünde, boyalı ahşap tavanıyla ünlü 14. yüzyıl camisi; UNESCO listesinde.","14th-century mosque in Kasaba village with a painted wooden ceiling; UNESCO-listed."]]},
{id:"kayseri",il:"Kayseri",n:["Kayseri", "Kayseri"],r:["Selçuklu ve Kültepe", "Seljuks & Kültepe"],c:[38.7582,35.6124],col:"#5a4a6e",p:[
 ["Kayseri Kalesi","Kayseri Castle","hist",38.721,35.488,"Şehir merkezindeki siyah bazalt taşlı kale.","Black basalt citadel in the city centre."],
 ["Gevher Nesibe Şifahiyesi","Gevher Nesibe Medical Museum","museum",38.727,35.483,"1206’da açılan, Anadolu’nun ilk tıp okullarından; bugün tıp tarihi müzesi.","Opened in 1206, one of Anatolia’s first medical schools; now a medical history museum."],
 ["Döner Kümbet","Döner Kümbet","hist",38.714,35.497,"Kabartmalarıyla ünlü 13. yüzyıl Selçuklu kümbeti.","13th-century Seljuk tomb famed for its reliefs."],
 ["Kültepe","Kültepe","hist",38.849,35.634,"Kaniş-Karum; Anadolu’nun ilk yazılı belgelerinin bulunduğu höyük.","Kanesh-Karum, where Anatolia’s earliest written records were found."],
 ["Sultan Han (Kayseri)","Sultan Han (Kayseri)","hist",38.9729,35.8953,"13. yüzyıl Selçuklu kervansarayı.","13th-century Seljuk caravanserai."]]},
{id:"kirklareli",il:"Kırklareli",n:["Kırklareli", "Kırklareli"],r:["Trakya", "Thrace"],c:[41.6807,27.405],col:"#3a5a3a",p:[
 ["Hızırbey Külliyesi","Hızırbey Complex","hist",41.735,27.224,"15. yüzyıl Osmanlı külliyesi; cami, hamam ve arasta.","15th-century Ottoman complex with mosque, bath and bazaar."],
 ["Vize Küçük Ayasofya","Hagia Sophia of Vize","hist",41.573,27.766,"Bizans dönemi kilise, Vize’de.","Byzantine-era church in Vize."],
 ["Kırklareli Müzesi","Kırklareli Museum","museum",41.734,27.225,"Trakya’nın tarih öncesinden buluntular.","Prehistoric finds from Thrace."]]},
{id:"kirsehir",il:"Kırşehir",n:["Kırşehir", "Kırşehir"],r:["Ahilik", "Ahi brotherhood"],c:[39.218,34.039],col:"#6e4a3a",p:[
 ["Cacabey Medresesi","Cacabey Madrasa","hist",39.146,34.16,"13. yüzyılda gözlemevi olarak da kullanılan Selçuklu medresesi.","13th-century Seljuk madrasa that also served as an observatory."],
 ["Ahi Evran Türbesi","Tomb of Ahi Evran","hist",39.145,34.164,"Ahilik teşkilatının kurucusu Ahi Evran’ın türbesi.","Tomb of Ahi Evran, founder of the Ahi guild brotherhood."],
 ["Kaman Kalehöyük","Kaman-Kalehöyük","museum",39.3628,33.7867,"Japon kazı ekibinin yürüttüğü höyük ve arkeoloji müzesi.","Mound excavated by a Japanese team, with an archaeology museum."]]},
{id:"kocaeli",il:"Kocaeli",n:["Kocaeli", "Kocaeli"],r:["İzmit", "İzmit"],c:[40.7632,29.926],col:"#2a4a6e",p:[
 ["İzmit Saat Kulesi","İzmit Clock Tower","hist",40.7628,29.9197,"II. Abdülhamid döneminde yapılan saat kulesi.","Clock tower built in the reign of Abdulhamid II."],
 ["Kocaeli Müzesi","Kocaeli Museum","museum",40.7625,29.9158,"Nikomedia dönemi heykel ve kabartmaları.","Statues and reliefs from ancient Nicomedia."],
 ["Pertev Paşa Camii","Pertev Pasha Mosque","hist",40.764,29.931,"Mimar Sinan’a atfedilen 16. yüzyıl camisi.","16th-century mosque attributed to Mimar Sinan."],
 ["SEKA Kâğıt Müzesi","SEKA Paper Museum","museum",40.7611,29.9097,"Türkiye’nin ilk kâğıt fabrikasında endüstri müzesi.","Industrial museum in Turkey’s first paper mill."]]},
{id:"kutahya",il:"Kütahya",n:["Kütahya", "Kütahya"],r:["Çini ve Aizanoi", "Tiles & Aizanoi"],c:[39.3457,29.8587],col:"#2a5a7a",p:[
 ["Aizanoi","Aizanoi","hist",39.2,29.6167,"Çok iyi korunmuş Zeus Tapınağı’yla antik kent.","Ancient city with a remarkably preserved Temple of Zeus."],
 ["Kütahya Kalesi","Kütahya Castle","hist",39.4194,29.9697,"Şehre hâkim tepedeki kale.","Hilltop castle above the city."],
 ["Kütahya Çini Müzesi","Kütahya Tile Museum","museum",39.4172,29.9753,"Kütahya çiniciliğinin örnekleri.","Examples of Kütahya’s tile-making tradition."]]},
{id:"malatya",il:"Malatya",n:["Malatya", "Malatya"],r:["Arslantepe", "Arslantepe"],c:[38.3977,38.3637],col:"#7a2a3a",p:[
 ["Arslantepe","Arslantepe","hist",38.382,38.361,"Binlerce yıllık höyük ve saray kalıntıları; UNESCO Dünya Mirası.","Millennia-old mound with palace remains; UNESCO World Heritage."],
 ["Battalgazi Ulu Camii","Great Mosque of Battalgazi","hist",38.406,38.365,"13. yüzyıl Selçuklu camisi. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","13th-century Seljuk mosque. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Silahtar Mustafa Paşa Hanı","Silahtar Mustafa Pasha Han","hist",38.405,38.365,"17. yüzyıl Osmanlı kervansarayı, Battalgazi’de. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","17th-century Ottoman caravanserai in Battalgazi. Damaged in the 2023 earthquakes; check access before visiting."]]},
{id:"manisa",il:"Manisa",n:["Manisa", "Manisa"],r:["Sardes", "Sardis"],c:[38.571,27.6327],col:"#6e5a2a",p:[
 ["Sardes","Sardis","hist",38.488,28.04,"Lidya Krallığı’nın başkenti; gymnasium ve sinagog kalıntıları.","Capital of Lydia, with a gymnasium and synagogue."],
 ["Muradiye Camii (Manisa)","Muradiye Mosque (Manisa)","hist",38.61,27.4289,"Mimar Sinan’ın tasarladığı, 16. yüzyıl sonu cami.","Late-16th-century mosque designed by Mimar Sinan."],
 ["Manisa Müzesi","Manisa Museum","museum",38.6147,27.4008,"Sardes mozaik ve heykelleri.","Mosaics and statues from Sardis."]]},
{id:"kmaras",il:"Kahramanmaraş",n:["Kahramanmaraş", "Kahramanmaraş"],r:["Maraş", "Maraş"],c:[37.584,36.93],col:"#6e3a1a",p:[
 ["Kahramanmaraş Kalesi","Kahramanmaraş Castle","hist",37.5864,36.9258,"Şehrin ortasındaki tarihi kale. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","Historic citadel in the city centre. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Kahramanmaraş Ulu Camii","Great Mosque of Kahramanmaraş","hist",37.5847,36.9267,"15. yüzyıl Dulkadiroğulları camisi. 2023 depremlerinde hasar gördü; ziyaret durumunu gitmeden kontrol edin.","15th-century Dulkadirid mosque. Damaged in the 2023 earthquakes; check access before visiting."],
 ["Kahramanmaraş Müzesi","Kahramanmaraş Museum","museum",37.58,36.933,"Geç Hitit stelleri ve Germanicia mozaikleri.","Late Hittite stelae and mosaics from Germanicia."]]},
{id:"nigde",il:"Niğde",n:["Niğde", "Niğde"],r:["Kapadokya’nın güneyi", "Southern Cappadocia"],c:[37.9367,34.6727],col:"#5a4a3a",p:[
 ["Gümüşler Manastırı","Gümüşler Monastery","hist",37.9983,34.7719,"Freskleri çok iyi korunmuş kaya manastırı.","Rock-cut monastery with exceptionally preserved frescoes."],
 ["Niğde Alaeddin Camii","Alaeddin Mosque (Niğde)","hist",37.9664,34.6786,"1223’te yapılan Selçuklu camisi.","Seljuk mosque built in 1223."],
 ["Tyana","Tyana","hist",37.8481,34.6111,"Roma su kemeri kalıntılarıyla antik kent.","Ancient city with Roman aqueduct remains."]]},
{id:"ordu",il:"Ordu",n:["Ordu", "Ordu"],r:["Karadeniz", "Black Sea"],c:[41.0263,37.8093],col:"#2a6a5a",p:[
 ["Paşaoğlu Konağı","Paşaoğlu Mansion","museum",40.9829,37.8752,"19. yüzyıl konağı; bugün etnografya müzesi.","19th-century mansion, now an ethnography museum."],
 ["Taşbaşı Kilisesi","Taşbaşı Church","hist",40.9919,37.8756,"19. yüzyıl kilisesi; bugün kültür merkezi.","19th-century church, now a cultural centre."],
 ["Yason Burnu Kilisesi","Cape Jason Church","hist",41.108,37.68,"Denize uzanan burunda küçük kilise; Argonotlar efsanesiyle anılır.","Small church on a headland linked to the Argonaut legend."]]},
{id:"rize",il:"Rize",n:["Rize", "Rize"],r:["Fırtına Vadisi", "Fırtına Valley"],c:[40.989,40.6743],col:"#1f6a4a",p:[
 ["Zilkale","Zil Castle","hist",40.9592,40.9631,"Fırtına Vadisi’nde ormanlar içinde Ortaçağ kalesi.","Medieval castle in the forests of the Fırtına Valley."],
 ["Rize Kalesi","Rize Castle","hist",41.0275,40.5103,"Şehre bakan tepedeki kale.","Hilltop castle above the city."],
 ["Rize Atatürk Evi Müzesi","Atatürk House Museum (Rize)","museum",41.0233,40.5342,"Geleneksel Karadeniz evi; müze.","Traditional Black Sea house, now a museum."]]},
{id:"sakarya",il:"Sakarya",n:["Sakarya", "Sakarya"],r:["Justinianus Köprüsü", "Sangarius Bridge"],c:[40.765,30.4217],col:"#3a6a5a",p:[
 ["Justinianus Köprüsü","Sangarius Bridge","hist",40.7372,30.3728,"6. yüzyılda Bizans İmparatoru Justinianus döneminde yapılan büyük taş köprü.","Large stone bridge built under Emperor Justinian in the 6th century."],
 ["Sakarya Müzesi","Sakarya Museum","museum",40.7739,30.4017,"Tarihi bir konakta arkeoloji ve etnografya.","Archaeology and ethnography in a historic mansion."],
 ["Orhan Camii (Adapazarı)","Orhan Mosque (Adapazarı)","hist",40.7792,30.4003,"Şehrin en eski camilerinden.","One of the city’s oldest mosques."]]},
{id:"samsun",il:"Samsun",n:["Samsun", "Samsun"],r:["Kurtuluş Savaşı’nın başladığı yer", "Where the War of Independence began"],c:[41.2845,36.3383],col:"#2a4a7a",p:[
 ["Bandırma Gemi Müzesi","Bandırma Ship Museum","museum",41.264,36.355,"Atatürk’ü 19 Mayıs 1919’da Samsun’a getiren geminin kopyası.","Replica of the ship that brought Atatürk to Samsun on 19 May 1919."],
 ["Gazi Müzesi","Gazi Museum (Samsun)","museum",41.2903,36.3322,"Atatürk’ün Samsun’da kaldığı otel binası.","The hotel building where Atatürk stayed in Samsun."],
 ["Samsun Müzesi","Samsun Museum","museum",41.2897,36.3339,"Amisos hazinesi ve mozaikler.","The Amisos treasure and mosaics."],
 ["Amisos Tepesi","Amisos Hill","hist",41.3189,36.3231,"Antik Amisos’un tümülüsleri; manzaralı tepe.","Tumuli of ancient Amisos on a scenic hill."]]},
{id:"siirt",il:"Siirt",n:["Siirt", "Siirt"],r:["Tillo", "Tillo"],c:[37.939,41.977],col:"#6e4a2a",p:[
 ["Siirt Ulu Camii","Great Mosque of Siirt","hist",37.925,41.9453,"Çini süslemeli minaresiyle 12. yüzyıl camisi.","12th-century mosque with a tile-decorated minaret."],
 ["Tillo","Tillo","hist",37.9667,42.05,"İsmail Fakirullah Türbesi ve güneş ışığı düzeneğiyle tarihi kasaba.","Historic town with the Tomb of İsmail Fakirullah and its sunlight mechanism."]]},
{id:"sinop",il:"Sinop",n:["Sinop", "Sinop"],r:["Karadeniz’in ucu", "Black Sea headland"],c:[42.0252,35.152],col:"#1f4a6e",p:[
 ["Sinop Tarihi Cezaevi","Sinop Fortress Prison","museum",42.0244,35.1431,"1887’den 1999’a kadar kullanılan tarihi cezaevi; bugün müze.","Historic prison used from 1887 to 1999, now a museum."],
 ["Sinop Kalesi","Sinop Castle","hist",42.024,35.15,"Yarımadayı çevreleyen antik ve Ortaçağ surları.","Ancient and medieval walls ringing the peninsula."],
 ["Sinop Arkeoloji Müzesi","Sinop Archaeology Museum","museum",42.0275,35.1517,"Antik Sinope buluntuları ve ikonalar.","Finds from ancient Sinope and icons."],
 ["Balatlar Kilisesi","Balatlar Church","hist",42.0261,35.1572,"Roma hamamı üzerine kurulmuş Bizans kilisesi.","Byzantine church built over a Roman bath."]]},
{id:"sivas",il:"Sivas",n:["Sivas", "Sivas"],r:["Selçuklu medreseleri", "Seljuk madrasas"],c:[39.6723,37.2366],col:"#4a3a6e",p:[
 ["Çifte Minareli Medrese (Sivas)","Double Minaret Madrasa (Sivas)","hist",39.7483,37.0142,"1271’de yapılan medresenin görkemli cephesi.","Grand façade of a madrasa built in 1271."],
 ["Gök Medrese (Sivas)","Gök Madrasa (Sivas)","museum",39.7442,37.0167,"Mavi çinileriyle 13. yüzyıl Selçuklu medresesi.","13th-century Seljuk madrasa with blue tiles."],
 ["Şifaiye Medresesi","Şifaiye Madrasa","hist",39.7483,37.015,"1217’de yapılan Selçuklu darüşşifası.","Seljuk hospital built in 1217."],
 ["Buruciye Medresesi","Buruciye Madrasa","hist",39.749,37.016,"13. yüzyıl medresesi; avlusunda çay bahçesi.","13th-century madrasa with a tea garden in its courtyard."],
 ["Divriği Ulu Camii ve Darüşşifası","Great Mosque and Hospital of Divriği","hist",39.3736,38.1236,"Taş işçiliğinin şaheseri kapılarıyla UNESCO Dünya Mirası.","UNESCO World Heritage, with portals that are masterpieces of stone carving."]]},
{id:"tekirdag",il:"Tekirdağ",n:["Tekirdağ", "Tekirdağ"],r:["Marmara kıyısı", "Marmara coast"],c:[40.978,27.513],col:"#5a2a4a",p:[
 ["Rakoczi Müzesi","Rákóczi Museum","museum",40.977,27.514,"Macar Prensi II. Rakoczi Ferenc’in sürgünde yaşadığı ev.","House where Hungarian Prince Francis II Rákóczi lived in exile."],
 ["Namık Kemal Evi","Namık Kemal House","museum",40.9789,27.5167,"Şair Namık Kemal’in doğduğu ev.","Birthplace of the poet Namık Kemal."],
 ["Rüstem Paşa Camii (Tekirdağ)","Rüstem Pasha Mosque (Tekirdağ)","hist",40.979,27.512,"Mimar Sinan’ın yaptığı 16. yüzyıl camisi.","16th-century mosque by Mimar Sinan."]]},
{id:"tokat",il:"Tokat",n:["Tokat", "Tokat"],r:["Selçuklu ve Osmanlı", "Seljuk & Ottoman"],c:[40.3147,36.554],col:"#6e2a4a",p:[
 ["Gök Medrese (Tokat)","Gök Madrasa (Tokat)","museum",40.3186,36.5514,"13. yüzyıl medresesi; bugün müze.","13th-century madrasa, now a museum."],
 ["Tokat Kalesi","Tokat Castle","hist",40.3175,36.5481,"Şehrin üstündeki kayalıkta kale.","Castle on the crag above the city."],
 ["Latifoğlu Konağı","Latifoğlu Mansion","museum",40.31,36.556,"Süslemeleriyle 19. yüzyıl Osmanlı konağı.","Richly decorated 19th-century Ottoman mansion."]]},
{id:"tunceli",il:"Tunceli",n:["Tunceli", "Tunceli"],r:["Munzur", "Munzur"],c:[38.9295,39.4745],col:"#3a5a4a",p:[
 ["Pertek Kalesi","Pertek Castle","hist",38.844,39.271,"Keban Baraj Gölü’nün ortasında kalan kale.","Castle now standing in the Keban reservoir."],
 ["Mazgirt Kalesi","Mazgirt Castle","hist",39.0236,39.6007,"Mazgirt’te Ortaçağ kalesi kalıntıları.","Remains of a medieval castle at Mazgirt."]]},
{id:"usak",il:"Uşak",n:["Uşak", "Uşak"],r:["Karun Hazinesi", "Croesus Treasure"],c:[38.6365,29.275],col:"#5a5a2a",p:[
 ["Uşak Arkeoloji Müzesi","Uşak Archaeology Museum","museum",38.6742,29.4033,"Yurda geri getirilen Karun Hazinesi burada.","Home of the repatriated Lydian “Croesus Treasure”."],
 ["Blaundos","Blaundos","hist",38.3569,29.2089,"Kanyon kenarındaki antik kent.","Ancient city on the edge of a canyon."]]},
{id:"yozgat",il:"Yozgat",n:["Yozgat", "Yozgat"],r:["Bozok", "Bozok"],c:[39.7205,34.9002],col:"#4a5a3a",p:[
 ["Kerkenes","Kerkenes","hist",39.75,35.0656,"Demir Çağı’na ait dev surlu kent kalıntısı.","Ruins of a huge walled Iron Age city."],
 ["Çapanoğlu Camii","Çapanoğlu Mosque","hist",39.8219,34.8056,"18. yüzyıl Osmanlı camisi.","18th-century Ottoman mosque."],
 ["Yozgat Müzesi","Yozgat Museum","museum",39.8233,34.805,"Nizamoğlu Konağı’nda etnografya ve arkeoloji.","Ethnography and archaeology in the Nizamoğlu Mansion."],
 ["Sarıkaya Roma Hamamı","Sarıkaya Roman Bath","hist",39.494,35.373,"Hâlâ termal su akan Roma hamamı.","Roman bath where thermal water still flows."]]},
{id:"zonguldak",il:"Zonguldak",n:["Zonguldak", "Zonguldak"],r:["Batı Karadeniz", "Western Black Sea"],c:[41.4275,31.7265],col:"#2a3a4a",p:[
 ["Tios Antik Kenti","Tios","hist",41.565,32.03,"Filyos’ta kıyıdaki antik kent ve kalesi.","Coastal ancient city and castle at Filyos."],
 ["Cehennemağzı Mağaraları","Cehennemağzı Caves","hist",41.3169,31.4492,"Ereğli’de mitolojiyle anılan mağaralar.","Caves at Ereğli linked to Greek myth."]]},
{id:"aksaray",il:"Aksaray",n:["Aksaray", "Aksaray"],r:["Ihlara", "Ihlara"],c:[38.286,34.087],col:"#7a4a3a",p:[
 ["Ihlara Vadisi","Ihlara Valley","hist",38.2611,34.2922,"Kayaya oyulmuş freskli kiliselerle dolu kanyon.","Canyon lined with rock-cut, frescoed churches."],
 ["Selime Katedrali","Selime Cathedral","hist",38.3012,34.2594,"Kayaya oyulmuş büyük manastır kompleksi.","Large rock-cut monastery complex."],
 ["Sultanhanı Kervansarayı","Sultan Han (Aksaray)","hist",38.248,33.546,"1229’da yapılan, Anadolu’nun en büyük Selçuklu kervansaraylarından.","Built in 1229, one of Anatolia’s largest Seljuk caravanserais."],
 ["Aşıklı Höyük","Aşıklı Höyük","hist",38.348,34.229,"Neolitik dönemin en eski köylerinden.","One of the earliest Neolithic villages."]]},
{id:"bayburt",il:"Bayburt",n:["Bayburt", "Bayburt"],r:["Çoruh kıyısı", "Çoruh valley"],c:[40.3665,40.2185],col:"#4a3a3a",p:[
 ["Bayburt Kalesi","Bayburt Castle","hist",40.2636,40.2294,"Çoruh kıyısında şehre hâkim kale.","Castle above the city on the Çoruh river."],
 ["Baksı Müzesi","Baksı Museum","museum",40.3856,40.5664,"Bir köyde kurulmuş çağdaş sanat ve gelenek müzesi.","Village museum of contemporary art and folk tradition."]]},
{id:"karaman",il:"Karaman",n:["Karaman", "Karaman"],r:["Karamanoğulları", "Karamanids"],c:[37.2737,33.223],col:"#6e5a4a",p:[
 ["Karaman Kalesi","Karaman Castle","hist",37.1819,33.2061,"Karamanoğulları döneminden kale.","Castle from the Karamanid era."],
 ["Hatuniye Medresesi","Hatuniye Madrasa","hist",37.1831,33.2114,"1382’de yapılan, taç kapısıyla ünlü medrese.","Madrasa built in 1382, famous for its portal."],
 ["Binbir Kilise","Binbirkilise","hist",37.4372,33.1442,"Karadağ eteklerinde onlarca Bizans kilisesinin kalıntısı.","Remains of dozens of Byzantine churches on Karadağ."]]},
{id:"kirikkale",il:"Kırıkkale",n:["Kırıkkale", "Kırıkkale"],r:["Kızılırmak", "Kızılırmak"],c:[39.8835,33.6395],col:"#5a3a4a",p:[
 ["Çeşnigir Köprüsü","Çeşnigir Bridge","hist",39.5808,33.4294,"Kızılırmak üzerinde 13. yüzyıl Selçuklu köprüsü.","13th-century Seljuk bridge over the Kızılırmak."],
 ["Hasandede Türbesi","Tomb of Hasandede","hist",40.02,33.75,"Hasandede kasabasındaki türbe ve ziyaret yeri.","Tomb and pilgrimage site in the town of Hasandede."]]},
{id:"batman",il:"Batman",n:["Batman", "Batman"],r:["Hasankeyf", "Hasankeyf"],c:[37.861,41.347],col:"#3a3a5a",p:[
 ["Hasankeyf","Hasankeyf","hist",37.714,41.413,"Dicle kıyısında binlerce yıllık kent; bazı anıtları yeni yerleşim alanına taşındı.","Millennia-old town on the Tigris; some monuments were moved to the new town."],
 ["Zeynel Bey Türbesi","Tomb of Zeynel Bey","hist",37.725,41.4228,"Çinili 15. yüzyıl Akkoyunlu türbesi; yeni yerine taşındı.","Tiled 15th-century Aq Qoyunlu tomb, relocated to a new site."],
 ["Malabadi Köprüsü","Malabadi Bridge","hist",38.1536,41.2036,"12. yüzyıl Artuklu köprüsü; döneminin en geniş taş kemerlerinden.","12th-century Artuqid bridge with one of the widest stone arches of its time."]]},
{id:"sirnak",il:"Şırnak",n:["Şırnak", "Şırnak"],r:["Cizre", "Cizre"],c:[37.327,42.1893],col:"#5a4a2a",p:[
 ["Kırmızı Medrese","Red Madrasa","hist",37.3253,42.1883,"Cizre’de tarihi medrese; Mem û Zîn ile anılır.","Historic madrasa in Cizre, linked to Mem and Zin."],
 ["Mem û Zin Türbesi","Tomb of Mem and Zin","hist",37.3219,42.1865,"Efsanevi aşıklar Mem ile Zin’e atfedilen türbe.","Tomb attributed to the legendary lovers Mem and Zin."],
 ["Cizre Kalesi","Cizre Castle","hist",37.3289,42.1928,"Dicle kıyısındaki tarihi kale.","Historic castle on the Tigris."]]},
{id:"bartin",il:"Bartın",n:["Bartın", "Bartın"],r:["Amasra", "Amasra"],c:[41.747,32.386],col:"#2a5a6e",p:[
 ["Amasra Kalesi","Amasra Castle","hist",41.7497,32.3867,"Yarımadayı saran Bizans ve Ceneviz surları.","Byzantine and Genoese walls ringing the peninsula."],
 ["Amasra Müzesi","Amasra Museum","museum",41.7469,32.3831,"Antik Amastris buluntuları.","Finds from ancient Amastris."],
 ["Kemere Köprüsü","Kemere Bridge","hist",41.7503,32.3847,"Kaleye geçişi sağlayan tarihi köprü.","Historic bridge leading to the citadel."]]},
{id:"ardahan",il:"Ardahan",n:["Ardahan", "Ardahan"],r:["Kuzeydoğu", "Northeast"],c:[41.0725,42.8055],col:"#3a4a3a",p:[
 ["Ardahan Kalesi","Ardahan Castle","hist",41.1183,42.7031,"Kura Nehri kıyısında 16. yüzyıl Osmanlı kalesi.","16th-century Ottoman castle on the Kura river."],
 ["Şeytan Kalesi","Devil’s Castle","hist",41.1542,43.1314,"Kanyon kenarındaki sarp kayalıkta Ortaçağ kalesi.","Medieval castle on a sheer canyon edge."]]},
{id:"igdir",il:"Iğdır",n:["Iğdır", "Iğdır"],r:["Ağrı Dağı eteği", "Foot of Mount Ararat"],c:[39.924,44.038],col:"#5a3a3a",p:[
 ["Iğdır Soykırım Anıtı ve Müzesi","Iğdır Genocide Memorial and Museum","museum",39.9369,44.0794,"Şehrin girişindeki anıt ve müze.","Memorial and museum at the city entrance."]]},
{id:"yalova",il:"Yalova",n:["Yalova", "Yalova"],r:["Termal", "Termal"],c:[40.6355,29.2205],col:"#2a6a6e",p:[
 ["Termal Atatürk Köşkü","Atatürk Mansion (Termal)","museum",40.611,29.176,"Atatürk’ün kaldığı köşk; bugün müze.","Mansion where Atatürk stayed, now a museum."],
 ["Yürüyen Köşk","Walking Mansion","museum",40.6647,29.2978,"Ağacı kesmemek için raylarla kaydırılan Atatürk köşkü.","Atatürk’s mansion that was moved on rails to save a tree."]]},
{id:"kilis",il:"Kilis",n:["Kilis", "Kilis"],r:["Suriye sınırı", "Syrian border"],c:[36.7485,37.0125],col:"#6e4a4a",p:[
 ["Ravanda Kalesi","Ravanda Castle","hist",36.8732,37.0537,"Haçlılar döneminde de kullanılan tepe kalesi.","Hilltop castle also used in the Crusader period."],
 ["Kilis Ulu Camii","Great Mosque of Kilis","hist",36.7136,37.1153,"Şehrin tarihi camisi.","The city’s historic mosque."]]},
{id:"osmaniye",il:"Osmaniye",n:["Osmaniye", "Osmaniye"],r:["Karatepe", "Karatepe"],c:[37.1707,36.2073],col:"#4a6a4a",p:[
 ["Karatepe-Aslantaş","Karatepe","museum",37.3164,36.2386,"Fenike ve Luvi dilinde iki dilli yazıtıyla açık hava müzesi.","Open-air museum with a bilingual Phoenician–Luwian inscription."],
 ["Kastabala","Castabala","hist",37.1774,36.1874,"Sütunlu caddesi ve kalesiyle antik kent.","Ancient city with a colonnaded street and castle."],
 ["Toprakkale","Toprakkale","hist",37.0639,36.1469,"Siyah bazalt taşlı Ortaçağ kalesi.","Medieval castle of black basalt."]]},
{id:"duzce",il:"Düzce",n:["Düzce", "Düzce"],r:["Konuralp", "Konuralp"],c:[40.904,31.1525],col:"#3a6a3a",p:[
 ["Prusias ad Hypium","Prusias ad Hypium","hist",40.9061,31.1481,"Konuralp’te antik tiyatro ve sur kalıntıları.","Ancient theatre and walls at Konuralp."],
 ["Konuralp Müzesi","Konuralp Museum","museum",40.905,31.153,"Antik kentin heykel ve mozaikleri.","Statues and mosaics from the ancient city."]]},
{id:"mus",il:"Muş",n:["Muş", "Muş"],r:["Malazgirt", "Manzikert"],c:[38.9115,42.012],col:"#5a4a5a",p:[
 ["Malazgirt Kalesi","Malazgirt Castle","hist",39.1468,42.5449,"1071 Malazgirt Meydan Muharebesi’yle anılan kentin kalesi.","Castle of the town famed for the Battle of Manzikert in 1071."],
 ["Arak Manastırı","Arakelots Monastery","hist",38.6958,41.5195,"Muş Ovası’na bakan Ortaçağ Ermeni manastırı kalıntıları.","Ruins of a medieval Armenian monastery above the Muş plain."]]}
];
