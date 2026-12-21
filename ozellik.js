/* Gezgin – yeni özellikler: Gezgin AI, hızlı gezi planı, "Bugün nereye gitsem?", gezgin pasaportu,
   puanlama, cihazlar arası liste eşitleme. Uygulamanın iç işlevlerine window.GZ köprüsüyle erişir (app.js sonu).
   Sunucu: Cloudflare Worker (worker/src/index.js). Planlar yalnızca sitedeki gerçek yerlerden yapılır. */
(function(){
const API='https://gezgin-api.gezginharita.workers.dev';
/* Anonim sayaç: yalnızca günlük toplam sayılar. Çerez yok, kimlik yok; cihazda sadece "bugün sayıldı" tarihi tutulur. */
(()=>{try{const ad=a=>navigator.sendBeacon(API+'/tikla',new Blob([JSON.stringify({ad:a})],{type:'text/plain'}));
  const gun=new Date().toISOString().slice(0,10);ad('acilis');
  if(localStorage.getItem('gz-sayac')!==gun){localStorage.setItem('gz-sayac',gun);ad('tekil');
    /* Geliş yeri: önce paylaştığımız bağlantıdaki ?k= etiketi, sonra uygulama içi tarayıcı (yalnızca cihazda bakılır, gönderilmez), sonra yönlendiren site.
       Sunucuya yalnızca "kaynak-instagram" gibi tek bir sayaç adı gider. */
    const K={ig:'instagram',instagram:'instagram',tt:'tiktok',tiktok:'tiktok',yt:'youtube',youtube:'youtube',fb:'facebook',facebook:'facebook',wa:'whatsapp',x:'x'};
    const u=new URL(location.href),q=(u.searchParams.get('k')||'').toLowerCase(),ua=navigator.userAgent;
    const r=(()=>{try{return new URL(document.referrer).hostname}catch{return ''}})();
    const kay=K[q]||(/Instagram/.test(ua)?'instagram':/musical_ly|Bytedance|TikTok/i.test(ua)?'tiktok':/FBAN|FBAV|FB_IAB/.test(ua)?'facebook':
      !r||r===location.hostname?'direkt':/instagram/.test(r)?'instagram':/tiktok/.test(r)?'tiktok':/google\./.test(r)?'google':/youtube|youtu\.be/.test(r)?'youtube':
      /facebook|fb\./.test(r)?'facebook':/whatsapp/.test(r)?'whatsapp':/^t\.co$|twitter|x\.com/.test(r)?'x':/bing\.|yandex|duckduckgo|yahoo\./.test(r)?'arama':'diger');
    ad('kaynak-'+kay)}
  /* ?k= etiketini adres çubuğundan temizle (paylaşılan linkler sade kalsın) */
  {const u=new URL(location.href);if(u.searchParams.has('k')){u.searchParams.delete('k');history.replaceState(history.state,'',u.pathname+u.search+u.hash)}}
  }catch{}})();
/* Konaklama ortaklığı (Travelpayouts).
   ORTAKLIK.sablon boşken düğme Google Haritalar'da yakındaki otelleri açar ve destek notu görünmez.
   Etkinleştirmek için: Travelpayouts'un bağlantı oluşturucusundan alınan örnek bağlantıda hedef adresin yerine {URL} yaz,
   ORTAKLIK.hedef'i onaylanan programa göre 'booking' ya da 'trivago' yap. */
const ORTAKLIK={sablon:'',hedef:'booking'};
const otelHedef=i=>{const dil=document.documentElement.lang||'tr',ad=encodeURIComponent(window.GZ?.nameOf?window.GZ.nameOf(i):'');
  if(ORTAKLIK.hedef==='trivago')return`https://www.trivago.com.tr/${dil==='tr'?'tr':'en-US'}/srl?search=${ad}`;
  return`https://www.booking.com/searchresults.html?ss=${ad}&latitude=${i.lat}&longitude=${i.lon}&dest_type=latlong&lang=${dil}`};
const ORTAK_ACIK=()=>ORTAKLIK.sablon.includes('{URL}');
const KONAKLAMA_URL=i=>ORTAK_ACIK()?ORTAKLIK.sablon.replace('{URL}',encodeURIComponent(otelHedef(i)))
  :`https://www.google.com/maps/search/${encodeURIComponent(document.documentElement.lang==='tr'?'otel':'hotel')}/@${i.lat},${i.lon},14z`;
/* Klook (Travelpayouts) bilet ve turlar. Bağlantı Travelpayouts'un kendi yönlendirmesinden geçer, böylece her tıklama hesaba sayılır.
   Türkiye'de yalnızca Klook'ta tur/bilet bulunan turistik bölgelerde, dünyada her ünlü yerde gösterilir. */
const KLOOK_SABLON='https://tp.media/r?campaign_id=137&marker=819740&p=4110&trs=614594&u={URL}';
const KLOOK_TR={istanbul:'Istanbul',kapadokya:'Cappadocia',efes:'Ephesus',pamukkale:'Pamukkale',antalya:'Antalya',bodrum:'Bodrum',canakkale:'Troy',ankara:'Ankara',trabzon:'Trabzon',bursa:'Bursa',konya:'Konya'};
const klookSorgu=i=>{if(!i||i.cat==='event'||!i.guide)return '';const Z=window.GZ,g=Z?.findG?.(i.guide);if(!g)return '';
  if(Z.isW?.(g))return (i.cat==='hist'||i.cat==='museum')&&Array.isArray(i.name)?(i.name[1]||i.name[0]):'';
  return KLOOK_TR[g.id]||''};
// Klook'ta Türkçe sürüm yok (/tr/ ana sayfaya atıyor); arama sayfası en-US ile açılır, Klook dili ve para birimini sonra kendisi önerir.
const klookURL=q=>KLOOK_SABLON.replace('{URL}',encodeURIComponent(`https://www.klook.com/en-US/search/result/?query=${encodeURIComponent(q)}`));
/* Diğer Travelpayouts ortaklıkları: yalnızca tıklanınca çalışan yönlendirme linkleri (sayfaya takip kodu eklenmez). */
const TP=(c,p,u)=>`https://tp.media/r?campaign_id=${c}&marker=819740&p=${p}&trs=614594&u=${encodeURIComponent(u)}`;
const tiqetsURL=q=>TP(89,2074,`https://www.tiqets.com/en/search?q=${encodeURIComponent(q)}`);
const ARAC_URL=TP(222,5996,'https://getrentacar.com/'),TRANSFER_URL=TP(147,4439,'https://gettransfer.com/'),ESIM_URL=TP(224,5998,'https://yesim.tech/');
/* Yesim'in ülke sayfaları (yesim.tech site haritasından, 2026-12-11). Listede olmayan ülkede genel sayfa açılır. */
const ESIM_UL={"FR":"france","IT":"italy","ES":"spain","US":"united-states","GB":"united-kingdom","GR":"greece","JP":"japan","EG":"egypt","DE":"germany","MX":"mexico","PT":"portugal","TH":"thailand","AT":"austria","CZ":"czech-republic","HR":"croatia","IN":"india","PE":"peru","MA":"morocco","BR":"brazil","AE":"united-arab-emirates","JO":"jordan","VN":"vietnam","KH":"cambodia","ID":"indonesia","AR":"argentina","RU":"russia","HU":"hungary","PL":"poland","IL":"israel","BE":"belgium","IE":"ireland","CH":"switzerland","LK":"sri-lanka","NP":"nepal","KR":"south-korea","MY":"malaysia","SG":"singapore","ZA":"south-africa","TN":"tunisia","UZ":"uzbekistan","AZ":"azerbaijan","GE":"georgia","AM":"armenia","IQ":"iraq","PK":"pakistan","VA":"italy","PS":"palestine","UA":"ukraine","SE":"sweden","FI":"finland","BG":"bulgaria","SA":"saudi-arabia","AF":"afghanistan","AU":"australia","NO":"norway","RS":"serbia","RO":"romania","DZ":"algeria","SK":"slovakia","CY":"cyprus","EE":"estonia","CL":"chile","LT":"lithuania","GT":"guatemala","MT":"malta","AL":"albania","LV":"latvia","CA":"canada","BY":"belarus","CO":"colombia","OM":"oman","KZ":"kazakhstan","BD":"bangladesh","LA":"laos","TZ":"tanzania","MK":"macedonia","BO":"bolivia","ET":"ethiopia","SD":"sudan","GH":"ghana","BH":"bahrain","CU":"cuba","SI":"slovenia","MN":"mongolia","PH":"philippines","LU":"luxembourg","NG":"nigeria","TW":"taiwan","KE":"kenya","KG":"kyrgyzstan","IS":"iceland","NZ":"new-zealand","QA":"qatar","ME":"montenegro","TJ":"tajikistan","VE":"venezuela","BN":"brunei","MG":"madagascar","MD":"moldova","PY":"paraguay","UY":"uruguay","SV":"el-salvador","BJ":"benin","BT":"bhutan","LI":"liechtenstein","PA":"panama","DO":"dominican-republic","NI":"nicaragua","CR":"costa-rica","SN":"senegal","EC":"ecuador","NE":"niger","SR":"suriname","MC":"monaco","CM":"cameroon","UG":"uganda","BZ":"belize","HN":"honduras","CV":"cape-verde","ZW":"zimbabwe","RW":"rwanda","BW":"botswana","AO":"angola","JM":"jamaica","TD":"chad","MZ":"mozambique","PG":"papua-new-guinea","KW":"kuwait","MV":"maldives","ZM":"zambia","AG":"antigua-and-barbuda","FJ":"fiji","CI":"ivory-coast","MU":"mauritius","CD":"democratic-republic-of-the-congo","AD":"andorra","BB":"barbados","CN":"china"};
const esimURL=g=>{const s=ESIM_UL[g?.iso];return s?TP(224,5998,`https://yesim.tech/country/${s}/`):ESIM_URL};
const TRANSFER_TR=new Set(['istanbul','antalya','bodrum']);
const ekOrtak=i=>{const Z=window.GZ,g=i?.guide&&Z?.findG?.(i.guide),out=[];if(!g||i.cat==='event')return out;
  const w=Z.isW?.(g),tarihi=i.cat==='hist'||i.cat==='museum',en=Array.isArray(i.name)?(i.name[1]||i.name[0]):'';
  if(tarihi&&en&&(w||KLOOK_TR[g.id]))out.push(['tiqets',tiqetsURL(en)]);
  if(w)out.push(['esim',esimURL(g)]);else if(TRANSFER_TR.has(g.id))out.push(['transfer',TRANSFER_URL]);else out.push(['arac',ARAC_URL]);
  return out};
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];

const TX={
tr:{
 nav:'Planla',title:'Gezini planla',sub:'Nereye, ne kadar süre, neler seviyorsun? Sitedeki gerçek yerlerden saatli bir gün planı çıkaralım.',
 tAi:'Gezgin AI',tQuick:'Hızlı plan',tToday:'Bugün nereye gitsem?',tGem:'💎 Gizli cennetler',gemLead:'Kalabalıktan uzak, az bilinen tarihi yerler. Gezginlerin önerilerinden seçildi, Vikipedi ve Vikiveri ile doğrulandı.',gemTag:'💎 Gizli cennet',gemNone:'Liste hazırlanıyor.',sugBtn:'💡 Bildiğin bir gizli cenneti öner',sugH:'Gezginlerin önerileri',sugTitle:'Gizli cennet öner',sugName:'Yerin adı *',sugWhere:'İl / ilçe / köy',sugType:'Türü',sugTypes:['Tarihi yer','Doğa','Köy / kasaba','Müze','Diğer'],sugText:'Neden görülmeli? Nasıl gidilir? *',sugLoc:'Konum *',sugLocBtn:'📍 Şu an oradayım',sugLocPh:'Google Haritalar bağlantısı ya da 38.64, 34.83',sugPhoto:'Fotoğraf (isteğe bağlı)',sugBy:'Adın (isteğe bağlı)',sugSend:'Öneriyi gönder',sugOk:'Teşekkürler! Önerin incelendikten sonra burada yayınlanacak.',sugNote:'Öneriler yapay zekâ ve editör kontrolünden sonra yayınlanır. Konum ve bilgiler doğrulanmadan haritaya eklenmez.',sugLocBad:'Konumu anlayamadım. Google Haritalar bağlantısı ya da enlem, boylam yaz.',sugBadge:'Gezgin önerisi · doğrulanmadı',stamp:'📍 Damga al',stampOk:'Damga basıldı! Pasaportuna işlendi.',stampFar:km=>`Damga için yerinde olmalısın (yaklaşık ${km} km uzaktasın).`,stampNo:'Konumun alınamadı.',stampHave:'✓ Damgalı',pStamps:'damga',
 city:'Şehir ya da ülke',cityPick:'Seç…',world:'Dünya',turkey:'Türkiye',
 aiPh:'Örn: Sevgilimle hafta sonu, bütçemiz 3.000 TL. Müzeleri ve manzarayı seviyoruz, çok yürümek istemiyoruz.',
 aiEx:['Ailemle yarım gün, çocuklar küçük','Tarih meraklısıyım, tam gün yoğun program','Yağmurlu bir gün, kapalı mekânlar'],
 aiGo:'Planımı hazırla',aiNote:'Gezgin AI yalnızca sitedeki gerçek yerleri kullanır; saatleri ve giriş ücretlerini gitmeden kontrol et.',
 aiWait:'Gezgin AI planını hazırlıyor…',aiErr:'Gezgin AI şu an yanıt veremedi.',tryQuick:'Hızlı planı göster',needCity:'Önce bir şehir seç.',needText:'Gezini birkaç kelimeyle anlat.',
 date:'Tarih',start:'Başlangıç',len:'Süre',half:'Yarım gün',full:'Tam gün',interest:'İlgi',all:'Hepsi',hist:'Tarihi yerler',mus:'Müzeler',
 pace:'Tempo',slow:'Sakin',normal:'Normal',fast:'Yoğun',walk:'Yürüme mesafesinde kalsın',quickGo:'Planı oluştur',
 todayLead:'Konumuna ve bugünkü havaya göre yakınındaki en iyi yerleri önerelim.',todayGo:'Konumuma göre öner',locating:'Konumun alınıyor…',
 locDenied:'Konum izni verilmedi. Tarayıcı ayarlarından izin verip tekrar dene ya da yukarıdan bir şehir seçip plan yap.',
 noNear:'Yakınında kayıtlı tarihi yer ya da müze bulamadık.',exploreNear:'Çevremi haritada tara',rainy:'Bugün hava yağışlı; kapalı mekânları öne aldık.',
 sunny:'Hava güzel; açık hava yerlerini de ekledik.',planThese:'Bunlarla yarım günlük plan yap',open:'Aç',
 planTag:'Gezi planı',aiTag:'Gezgin AI',walkMin:m=>`Yürüyerek ~${m} dk`,carMin:m=>`Araç ya da toplu taşımayla ~${m} dk`,mins:m=>`~${m} dk`,
 lunch:'Öğle arası (yakında bir yerde)',route:'Rotayı Google Haritalar’da aç',addAll:'Hepsini listeme ekle',added:n=>`${n} yer listene eklendi`,close:'Kapat',
 days:n=>`${n} gün`,dayH:(n,d)=>`${n}. gün · ${d}`,walkRoute:'Yürüyüş rotası',dayMap:'Bu günü haritada aç',daysShort:n=>`Bu şehirdeki yerler ${n} günü dolduruyor; planı ${n} güne göre yaptık.`,
 planNote:'Plan, Gezgin’deki yer verilerinden otomatik oluşturuldu. Süreler tahminidir; müze saatlerini ve girişleri gitmeden kontrol et.',
 skipped:n=>`${n} yer o saatte kapalı görünüyor, plana alınmadı.`,few:'Bu şehir için plan yapacak kadar yer bulamadık.',tips:'İpuçları',
 pass:'Gezgin pasaportum',passSub:'“Gezdim” dediğin her yer pasaportuna işlenir.',pPlaces:'yer',pCities:'şehir',pCountries:'ülke',pMus:'müze',
 badges:[['first','İlk adım','İlk yerini işaretle',1,'p'],['curious','Meraklı','5 yer gez',5,'p'],['explorer','Kâşif','15 yer gez',15,'p'],['traveler','Gezgin','30 yer gez',30,'p'],['master','Usta gezgin','60 yer gez',60,'p'],
  ['mus5','Müze sever','5 müze gez',5,'m'],['mus25','Müze kurdu','25 müze gez',25,'m'],['city3','Şehir şehir','3 şehirde yer gez',3,'c'],['city10','Yurt gezgini','10 şehirde yer gez',10,'c'],['world1','Sınır ötesi','Yurt dışında bir yer gez',1,'w'],['world5','Dünya vatandaşı','5 ülkede yer gez',5,'w'],['st1','Yerinde','İlk damganı al',1,'s'],['st10','Damga koleksiyoncusu','10 damga topla',10,'s']],
 passShare:'Pasaportu paylaş',passTxt:(a,b,c,d)=>`Gezgin pasaportum: ${a} yer, ${b} şehir, ${c} ülke, ${d} müze 🗺️ gezginharita.com`,copied:'Kopyalandı',passEmpty:'Bir yerin kartında “Gezdim olarak işaretle”ye dokununca pasaportun dolmaya başlar.',
 sync:'Cihazlar arası eşitle',syncLead:'Listeni ve gittiğin yerleri bir kodla telefonun ve bilgisayarın arasında eşitle. Giriş gerekmez.',
 syncMake:'Eşitleme kodu oluştur',syncCode:'Eşitleme kodun',syncAuto:'Bu cihazdaki değişiklikler bu koda otomatik kaydedilir. Diğer cihazda bu kodu gir.',
 syncEnter:'Başka cihazdaki kodu gir',syncGet:'Bağlan',syncOk:'Liste eşitlendi',syncBad:'Kod bulunamadı',syncOff:'Bu cihazı ayır',syncErr:'Sunucuya ulaşılamadı',
 rate:'Puanla',hotels:'Yakındaki oteller',tickets:'🎟 Bilet ve turlar',tiqets:'🎫 Giriş bileti',esim:'📶 Yurt dışı internet (eSIM)',transfer:'✈️ Havalimanı transferi',arac:'🚗 Araç kirala',hotelNote:'Bilet ya da rezervasyonunu buradan alırsan, sana hiçbir ek ücret olmadan Gezgin’in ücretsiz kalmasına destek olursun 💛',rateNone:'Henüz puan yok, ilk puanı sen ver.',rateN:(a,n)=>`${a} · ${n} oy`,rateMine:y=>`Senin puanın: ${y}`,rateV:(a,n)=>`✓ ziyaretçiler: ${a} · ${n} oy`,rateVT:'Damga basıp puan verenlerin ortalaması',rateThanks:'Teşekkürler!',star:n=>`${n} yıldız`
},
en:{
 nav:'Plan',title:'Plan your trip',sub:'Where, for how long, and what do you love? We build a timed day plan from real places on Gezgin.',
 tAi:'Gezgin AI',tQuick:'Quick plan',tToday:'Where should I go today?',tGem:'💎 Hidden gems',gemLead:'Lesser-known historic places, away from the crowds. Picked from Turkish travellers’ suggestions and checked against Wikipedia and Wikidata.',gemTag:'💎 Hidden gem',gemNone:'List coming soon.',sugBtn:'💡 Suggest a hidden gem you know',sugH:'Travellers’ suggestions',sugTitle:'Suggest a hidden gem',sugName:'Place name *',sugWhere:'Province / district / village',sugType:'Type',sugTypes:['Historic site','Nature','Village / town','Museum','Other'],sugText:'Why see it? How to get there? *',sugLoc:'Location *',sugLocBtn:'📍 I’m there now',sugLocPh:'Google Maps link or 38.64, 34.83',sugPhoto:'Photo (optional)',sugBy:'Your name (optional)',sugSend:'Send suggestion',sugOk:'Thanks! Your suggestion will appear here after review.',sugNote:'Suggestions are published after AI and editor review. Nothing is added to the map before the location and details are verified.',sugLocBad:'Couldn’t read the location. Paste a Google Maps link or latitude, longitude.',sugBadge:'Traveller suggestion · unverified',stamp:'📍 Get stamp',stampOk:'Stamped! Added to your passport.',stampFar:km=>`You need to be there for a stamp (about ${km} km away).`,stampNo:'Couldn’t get your location.',stampHave:'✓ Stamped',pStamps:'stamps',
 city:'City or country',cityPick:'Choose…',world:'World',turkey:'Türkiye',
 aiPh:'E.g. A weekend with my partner, budget 3,000 TL. We love museums and views, and don’t want to walk too much.',
 aiEx:['Half a day with my family, young kids','History lover, full and busy day','Rainy day, indoor places'],
 aiGo:'Build my plan',aiNote:'Gezgin AI only uses real places on Gezgin; check opening hours and tickets before you go.',
 aiWait:'Gezgin AI is preparing your plan…',aiErr:'Gezgin AI couldn’t answer right now.',tryQuick:'Show a quick plan',needCity:'Choose a city first.',needText:'Describe your trip in a few words.',
 date:'Date',start:'Start',len:'Length',half:'Half day',full:'Full day',interest:'Interest',all:'All',hist:'Historic sites',mus:'Museums',
 pace:'Pace',slow:'Relaxed',normal:'Normal',fast:'Packed',walk:'Keep it walkable',quickGo:'Create plan',
 todayLead:'We suggest the best places near you, based on your location and today’s weather.',todayGo:'Suggest near me',locating:'Finding your location…',
 locDenied:'Location permission was denied. Allow it in your browser settings, or choose a city above to make a plan.',
 noNear:'We couldn’t find saved historic places or museums near you.',exploreNear:'Scan my area on the map',rainy:'It’s wet today, so indoor places come first.',
 sunny:'Nice weather today, so outdoor sites are included.',planThese:'Make a half-day plan with these',open:'Open',
 planTag:'Trip plan',aiTag:'Gezgin AI',walkMin:m=>`~${m} min walk`,carMin:m=>`~${m} min by car or transit`,mins:m=>`~${m} min`,
 lunch:'Lunch break (somewhere nearby)',route:'Open route in Google Maps',addAll:'Add all to my list',added:n=>`${n} places added to your list`,close:'Close',
 days:n=>`${n} days`,dayH:(n,d)=>`Day ${n} · ${d}`,walkRoute:'Walking route',dayMap:'Open this day on the map',daysShort:n=>`This city's places fill ${n} days, so the plan covers ${n} days.`,
 planNote:'This plan was made automatically from Gezgin’s place data. Times are estimates; check museum hours and tickets before you go.',
 skipped:n=>`${n} places look closed at that time and were left out.`,few:'We couldn’t find enough places in this city for a plan.',tips:'Tips',
 pass:'My Gezgin passport',passSub:'Every place you mark as “Visited” is stamped in your passport.',pPlaces:'places',pCities:'cities',pCountries:'countries',pMus:'museums',
 badges:[['first','First step','Mark your first place',1,'p'],['curious','Curious','Visit 5 places',5,'p'],['explorer','Explorer','Visit 15 places',15,'p'],['traveler','Traveller','Visit 30 places',30,'p'],['master','Master traveller','Visit 60 places',60,'p'],
  ['mus5','Museum lover','Visit 5 museums',5,'m'],['mus25','Museum buff','Visit 25 museums',25,'m'],['city3','City hopper','Visit places in 3 cities',3,'c'],['city10','Road tripper','Visit places in 10 cities',10,'c'],['world1','Beyond borders','Visit a place abroad',1,'w'],['world5','World citizen','Visit places in 5 countries',5,'w'],['st1','On the spot','Get your first stamp',1,'s'],['st10','Stamp collector','Collect 10 stamps',10,'s']],
 passShare:'Share passport',passTxt:(a,b,c,d)=>`My Gezgin passport: ${a} places, ${b} cities, ${c} countries, ${d} museums 🗺️ gezginharita.com`,copied:'Copied',passEmpty:'Tap “Mark as visited” on a place to start filling your passport.',
 sync:'Sync between devices',syncLead:'Sync your list and visited places between your phone and computer with a code. No sign-in needed.',
 syncMake:'Create a sync code',syncCode:'Your sync code',syncAuto:'Changes on this device are saved to this code automatically. Enter it on your other device.',
 syncEnter:'Enter a code from another device',syncGet:'Connect',syncOk:'List synced',syncBad:'Code not found',syncOff:'Unlink this device',syncErr:'Couldn’t reach the server',
 rate:'Rate',hotels:'Hotels nearby',tickets:'🎟 Tickets & tours',tiqets:'🎫 Entry tickets',esim:'📶 Travel data (eSIM)',transfer:'✈️ Airport transfer',arac:'🚗 Rent a car',hotelNote:'Book through these links and you help keep Gezgin free, at no extra cost to you 💛',rateNone:'No ratings yet, be the first.',rateN:(a,n)=>`${a} · ${n} ratings`,rateMine:y=>`Your rating: ${y}`,rateV:(a,n)=>`✓ visitors: ${a} · ${n} votes`,rateVT:'Average of people who stamped their passport here',rateThanks:'Thanks!',star:n=>`${n} stars`
}};

function start(){
const G=window.GZ;if(!G)return;
const L=()=>G.lang()==='tr'?TX.tr:TX.en,T=(k,...a)=>{const v=L()[k];return typeof v==='function'?v(...a):v};
const esc=G.esc,store=G.store;
const fmtT=m=>{m=Math.round(m);return `${String(Math.floor(m/60)%24).padStart(2,'0')}:${String(m%60).padStart(2,'0')}`};
const km=(a,b)=>G.dist(a.lat,a.lon,b.lat,b.lon)/1000;
const loc=()=>G.lang()==='tr'?'tr-TR':(document.documentElement.lang||'en');

/* ---------- stil ---------- */
const css=document.createElement('style');css.textContent=`
.planla{padding-block:clamp(32px,5vw,60px);background:var(--card);border-block:1px solid var(--line)}
.pl-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 18px}
.pl-tabs button{min-height:44px;padding:0 18px;border-radius:22px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);font-weight:700;cursor:pointer}
.pl-tabs button[aria-selected=true]{background:var(--brand);border-color:var(--brand);color:var(--cream)}
.pl-box{background:var(--bg);border:1.5px solid var(--line);border-radius:22px;padding:clamp(16px,3vw,26px);display:grid;gap:14px;max-width:860px}
.pl-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.pl-box label{display:grid;gap:5px;font-size:14px;font-weight:700;color:var(--mute)}
.pl-box select,.pl-box input,.pl-box textarea{font:inherit;font-size:16px;color:var(--ink);background:var(--card);border:1.5px solid var(--line);border-radius:14px;padding:11px 12px;min-height:46px;width:100%}
.pl-box textarea{min-height:96px;resize:vertical}
.pl-box .ck{display:flex;align-items:center;gap:8px;font-weight:600;color:var(--ink)}.pl-box .ck input{width:20px;min-height:20px;accent-color:var(--brand)}
.pl-ex{display:flex;gap:8px;flex-wrap:wrap}.pl-ex button{min-height:36px;border-radius:18px;border:1px dashed var(--line);background:transparent;color:var(--ink);padding:0 12px;cursor:pointer;font-size:14px}
.pl-go{justify-self:start;min-height:48px;padding:0 24px;border-radius:24px;border:0;background:var(--brand);color:var(--cream);font-weight:800;font-size:16px;cursor:pointer}
.pl-note{font-size:13px;color:var(--mute);margin:0}
.pl-err{color:#b3261e;font-weight:600;margin:0}
.pl-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.pl-card{background:var(--card);border:1.5px solid var(--line);border-radius:16px;padding:12px 14px;display:grid;gap:4px;text-align:left;font:inherit;color:inherit;cursor:pointer}
.pl-card b{font-size:16px}.pl-card span{font-size:13px;color:var(--mute)}
.tl{list-style:none;margin:14px 0;padding:0;display:grid;gap:0}
.tl li{display:grid;grid-template-columns:64px minmax(0,1fr);gap:12px;padding:10px 0;border-top:1px solid var(--line)}
.tl li:first-child{border-top:0}
.tl .tm{font:800 20px/1.1 Fraunces,serif;color:var(--brand2);font-variant-numeric:tabular-nums}
.tl .nm{font:700 17px Figtree,sans-serif;background:none;border:0;padding:0;color:var(--ink);text-align:left;cursor:pointer;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}
.tl .sm{font-size:13px;color:var(--mute)}.tl .why{font-size:14px;margin-top:3px}
.tl .leg{grid-column:2;font-size:13px;color:var(--mute);padding:0 0 4px}
.tl li.brk .nm{text-decoration:none;cursor:default;font-weight:600;color:var(--mute)}
.tl li.legrow{border-top:0;padding:0}
.pp{display:grid;gap:14px;background:var(--card);border:1.5px solid var(--line);border-radius:20px;padding:18px;margin:6px 0 18px}
.pp h3{font-size:22px}.pp .st{display:flex;gap:22px;flex-wrap:wrap}.pp .st b{display:block;font:800 30px/1 Fraunces,serif;color:var(--brand2)}.pp .st span{font-size:13px;color:var(--mute)}
.bdg{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.bd{border:1.5px solid var(--line);border-radius:14px;padding:9px 11px;font-size:13px;opacity:.55}
.bd.on{opacity:1;border-color:var(--brand2);background:color-mix(in srgb,var(--brand2) 10%,transparent)}
.bd b{display:block;font-size:14px}.bd i{display:block;height:5px;border-radius:3px;background:var(--line);margin-top:6px;overflow:hidden}.bd i s{display:block;height:100%;background:var(--brand2)}
.sy{border:1.5px solid var(--line);border-radius:20px;padding:4px 16px;margin:0 0 18px;background:var(--card)}
.sy summary{cursor:pointer;font-weight:700;min-height:44px;display:flex;align-items:center}
.sy .row{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 14px}.sy input{font:inherit;font-size:16px;letter-spacing:2px;text-transform:uppercase;padding:10px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);width:12em}
.sy .code{font:800 26px/1.2 Fraunces,serif;letter-spacing:3px;color:var(--brand2)}
.gzp{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0 2px}
.gzp .stars{display:flex}.gzp .stars button{width:36px;height:36px;border:0;background:none;padding:0;cursor:pointer;color:var(--line);font-size:26px;line-height:1}
.gz-hnote{flex-basis:100%;margin:0;font-size:12.5px;color:var(--mute)}.gzp .stars button.on{color:#e0a100}.gzp span{font-size:13px;color:var(--mute)}.gzp .gzv{font-weight:700;color:light-dark(#1f6b3a,#7fd49b)}
`;document.head.appendChild(css);

/* ---------- bölüm ---------- */
let sec=$('#planla');
if(!sec){sec=document.createElement('section');sec.id='planla';sec.className='planla';const before=$('#main');before.parentNode.insertBefore(sec,before)}
let tab=store.get('gz-pl-tab','ai');
const cityOpts=()=>{
  const tr=G.GUIDES().map(g=>[g.id,G.gName(g)]).sort((a,b)=>a[1].localeCompare(b[1],'tr'));
  const w=G.WORLD().map(g=>[g.id,G.gName(g)]).sort((a,b)=>a[1].localeCompare(b[1],loc()));
  const cur=store.get('gz-pl-city','');
  return `<option value="">${esc(T('cityPick'))}</option><optgroup label="${esc(T('turkey'))}">${tr.map(([v,n])=>`<option value="${esc(v)}"${v===cur?' selected':''}>${esc(n)}</option>`).join('')}</optgroup>`+
    (w.length?`<optgroup label="${esc(T('world'))}">${w.map(([v,n])=>`<option value="${esc(v)}"${v===cur?' selected':''}>${esc(n)}</option>`).join('')}</optgroup>`:'')};
const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
function renderSec(){
  const citySel=id=>`<label>${esc(T('city'))}<select id="${id}" class="pl-city">${cityOpts()}</select></label>`;
  const panes={
    ai:`<div class="pl-box" role="tabpanel">${citySel('plCityA')}
      <label>${esc(T('tAi'))}<textarea id="plAsk" maxlength="600" placeholder="${esc(T('aiPh'))}">${esc(store.get('gz-pl-ask',''))}</textarea></label>
      <div class="pl-ex">${T('aiEx').map(x=>`<button type="button" data-ex="${esc(x)}">${esc(x)}</button>`).join('')}</div>
      <button class="pl-go" type="button" id="plAiGo">${esc(T('aiGo'))}</button><p class="pl-err" id="plAiErr" hidden></p><p class="pl-note">${esc(T('aiNote'))}</p></div>`,
    quick:`<div class="pl-box" role="tabpanel">${citySel('plCityQ')}
      <div class="pl-row"><label>${esc(T('date'))}<input type="date" id="plDate" value="${today()}"></label><label>${esc(T('start'))}<input type="time" id="plStart" value="09:30"></label>
      <label>${esc(T('len'))}<select id="plLen"><option value="4">${esc(T('half'))}</option><option value="8" selected>${esc(T('full'))}</option>${[2,3,4].map(n=>`<option value="d${n}">${esc(T('days',n))}</option>`).join('')}</select></label></div>
      <div class="pl-row"><label>${esc(T('interest'))}<select id="plInt"><option value="all">${esc(T('all'))}</option><option value="hist">${esc(T('hist'))}</option><option value="museum">${esc(T('mus'))}</option></select></label>
      <label>${esc(T('pace'))}<select id="plPace"><option value="slow">${esc(T('slow'))}</option><option value="normal" selected>${esc(T('normal'))}</option><option value="fast">${esc(T('fast'))}</option></select></label></div>
      <label class="ck"><input type="checkbox" id="plWalk"> ${esc(T('walk'))}</label>
      <button class="pl-go" type="button" id="plQuickGo">${esc(T('quickGo'))}</button><p class="pl-err" id="plQErr" hidden></p><p class="pl-note">${esc(T('planNote'))}</p></div>`,
    get gizli(){const cityName=gid=>{const g=G.findG(gid);return g?G.gName(g):''},km=(a,b)=>G.dist(a.lat,a.lon,b.lat,b.lon)/1000;const it=G.GUIDES().flatMap(g=>G.GP(g)).filter(i=>i.gizli),me=G.S().me;
      const l=it.map(i=>({i,d:me?km(me,i):null})).sort((a,b)=>a.d!=null?a.d-b.d:cityName(a.i.guide).localeCompare(cityName(b.i.guide),'tr'));
      return `<div class="pl-box" role="tabpanel" style="max-width:none"><p style="margin:0">${esc(T('gemLead'))}</p>${l.length?`<div class="pl-cards">${l.map(o=>`<button type="button" class="pl-card" data-id="${esc(o.i.id)}"><b>${esc(G.nameOf(o.i))}</b><span>${esc(cityName(o.i.guide))}${o.d!=null?` · ${Math.round(o.d)} km`:''}</span><span>${esc((G.L2(o.i.note)||'').slice(0,110))}</span></button>`).join('')}</div>`:`<p class="pl-note">${esc(T('gemNone'))}</p>`}<div><button type="button" class="pl-go" id="plSug">${esc(T('sugBtn'))}</button></div><div id="plSugList"></div></div>`},
    today:`<div class="pl-box" role="tabpanel"><p style="margin:0">${esc(T('todayLead'))}</p><button class="pl-go" type="button" id="plToday">${esc(T('todayGo'))}</button><div id="plTodayOut"></div></div>`};
  sec.innerHTML=`<div class="wrap"><div class="sec-h"><div><h2>${esc(T('title'))}</h2><p>${esc(T('sub'))}</p></div></div>
    <div class="pl-tabs" role="tablist">${[['ai','tAi'],['quick','tQuick'],['today','tToday'],['gizli','tGem']].map(([k,l])=>`<button type="button" role="tab" data-pltab="${k}" aria-selected="${tab===k}">${esc(T(l))}</button>`).join('')}</div>
    ${panes[tab]}</div>`;
}
renderSec();
/* ?plan=<şehir>-<gün>: paylaşılabilir hazır plan linki (ör. /?plan=istanbul-3, /?plan=kapadokya-2) */
try{const q=new URLSearchParams(location.search).get('plan');if(q){const m=/^([a-z0-9-]+?)(?:-(\d))?$/.exec(q);
  const u=new URL(location.href);u.searchParams.delete('plan');history.replaceState(history.state,'',u.pathname+u.search+u.hash);
  if(m){tab='quick';store.set('gz-pl-tab','quick');renderSec();const gun=Math.min(4,Math.max(1,+(m[2]||3)));
    const t0=Date.now(),iv=setInterval(()=>{const c=$('#plCityQ');if(c&&[...c.options].some(o=>o.value===m[1])){clearInterval(iv);c.value=m[1];$('#plLen').value=gun===1?'8':'d'+gun;runQuick()}
      else if(Date.now()-t0>8000){clearInterval(iv)}},200)}}}catch{}
/* ---------- gizli cennet önerileri ---------- */
let SUGL=null;
async function loadSug(){const box=$('#plSugList');if(!box)return;
  try{if(!SUGL)SUGL=(await fetch(API+'/oneri').then(r=>r.json())).liste||[];}catch{SUGL=[]}
  if(!SUGL.length||!$('#plSugList'))return;
  $('#plSugList').innerHTML=`<h3 style="margin:16px 0 8px;font-size:20px">${esc(T('sugH'))}</h3><div class="pl-cards">${SUGL.map(o=>`<a class="pl-card" style="text-decoration:none" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query=${o.lat},${o.lon}">${o.fotolu?`<img alt="" loading="lazy" src="${API}/oneri/${o.id}/foto" style="width:100%;height:120px;object-fit:cover;border-radius:10px">`:''}<b>${esc(o.ad)}</b><span>${esc([o.tur,o.yer].filter(Boolean).join(' · '))}</span><span>${esc(o.metin.slice(0,160))}</span><span style="font-size:11.5px">${esc(T('sugBadge'))}${o.oneren?' · '+esc(o.oneren):''}</span></a>`).join('')}</div>`}
const parseLoc=t=>{t=String(t||'');let m=/@(-?\d+\.\d+),(-?\d+\.\d+)/.exec(t)||/[?&](?:q|query|ll|destination)=(-?\d+\.\d+),\s*(-?\d+\.\d+)/.exec(t)||/(-?\d{1,2}[.,]\d+)\s*[,; ]\s*(-?\d{1,2}[.,]\d+)/.exec(t);
  return m?{lat:+m[1].replace(',','.'),lon:+m[2].replace(',','.')}:null};
let sugPhoto='';
function sugForm(){
  sugPhoto='';
  $('#sheetBody').innerHTML=`<div class="sb"><span class="tag" style="background:#2e6b5e">💎</span><h2>${esc(T('sugTitle'))}</h2>
   <form id="sugF" class="pl-box" style="margin-top:12px" novalidate>
    <label>${esc(T('sugName'))}<input name="ad" maxlength="100" required></label>
    <div class="pl-row"><label>${esc(T('sugWhere'))}<input name="yer" maxlength="100"></label><label>${esc(T('sugType'))}<select name="tur">${T('sugTypes').map(x=>`<option>${esc(x)}</option>`).join('')}</select></label></div>
    <label>${esc(T('sugText'))}<textarea name="metin" maxlength="1000" required></textarea></label>
    <label>${esc(T('sugLoc'))}<input name="konum" placeholder="${esc(T('sugLocPh'))}"></label>
    <div><button type="button" class="btn sec" id="sugHere">${esc(T('sugLocBtn'))}</button></div>
    <label>${esc(T('sugPhoto'))}<input type="file" name="foto" accept="image/*"></label>
    <label>${esc(T('sugBy'))}<input name="oneren" maxlength="40"></label>
    <p class="pl-note">${esc(T('sugNote'))}</p><p class="pl-err" id="sugErr" hidden></p>
    <button class="pl-go" type="submit">${esc(T('sugSend'))}</button></form></div>`;
  G.openSheet('oneri');$('#sheet').scrollTop=0;
}
async function shrinkImg(file){const u=URL.createObjectURL(file);try{const img=await new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=u});
  const k=Math.min(1,1280/Math.max(img.naturalWidth,img.naturalHeight)),c=document.createElement('canvas');c.width=Math.round(img.naturalWidth*k);c.height=Math.round(img.naturalHeight*k);
  c.getContext('2d').drawImage(img,0,0,c.width,c.height);for(const q of [.82,.7,.58]){const d=c.toDataURL('image/jpeg',q);if(d.length*.75<650000)return d}return c.toDataURL('image/jpeg',.5)}finally{URL.revokeObjectURL(u)}}
document.addEventListener('click',e=>{
  if(e.target.closest('#plSug'))return sugForm();
  if(e.target.closest('#sugHere')){navigator.geolocation?.getCurrentPosition(p=>{const f=$('#sugF');if(f)f.konum.value=`${p.coords.latitude.toFixed(5)}, ${p.coords.longitude.toFixed(5)}`},()=>G.toast(T('stampNo')),{enableHighAccuracy:true,timeout:15000})}
});
document.addEventListener('change',async e=>{if(e.target.closest('#sugF')&&e.target.name==='foto'&&e.target.files[0]){try{sugPhoto=await shrinkImg(e.target.files[0])}catch{sugPhoto=''}}});
document.addEventListener('submit',async e=>{const f=e.target.closest('#sugF');if(!f)return;e.preventDefault();const err=$('#sugErr');err.hidden=true;
  const loc=parseLoc(f.konum.value);if(!loc){err.textContent=T('sugLocBad');err.hidden=false;return}
  const b=f.querySelector('.pl-go');b.disabled=true;
  try{const r=await fetch(API+'/oneri',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({ad:f.ad.value,yer:f.yer.value,tur:f.tur.value,metin:f.metin.value,lat:loc.lat,lon:loc.lon,oneren:f.oneren.value,foto:sugPhoto||undefined})});
    const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.hata||T('syncErr'));
    f.outerHTML=`<p class="pl-note" style="font-size:16px;color:#2e7d32;font-weight:700;margin-top:14px">${esc(T('sugOk'))}</p>`}
  catch(x){err.textContent=x.message;err.hidden=false;b.disabled=false}});
new MutationObserver(()=>{if($('#plSugList')&&!$('#plSugList').childElementCount)loadSug()}).observe(sec,{childList:true,subtree:false});
loadSug();
G.loadWorld().then(()=>{const v=document.activeElement?.closest?.('#planla');if(!v)renderSec()}).catch(()=>{});
// üst menüye "Planla"
const nav=$('nav.top .wrap');if(nav&&!$('#navPlan')){const a=document.createElement('a');a.className='nl hide-s';a.href='#planla';a.id='navPlan';a.textContent=T('nav');const g=nav.querySelector('a[href="#rehberler"]');g?g.after(a):nav.appendChild(a)}
new MutationObserver(()=>{renderSec();const n=$('#navPlan');if(n)n.textContent=T('nav');renderPass();renderSync()}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});

/* ---------- yer havuzu ---------- */
async function pool(gid,ilgi){
  const g=G.findG(gid);if(!g)return[];
  if(G.isW(g)&&!g.full){try{await G.loadCountry(g)}catch{}}
  let it=G.GP(g).filter(i=>i.cat==='hist'||i.cat==='museum');
  if(ilgi&&ilgi!=='all'){const f=it.filter(i=>i.cat===ilgi);if(f.length>=3)it=f}
  if(!it.length)return[];
  const a=it[0];
  return it.map(i=>({i,d:km(a,i)})).filter(o=>o.d<45).sort((x,y)=>x.d-y.d).map(o=>o.i);
}
const big=i=>/antik kent|ören yeri|ancient city|archaeolog|arkeolojik|kenti$|açık hava müzesi|open-air/i.test([].concat(i.name).join(' '));
function visitMin(i,pace){const b=i.cat==='museum'?{slow:90,normal:70,fast:50}:{slow:60,normal:45,fast:30};return Math.round(b[pace||'normal']*(big(i)?1.6:1))}
function leg(a,b){const k=km(a,b);return k<=2?{mode:'walk',km:k,min:Math.max(3,Math.round(k*1.25/4.5*60)+2)}:{mode:'car',km:k,min:Math.round(10+k*1.25/35*60)}}
function openAt(i,dateStr,min){
  const oh=i.tags?.opening_hours;if(!oh||!window.OH)return true;
  const [y,m,d]=dateStr.split('-').map(Number),dt=new Date(y,m-1,d,Math.floor(min/60),min%60);
  try{const s=OH.state(oh,dt,i.guide&&!/^w-/.test(i.guide)?'Europe/Istanbul':undefined);return s?s.open:true}catch{return true}
}

/* ---------- hızlı plan ---------- */
function quickPlan(items,o){
  const pace=o.pace||'normal',end=o.start+o.hours*60;let t=o.start,cur=null,lunch=o.hours<6,skipped=0;const out=[],left=items.slice();
  const maxLeg=o.walk?2.2:40;
  while(left.length){
    let best=null,bl=null,bi=-1;
    left.forEach((i,k)=>{const l=cur?leg(cur,i):(o.from?leg(o.from,i):{mode:'walk',km:0,min:0});if(cur&&l.km>maxLeg)return;if(!best||l.min<bl.min){best=i;bl=l;bi=k}});
    if(!best)break;left.splice(bi,1);
    if(!lunch&&t+bl.min>=12*60+15){out.push({brk:T('lunch'),t,dur:60});t+=60;lunch=true}
    const arr=t+bl.min,v=visitMin(best,pace);
    if(arr+v>end){if(out.length)break;else continue}
    if(!openAt(best,o.date,arr)){skipped++;continue}
    out.push({i:best,t:arr,dur:v,leg:cur||o.from?bl:null});t=arr+v;cur=best;
  }
  return {stops:out,skipped,end:t};
}

/* ---------- plan görünümü ---------- */
let lastStops=[];
function showPlan({tag,title,meta,stops,skipped,ozet,tips,ai,cokGun}){
  lastStops=stops.filter(s=>s.i).map(s=>s.i);
  const rows=stops.map(s=>{
    const lg=s.leg&&s.leg.min?`<li class="legrow"><span></span><div class="leg">${esc(s.leg.mode==='walk'?T('walkMin',s.leg.min):T('carMin',s.leg.min))} · ${s.leg.km.toFixed(1).replace('.',G.lang()==='tr'?',':'.')} km</div></li>`:'';
    if(s.gun)return `<li class="gunh"><div class="tm"></div><div><b class="nm" style="font-size:17px">${esc(s.gun)}</b>${s.rota?`<div class="sm">🚶 ${esc(T('walkRoute'))}: <a style="color:var(--brand);font-weight:700" href="${esc(s.rota.url)}">${esc(s.rota.ad)}</a> · ${esc(s.rota.alt||'')}</div>`:''}${s.harita?`<div class="sm"><a style="color:var(--brand)" href="${esc(s.harita)}" target="_blank" rel="noopener">${esc(T('dayMap'))}</a></div>`:''}</div></li>`;
    if(s.brk)return `<li class="brk"><div class="tm">${fmtT(s.t)}</div><div><span class="nm">${esc(s.brk)}</span><div class="sm">${esc(T('mins',s.dur))}</div></div></li>`;
    return lg+`<li><div class="tm">${fmtT(s.t)}</div><div><button class="nm" data-id="${esc(s.i.id)}">${esc(G.nameOf(s.i))}</button><div class="sm">${esc(G.kindOf(s.i))} · ${esc(T('mins',s.dur))}</div>${s.why?`<div class="why">${esc(s.why)}</div>`:''}</div></li>`}).join('');
  const pts=lastStops.slice(0,10).map(i=>`${i.lat},${i.lon}`);
  const walk=stops.every(s=>!s.leg||s.leg.mode==='walk');
  const url=!cokGun&&pts.length>1?`https://www.google.com/maps/dir/?api=1&origin=${pts[0]}&destination=${pts[pts.length-1]}${pts.length>2?`&waypoints=${encodeURIComponent(pts.slice(1,-1).join('|'))}`:''}&travelmode=${walk?'walking':'driving'}`:'';
  $('#sheetBody').innerHTML=`<div class="sb"><span class="tag" style="background:var(--brand)">${esc(tag)}</span><h2>${esc(title)}</h2><div class="meta">${esc(meta)}</div>
    ${ozet?`<p>${esc(ozet)}</p>`:''}
    <ol class="tl">${rows}</ol>
    ${skipped?`<p class="note">${esc(T('skipped',skipped))}</p>`:''}
    ${tips&&tips.length?`<h4>${esc(T('tips'))}</h4><ul>${tips.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''}
    <div class="actions" style="margin:12px 0 4px">${url?`<a class="btn" style="display:inline-flex;align-items:center;text-decoration:none" href="${esc(url)}" target="_blank" rel="noopener">${esc(T('route'))}</a>`:''}
    ${cokGun&&lastStops[0]?`<a class="sec gz-hotel" style="display:inline-flex;align-items:center;text-decoration:none" href="${esc(KONAKLAMA_URL(lastStops[0]))}" target="_blank" rel="noopener${ORTAK_ACIK()?' sponsored':''}">🏨 ${esc(T('hotels'))}</a>`:''}
    <button class="sec" type="button" id="plAddAll">${esc(T('addAll'))}</button><button class="sec" type="button" data-close>${esc(T('close'))}</button></div>
    <p class="note">${esc(ai?T('aiNote'):T('planNote'))}</p></div>`;
  G.openSheet('plan');$('#sheet').scrollTop=0;
}
function sheetMsg(html){$('#sheetBody').innerHTML=`<div class="sb">${html}</div>`;G.openSheet('plan')}

const cityName=gid=>{const g=G.findG(gid);return g?G.gName(g):''};
const dateLabel=s=>{try{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString(loc(),{day:'numeric',month:'long',weekday:'long'})}catch{return s}};

async function runQuick(){
  const gid=$('#plCityQ').value,err=$('#plQErr');err.hidden=true;
  if(!gid){err.textContent=T('needCity');err.hidden=false;return}
  store.set('gz-pl-city',gid);
  const it=await pool(gid,$('#plInt').value);
  const lenV=$('#plLen').value;
  if(/^d\d$/.test(lenV))return runDays(gid,it,+lenV[1],err);
  const [hh,mm]=($('#plStart').value||'09:30').split(':').map(Number),o={start:hh*60+(mm||0),hours:+lenV,pace:$('#plPace').value,walk:$('#plWalk').checked,date:$('#plDate').value||today()};
  const p=quickPlan(it,o);
  if(p.stops.filter(s=>s.i).length<2){err.textContent=T('few');err.hidden=false;return}
  showPlan({tag:T('planTag'),title:`${cityName(gid)} · ${o.hours>=6?T('full'):T('half')}`,meta:`${dateLabel(o.date)} · ${fmtT(o.start)}–${fmtT(p.end)}`,stops:p.stops,skipped:p.skipped});
}

/* ---------- çok günlü plan (2–4 gün) ---------- */
let ROTA_L=null;
const rotalar=async()=>{if(!ROTA_L){try{ROTA_L=await fetch('/rota/rotalar.json').then(r=>r.json())}catch{ROTA_L=[]}}return Array.isArray(ROTA_L)?ROTA_L:[]};
const gunEkle=(ds,n)=>{const [y,m,d]=ds.split('-').map(Number),t=new Date(y,m-1,d+n);return `${t.getFullYear()}-${String(t.getMonth()+1).padStart(2,'0')}-${String(t.getDate()).padStart(2,'0')}`};
const haritaLink=st=>{const p=st.map(i=>`${i.lat},${i.lon}`).slice(0,10);if(p.length<2)return '';const walk=true;
  return `https://www.google.com/maps/dir/?api=1&origin=${p[0]}&destination=${p[p.length-1]}${p.length>2?`&waypoints=${encodeURIComponent(p.slice(1,-1).join('|'))}`:''}&travelmode=driving`};
async function runDays(gid,it,n,err){
  const [hh,mm]=($('#plStart').value||'09:30').split(':').map(Number),bas=hh*60+(mm||0),d0=$('#plDate').value||today();
  const pace=$('#plPace').value,walk=$('#plWalk').checked;
  let left=it.slice();const all=[];let skipped=0,gun=0,son=bas;
  const R=(await rotalar());const kul=new Set();
  for(let d=0;d<n&&left.length>=2;d++){
    const o={start:bas,hours:8,pace,walk,date:gunEkle(d0,d)};
    const p=quickPlan(left,o),st=p.stops.filter(x=>x.i);
    if(st.length<2)break;
    const used=new Set(st.map(x=>x.i.id));left=left.filter(i=>!used.has(i.id));skipped+=p.skipped;gun++;son=p.end;
    // günün merkezine en yakın, henüz önerilmemiş yürüyüş rotası (≤6 km)
    const mc={lat:st.reduce((a,x)=>a+x.i.lat,0)/st.length,lon:st.reduce((a,x)=>a+x.i.lon,0)/st.length};
    let rota=null,rb=6;for(const r of R){if(kul.has(r.id)||r.lat==null)continue;const k=km(mc,r);if(k<rb){rb=k;rota=r}}
    if(rota)kul.add(rota.id);
    all.push({gun:T('dayH',d+1,dateLabel(o.date)),rota,harita:haritaLink(st.map(x=>x.i))},...p.stops);
  }
  if(gun<1){err.textContent=T('few');err.hidden=false;return}
  showPlan({tag:T('planTag'),title:`${cityName(gid)} · ${T('days',gun)}`,meta:`${dateLabel(d0)} → ${dateLabel(gunEkle(d0,gun-1))}`,stops:all,skipped,cokGun:true,
    ozet:gun<n?T('daysShort',gun):''});
}

/* ---------- Gezgin AI ---------- */
async function runAi(){
  const gid=$('#plCityA').value,ask=$('#plAsk').value.trim(),err=$('#plAiErr');err.hidden=true;
  if(!gid){err.textContent=T('needCity');err.hidden=false;return}
  if(ask.length<3){err.textContent=T('needText');err.hidden=false;return}
  store.set('gz-pl-city',gid);store.set('gz-pl-ask',ask);
  const it=(await pool(gid,'all')).slice(0,60);
  if(it.length<2){err.textContent=T('few');err.hidden=false;return}
  sheetMsg(`<span class="tag" style="background:var(--brand)">${esc(T('aiTag'))}</span><h2>${esc(cityName(gid))}</h2><div class="spin" style="margin:24px auto"></div><p style="text-align:center">${esc(T('aiWait'))}</p>`);
  const byId=new Map(it.map(i=>[i.id,i]));
  try{
    const c=new AbortController(),tm=setTimeout(()=>c.abort(),60000);
    const r=await fetch(API+'/ai/plan',{method:'POST',headers:{'content-type':'application/json'},signal:c.signal,body:JSON.stringify({
      istek:ask,dil:G.lang()==='tr'?'tr':'en',sehir:cityName(gid),
      yerler:it.map(i=>({id:i.id,ad:G.nameOf(i),tur:G.kindOf(i),not:G.L2(i.note)||'',lat:i.lat,lon:i.lon,saat:i.tags?.opening_hours||''}))})});
    clearTimeout(tm);
    const j=await r.json().catch(()=>({}));
    if(!r.ok||!j.plan)throw new Error(j.hata||T('aiErr'));
    const P=j.plan,days=P.gunler||[];
    // tek görünümde günleri art arda göster; her günün ilk durağında saat yeniden başlar
    const stops=[];
    days.forEach((g,gi)=>{let prev=null;
      const ev=[...(g.duraklar||[]).map(d=>({d,t:toMin(d.saat)})),...(g.molalar||[]).map(m=>({m,t:toMin(m.saat)}))].sort((a,b)=>a.t-b.t);
      if(days.length>1)stops.push({brk:(G.lang()==='tr'?`${gi+1}. gün`:`Day ${gi+1}`),t:ev[0]?.t??540,dur:0});
      ev.forEach(e=>{if(e.m){stops.push({brk:e.m.metin||T('lunch'),t:e.t,dur:60});return}
        const i=byId.get(e.d.id);if(!i)return;stops.push({i,t:e.t,dur:Math.max(15,Math.min(240,+e.d.sure_dk||60)),why:e.d.neden,leg:prev?leg(prev,i):null});prev=i})});
    if(!stops.some(s=>s.i))throw new Error(T('aiErr'));
    showPlan({tag:T('aiTag'),title:P.baslik||cityName(gid),meta:cityName(gid),stops,ozet:P.ozet,tips:(P.ipuclari||[]).slice(0,3),ai:true});
  }catch(e){
    sheetMsg(`<span class="tag" style="background:var(--brand)">${esc(T('aiTag'))}</span><h2>${esc(cityName(gid))}</h2><p>${esc(e.name==='AbortError'?T('aiErr'):(e.message||T('aiErr')))}</p>
      <div class="actions"><button type="button" id="plFallback">${esc(T('tryQuick'))}</button><button class="sec" type="button" data-close>${esc(T('close'))}</button></div>`);
    $('#plFallback')?.addEventListener('click',async()=>{const p=quickPlan(await pool(gid,'all'),{start:570,hours:8,pace:'normal',date:today()});
      showPlan({tag:T('planTag'),title:`${cityName(gid)} · ${T('full')}`,meta:`${dateLabel(today())} · 09:30–${fmtT(p.end)}`,stops:p.stops,skipped:p.skipped})});
  }
}
const toMin=s=>{const m=/(\d{1,2})[:.](\d{2})/.exec(s||'');return m?+m[1]*60+ +m[2]:NaN};

/* ---------- Bugün nereye gitsem? ---------- */
async function runToday(){
  const out=$('#plTodayOut');out.innerHTML=`<p class="pl-note">${esc(T('locating'))}</p>`;
  const me=await new Promise(res=>{if(G.S().me)return res(G.S().me);if(!navigator.geolocation)return res(null);
    navigator.geolocation.getCurrentPosition(p=>res({lat:p.coords.latitude,lon:p.coords.longitude}),()=>res(null),{timeout:15000,maximumAge:300000})});
  if(!me){out.innerHTML=`<p class="pl-err">${esc(T('locDenied'))}</p>`;return}
  let wet=false;
  try{const d=await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${me.lat.toFixed(3)}&longitude=${me.lon.toFixed(3)}&current=weather_code,precipitation&hourly=precipitation_probability&forecast_hours=4`).then(r=>r.json());
    const c=d.current||{},pp=Math.max(0,...(d.hourly?.precipitation_probability||[]).filter(Number.isFinite));wet=+c.weather_code>=51||c.precipitation>0.1||pp>=60}catch{}
  const all=G.GUIDES().flatMap(g=>G.GP(g)).concat(G.WORLD().filter(g=>g.full).flatMap(g=>G.GP(g))).filter(i=>i.cat==='hist'||i.cat==='museum');
  const vis=G.VIS();
  const near=all.map(i=>({i,d:km(me,i)})).filter(o=>o.d<60)
    .map(o=>({...o,s:o.d+(vis.has(o.i.id)?25:0)-(wet&&o.i.cat==='museum'?6:0)+(wet&&o.i.cat==='hist'&&!/müze|museum|cami|mosque|kilise|church|saray|palace/i.test(G.nameOf(o.i))?8:0)}))
    .sort((a,b)=>a.s-b.s).slice(0,6);
  if(!near.length){out.innerHTML=`<p>${esc(T('noNear'))}</p><button class="pl-go" type="button" id="plExplore">${esc(T('exploreNear'))}</button>`;
    $('#plExplore').onclick=()=>document.getElementById('heroLoc')?.click();return}
  const f=d=>d<1?`${Math.round(d*1000)} m`:`${d.toFixed(1).replace('.',G.lang()==='tr'?',':'.')} km`;
  out.innerHTML=`<p class="pl-note">${esc(wet?T('rainy'):T('sunny'))}</p><div class="pl-cards">${near.map(o=>`<button type="button" class="pl-card" data-id="${esc(o.i.id)}"><b>${esc(G.nameOf(o.i))}</b><span>${esc(G.kindOf(o.i))} · ${f(o.d)}</span></button>`).join('')}</div>
    <button class="pl-go" type="button" id="plTodayPlan">${esc(T('planThese'))}</button>`;
  $('#plTodayPlan').onclick=()=>{const n=new Date(),st=Math.max(n.getHours()*60+n.getMinutes()+15,9*60);
    const p=quickPlan(near.map(o=>o.i),{start:Math.ceil(st/15)*15,hours:4,pace:'normal',date:today(),from:me});
    showPlan({tag:T('planTag'),title:T('tToday'),meta:`${dateLabel(today())} · ${fmtT(p.stops[0]?.t??st)}–${fmtT(p.end)}`,stops:p.stops,skipped:p.skipped})};
}

/* ---------- olaylar ---------- */
sec.addEventListener('click',e=>{
  const tb=e.target.closest('[data-pltab]');if(tb){tab=tb.dataset.pltab;store.set('gz-pl-tab',tab);renderSec();sec.querySelector(`[data-pltab="${tab}"]`)?.focus();return}
  const ex=e.target.closest('[data-ex]');if(ex){const a=$('#plAsk');a.value=ex.dataset.ex;a.focus();return}
  if(e.target.closest('#plAiGo'))return runAi();
  if(e.target.closest('#plQuickGo'))return runQuick();
  if(e.target.closest('#plToday'))return runToday();
  const c=e.target.closest('.pl-card[data-id]');if(c)G.openItem(c.dataset.id);
});
sec.addEventListener('change',e=>{if(e.target.classList.contains('pl-city')){store.set('gz-pl-city',e.target.value);$$('.pl-city').forEach(s=>{if(s!==e.target)s.value=e.target.value})}});
document.addEventListener('click',e=>{
  if(e.target.closest('#plAddAll')){let n=0;const F=G.FAVS().slice();for(const i of lastStops)if(!F.some(f=>f.id===i.id)){F.push(G.slim(i));n++}G.setFavs(F);G.refreshViews();G.toast(T('added',n));return}
  const b=e.target.closest('.tl .nm[data-id]');if(b)G.openItem(b.dataset.id);
});

/* ---------- Gezgin pasaportu ---------- */
let passBox=null;
function passStats(){
  G.GUIDES().forEach(g=>G.GP(g));
  const ids=[...G.VIS()],cities=new Set(),countries=new Set();let mus=0;
  for(const id of ids){
    const m=/^g-(w-[a-z]{2}|[a-z0-9-]+?)-(?:Q\d+|\d+)$/.exec(id),i=G.REG.get(id)||G.FAVS().find(f=>f.id===id);
    if(m){if(m[1].startsWith('w-'))countries.add(m[1]);else cities.add(m[1])}
    else if(i?.guide){if(/^w-/.test(i.guide))countries.add(i.guide);else cities.add(i.guide)}
    if(i?.cat==='museum')mus++;
  }
  let st=0;try{st=Object.keys(JSON.parse(store.get('gz-damga','{}'))||{}).length}catch{}
  return {p:ids.length,c:cities.size,w:countries.size,m:mus,s:st};
}
function renderPass(){
  const host=$('#listem .wrap');if(!host)return;
  if(!passBox){passBox=document.createElement('div');passBox.id='gzPass';const fb=$('#favBox');host.insertBefore(passBox,fb)}
  const s=passStats(),val={p:s.p,m:s.m,c:s.c,w:s.w,s:s.s};
  passBox.innerHTML=`<div class="pp"><div><h3>${esc(T('pass'))}</h3><p class="pl-note">${esc(s.p?T('passSub'):T('passEmpty'))}</p></div>
    <div class="st"><div><b>${s.p}</b><span>${esc(T('pPlaces'))}</span></div><div><b>${s.c}</b><span>${esc(T('pCities'))}</span></div><div><b>${s.w}</b><span>${esc(T('pCountries'))}</span></div><div><b>${s.m}</b><span>${esc(T('pMus'))}</span></div><div><b>${s.s}</b><span>${esc(T('pStamps'))}</span></div></div>
    <div class="bdg">${T('badges').map(([k,n,d,need,typ])=>{const v=val[typ],on=v>=need;return `<div class="bd${on?' on':''}" title="${esc(d)}"><b>${on?'★ ':''}${esc(n)}</b>${esc(d)}<i><s style="width:${Math.min(100,Math.round(v/need*100))}%"></s></i></div>`}).join('')}</div>
    ${s.p?`<div><button type="button" class="btn sec" id="gzPassShare">${esc(T('passShare'))}</button></div>`:''}</div>`;
}
document.addEventListener('click',async e=>{if(!e.target.closest('#gzPassShare'))return;const s=passStats(),txt=T('passTxt',s.p,s.c,s.w,s.m);
  try{if(navigator.share){await navigator.share({text:txt});return}}catch{}
  try{await navigator.clipboard.writeText(txt);G.toast(T('copied'))}catch{}});

/* ---------- cihazlar arası eşitleme ---------- */
let syncBox=null,pushT=null,lastSent='';
const SK='gz-sync';
const snapshot=()=>JSON.stringify({favs:G.FAVS(),vis:[...G.VIS()]});
function renderSync(){
  const host=$('#listem .wrap');if(!host)return;
  if(!syncBox){syncBox=document.createElement('details');syncBox.className='sy';syncBox.id='gzSync';const fb=$('#favBox');host.insertBefore(syncBox,fb)}
  const code=store.get(SK,''),open=syncBox.open;
  syncBox.innerHTML=`<summary>${esc(T('sync'))}${code?` · ${esc(code)}`:''}</summary><p class="pl-note">${esc(T('syncLead'))}</p>
    ${code?`<div class="code">${esc(code)}</div><p class="pl-note">${esc(T('syncAuto'))}</p><div class="row"><button type="button" class="btn sec" id="gzSyncOff">${esc(T('syncOff'))}</button></div>`
      :`<div class="row"><button type="button" class="btn" id="gzSyncMake">${esc(T('syncMake'))}</button></div>`}
    <label class="pl-note" for="gzSyncIn">${esc(T('syncEnter'))}</label><div class="row"><input id="gzSyncIn" maxlength="8" autocomplete="off" spellcheck="false" placeholder="${esc(G.lang()==='tr'?'8 haneli kod':'8-character code')}"><button type="button" class="btn sec" id="gzSyncGet">${esc(T('syncGet'))}</button></div>`;
  syncBox.open=open;
}
async function push(){const code=store.get(SK,'');const snap=snapshot();if(snap===lastSent&&code)return code;
  const r=await fetch(API+'/esitle',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({kod:code||undefined,veri:JSON.parse(snap)})});
  const j=await r.json();if(!r.ok||!j.kod)throw new Error(j.hata||'');lastSent=snap;if(!code){store.set(SK,j.kod);renderSync()}return j.kod}
function merge(v){
  if(!v)return;const F=G.FAVS().slice();for(const f of v.favs||[])if(f&&f.id&&!F.some(x=>x.id===f.id))F.push(f);
  const V=new Set(G.VIS());for(const id of v.vis||[])V.add(id);G.setFavs(F);G.setVis(V);G.refreshViews();
}
async function pull(code){const r=await fetch(`${API}/esitle/${encodeURIComponent(code)}`);const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(r.status===404?T('syncBad'):T('syncErr'));merge(j.veri)}
document.addEventListener('click',async e=>{
  if(e.target.closest('#gzSyncMake')){try{await push();G.toast(T('syncOk'))}catch{G.toast(T('syncErr'))}return}
  if(e.target.closest('#gzSyncOff')){store.set(SK,'');lastSent='';renderSync();return}
  if(e.target.closest('#gzSyncGet')){const c=($('#gzSyncIn').value||'').toUpperCase().replace(/[^A-Z0-9]/g,'');if(c.length!==8){G.toast(T('syncBad'));return}
    try{await pull(c);store.set(SK,c);lastSent='';await push();renderSync();G.toast(T('syncOk'))}catch(err){G.toast(err.message||T('syncErr'))}}
});
const fb=$('#favBox');
if(fb)new MutationObserver(()=>{renderPass();if(store.get(SK,'')){clearTimeout(pushT);pushT=setTimeout(()=>push().catch(()=>{}),2500)}}).observe(fb,{childList:true});
renderPass();renderSync();
if(store.get(SK,''))pull(store.get(SK,'')).then(()=>{lastSent=snapshot()}).catch(()=>{});

/* ---------- pasaport damgası (konumla doğrulanır) ---------- */
document.addEventListener('click',e=>{const b=e.target.closest('[data-stamp]');if(!b)return;const id=b.dataset.stamp,i=G.REG.get(id);if(!i)return;
  if(!navigator.geolocation)return G.toast(T('stampNo'));b.disabled=true;
  navigator.geolocation.getCurrentPosition(p=>{b.disabled=false;const d=G.dist(p.coords.latitude,p.coords.longitude,i.lat,i.lon),lim=big(i)?1500:600;
    if(d>lim+Math.min(p.coords.accuracy||0,300))return G.toast(T('stampFar',Math.max(1,Math.round(d/1000))));
    let D={};try{D=JSON.parse(store.get('gz-damga','{}'))||{}}catch{}D[id]=Date.now();store.set('gz-damga',JSON.stringify(D));
    const V=new Set(G.VIS());if(!V.has(id)){V.add(id);G.setVis(V)}G.refreshViews();b.className='ok gz-stamp';b.textContent=T('stampHave');G.toast(T('stampOk'));renderPass();
    const gp=document.querySelector('#sheetBody .gzp');if(gp&&gp.dataset.yer===id&&gp.dataset.mine)fetch(API+'/puan',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({yer:id,yildiz:+gp.dataset.mine,ziyaret:true})}).then(r=>r.json()).then(j=>gp._draw(j)).catch(()=>{})},
   ()=>{b.disabled=false;G.toast(T('stampNo'))},{enableHighAccuracy:true,timeout:20000,maximumAge:60000})});
/* ---------- puanlama (yer kartı) ---------- */
const num=v=>String(v).replace('.',G.lang()==='tr'?',':'.');
const damgali=id=>{try{return !!(JSON.parse(store.get('gz-damga','{}'))||{})[id]}catch{return false}};
const sheet=$('#sheet');
async function addRating(){
  const cur=sheet.dataset.cur||'';if(!cur.startsWith('item:'))return;
  const id=cur.slice(5),i=G.REG.get(id);if(!i||i.cat==='event'||$('#sheetBody .gzp'))return;
  const anchor=$('#sheetBody .sb .meta');if(!anchor)return;
  const box=document.createElement('div');box.className='gzp';box.dataset.yer=id;box._draw=o=>draw(o);
  const draw=(o)=>{const mine=o?.benim||0;box.innerHTML=`<div class="stars" role="group" aria-label="${esc(T('rate'))}">${[1,2,3,4,5].map(n=>`<button type="button" data-star="${n}" class="${n<=(mine||Math.round(o?.ort||0))?'on':''}" aria-label="${esc(T('star',n))}" aria-pressed="${n===mine}">★</button>`).join('')}</div>
    <span>${o&&o.n?esc(T('rateN',num(o.ort),o.n)):esc(T('rateNone'))}${mine?' · '+esc(T('rateMine',mine)):''}</span>${o&&o.zn?`<span class="gzv" title="${esc(T('rateVT'))}">${esc(T('rateV',num(o.zort),o.zn))}</span>`:''}`;box.dataset.mine=mine||''};
  draw(null);anchor.after(box);
  const act=$('#sheetBody .actions');
  if((i.cat==='hist'||i.cat==='museum')&&act&&!act.querySelector('.gz-stamp')){const D=(()=>{try{return JSON.parse(store.get('gz-damga','{}'))||{}}catch{return {}}})();
    const sb=document.createElement('button');sb.type='button';sb.className=(D[id]?'ok':'sec')+' gz-stamp';sb.dataset.stamp=id;sb.textContent=D[id]?T('stampHave'):T('stamp');act.prepend(sb)}
  if(i.gizli&&!$('#sheetBody .gz-gem')){const t=document.createElement('span');t.className='tag gz-gem';t.style.cssText='background:#2e6b5e;margin-inline-start:6px';t.textContent=T('gemTag');($('#sheetBody .sb .tag')||anchor).after(t)}
  // Ortaklık düğmeleri: otel (KONAKLAMA_URL) ve Klook bilet/tur. Not yalnızca bir ortaklık bağlantısı gösterildiğinde çıkar.
  const tikla=ad=>{try{navigator.sendBeacon(API+'/tikla',new Blob([JSON.stringify({ad})],{type:'text/plain'}))}catch{}};
  if(act&&!act.querySelector('.gz-hotel')){let ortak=false;
    const kq=klookSorgu(i);
    if(kq){const k=document.createElement('a');k.className='sec gz-klook';k.target='_blank';k.rel='noopener sponsored';
      k.href=klookURL(kq);k.textContent=T('tickets');act.appendChild(k);k.addEventListener('click',()=>tikla('klook'));ortak=true}
    for(const[ad,url] of ekOrtak(i)){const e=document.createElement('a');e.className='sec gz-'+ad;e.target='_blank';e.rel='noopener sponsored';
      e.href=url;e.textContent=T(ad);act.appendChild(e);e.addEventListener('click',()=>tikla(ad));ortak=true}
    const a=document.createElement('a');a.className='sec gz-hotel';a.target='_blank';a.rel='noopener'+(ORTAK_ACIK()?' sponsored':'');
    a.href=KONAKLAMA_URL(i);a.textContent=T('hotels');act.appendChild(a);
    a.addEventListener('click',()=>tikla(ORTAK_ACIK()?'otel-ortak':'otel'));if(ORTAK_ACIK())ortak=true;
    if(ortak&&!$('#sheetBody .gz-hnote')){const n=document.createElement('p');n.className='gz-hnote';n.textContent=T('hotelNote');act.appendChild(n)}}
  try{const r=await fetch(`${API}/puan?yer=${encodeURIComponent(id)}`);const j=await r.json();if(box.isConnected)draw(j[id]||null)}catch{}
}
new MutationObserver(()=>addRating()).observe($('#sheetBody'),{childList:true});
document.addEventListener('click',async e=>{const b=e.target.closest('.gzp [data-star]');if(!b)return;const box=b.closest('.gzp'),y=+b.dataset.star;
  try{const r=await fetch(API+'/puan',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({yer:box.dataset.yer,yildiz:y,ziyaret:damgali(box.dataset.yer)})});const j=await r.json();
    if(r.ok){box._draw(j);G.toast(T('rateThanks'))}}catch{G.toast(T('syncErr'))}});
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
