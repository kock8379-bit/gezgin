/* Gezgin – şehir rehberleri için Wikimedia Commons kapak fotoğrafları.
   Her şehir için bir simge yapının Vikipedi maddesi verilir; maddenin ana görseli
   Commons'tan, yazar ve lisans bilgisiyle birlikte alınır. Yalnızca Commons'ta
   bulunan ve özgür lisanslı (NonFree olmayan) dosyalar kullanılır. */
(function(){
// şehir id → [İngilizce Vikipedi maddesi, TR ad, EN ad]; ilk uygun olan kullanılır
const SPOTS={
 istanbul:[['Hagia Sophia','Ayasofya','Hagia Sophia'],['Istanbul','İstanbul','Istanbul']],
 kapadokya:[['Göreme','Göreme','Göreme'],['Cappadocia','Kapadokya','Cappadocia']],
 efes:[['Library of Celsus','Celsus Kütüphanesi','Library of Celsus'],['Ephesus','Efes','Ephesus']],
 ankara:[['Anıtkabir','Anıtkabir','Anıtkabir'],['Ankara Castle','Ankara Kalesi','Ankara Castle']],
 mardin:[['Mardin','Mardin','Mardin'],['Zinciriye Medrese','Zinciriye Medresesi','Zinciriye Medrese']],
 safranbolu:[['Safranbolu','Safranbolu','Safranbolu']],
 bursa:[['Green Mosque, Bursa','Yeşil Cami','Green Mosque'],['Bursa','Bursa','Bursa']],
 konya:[['Mevlana Museum','Mevlana Müzesi','Mevlana Museum'],['Konya','Konya','Konya']],
 trabzon:[['Sumela Monastery','Sümela Manastırı','Sumela Monastery'],['Trabzon','Trabzon','Trabzon']],
 antalya:[['Kaleiçi','Kaleiçi','Kaleiçi'],['Antalya','Antalya','Antalya']],
 edirne:[['Selimiye Mosque','Selimiye Camii','Selimiye Mosque'],['Edirne','Edirne','Edirne']],
 gaziantep:[['Zeugma Mosaic Museum','Zeugma Mozaik Müzesi','Zeugma Mosaic Museum'],['Gaziantep','Gaziantep','Gaziantep']],
 sanliurfa:[['Göbekli Tepe','Göbeklitepe','Göbekli Tepe'],['Şanlıurfa','Şanlıurfa','Şanlıurfa']],
 canakkale:[['Troy','Troya','Troy'],['Çanakkale','Çanakkale','Çanakkale']],
 pamukkale:[['Pamukkale','Pamukkale travertenleri','Pamukkale travertines'],['Hierapolis','Hierapolis','Hierapolis']],
 van:[['Akdamar Island','Akdamar Adası','Akdamar Island'],['Van Fortress','Van Kalesi','Van Fortress']],
 bodrum:[['Bodrum Castle','Bodrum Kalesi','Bodrum Castle'],['Bodrum','Bodrum','Bodrum']],
 adana:[["Taşköprü (Adana)","Taşköprü","Taşköprü (Adana)"],["Adana Province","Adana","Adana"]],
 adiyaman:[["Mount Nemrut","Nemrut Dağı","Mount Nemrut"],["Adıyaman Province","Adıyaman","Adıyaman"]],
 afyon:[["Afyonkarahisar Castle","Afyonkarahisar Kalesi","Afyonkarahisar Castle"],["Afyonkarahisar Province","Afyonkarahisar","Afyonkarahisar"]],
 agri:[["Ishak Pasha Palace","İshak Paşa Sarayı","Ishak Pasha Palace"],["Ağrı Province","Ağrı","Ağrı"]],
 amasya:[["Tombs of the Pontic Kings","Kral Kaya Mezarları","Tombs of the Pontic Kings"],["Amasya Province","Amasya","Amasya"]],
 artvin:[["Ishan Monastery","İşhan Manastırı","Ishan Monastery"],["Artvin Province","Artvin","Artvin"]],
 aydin:[["Aphrodisias","Afrodisias","Aphrodisias"],["Aydın Province","Aydın","Aydın"]],
 balikesir:[["Taxiarchis Church (Cunda)","Taksiyarhis Anıt Müzesi","Taxiarchis Church (Cunda)"],["Balıkesir Province","Balıkesir","Balıkesir"]],
 bilecik:[["Tomb of Ertuğrul","Ertuğrul Gazi Türbesi","Tomb of Ertuğrul"],["Bilecik Province","Bilecik","Bilecik"]],
 bingol:[["Bingöl Museum","Bingöl Müzesi","Bingöl Museum"],["Bingöl Province","Bingöl","Bingöl"]],
 bitlis:[["Ahlat Seljuk Cemetery","Ahlat Selçuklu Meydan Mezarlığı","Ahlat Seljuk Cemetery"],["Bitlis Province","Bitlis","Bitlis"]],
 bolu:[["Mudurnu","Mudurnu","Mudurnu"],["Bolu Province","Bolu","Bolu"]],
 burdur:[["Sagalassos","Sagalassos","Sagalassos"],["Burdur Province","Burdur","Burdur"]],
 cankiri:[["Çankırı Salt Cave","Çankırı Tuz Mağarası","Çankırı Salt Cave"],["Çankırı Province","Çankırı","Çankırı"]],
 corum:[["Hattusa","Hattuşa","Hattusa"],["Çorum Province","Çorum","Çorum"]],
 diyarbakir:[["Walls of Diyarbakır","Diyarbakır Surları","Walls of Diyarbakır"],["Diyarbakır Province","Diyarbakır","Diyarbakır"]],
 elazig:[["Harput Castle","Harput Kalesi","Harput Castle"],["Elazığ Province","Elazığ","Elazığ"]],
 erzincan:[["Altıntepe","Altıntepe","Altıntepe"],["Erzincan Province","Erzincan","Erzincan"]],
 erzurum:[["Double Minaret Madrasa (Erzurum)","Çifte Minareli Medrese (Erzurum)","Double Minaret Madrasa (Erzurum)"],["Erzurum Province","Erzurum","Erzurum"]],
 eskisehir:[["Odunpazarı","Odunpazarı","Odunpazarı"],["Eskişehir Province","Eskişehir","Eskişehir"]],
 giresun:[["Giresun Castle","Giresun Kalesi","Giresun Castle"],["Giresun Province","Giresun","Giresun"]],
 gumushane:[["Santa ruins","Santa Harabeleri","Santa ruins"],["Gümüşhane Province","Gümüşhane","Gümüşhane"]],
 hakkari:[["Meydan Madrasa","Meydan Medresesi","Meydan Madrasa"],["Hakkari Province","Hakkari","Hakkari"]],
 hatay:[["Hatay Archaeology Museum","Hatay Arkeoloji Müzesi","Hatay Archaeology Museum"],["Hatay Province","Hatay","Hatay"]],
 isparta:[["Antioch of Pisidia","Pisidia Antiokheia","Antioch of Pisidia"],["Isparta Province","Isparta","Isparta"]],
 mersin:[["Maiden’s Castle","Kızkalesi","Maiden’s Castle"],["Mersin Province","Mersin","Mersin"]],
 kars:[["Ani","Ani Örenyeri","Ani"],["Kars Province","Kars","Kars"]],
 kastamonu:[["Kastamonu Castle","Kastamonu Kalesi","Kastamonu Castle"],["Kastamonu Province","Kastamonu","Kastamonu"]],
 kayseri:[["Kayseri Castle","Kayseri Kalesi","Kayseri Castle"],["Kayseri Province","Kayseri","Kayseri"]],
 kirklareli:[["Hızırbey Complex","Hızırbey Külliyesi","Hızırbey Complex"],["Kırklareli Province","Kırklareli","Kırklareli"]],
 kirsehir:[["Cacabey Madrasa","Cacabey Medresesi","Cacabey Madrasa"],["Kırşehir Province","Kırşehir","Kırşehir"]],
 kocaeli:[["İzmit Clock Tower","İzmit Saat Kulesi","İzmit Clock Tower"],["Kocaeli Province","Kocaeli","Kocaeli"]],
 kutahya:[["Aizanoi","Aizanoi","Aizanoi"],["Kütahya Province","Kütahya","Kütahya"]],
 malatya:[["Arslantepe","Arslantepe","Arslantepe"],["Malatya Province","Malatya","Malatya"]],
 manisa:[["Sardis","Sardes","Sardis"],["Manisa Province","Manisa","Manisa"]],
 kmaras:[["Kahramanmaraş Castle","Kahramanmaraş Kalesi","Kahramanmaraş Castle"],["Kahramanmaraş Province","Kahramanmaraş","Kahramanmaraş"]],
 nigde:[["Gümüşler Monastery","Gümüşler Manastırı","Gümüşler Monastery"],["Niğde Province","Niğde","Niğde"]],
 ordu:[["Paşaoğlu Mansion","Paşaoğlu Konağı","Paşaoğlu Mansion"],["Ordu Province","Ordu","Ordu"]],
 rize:[["Zil Castle","Zilkale","Zil Castle"],["Rize Province","Rize","Rize"]],
 sakarya:[["Sangarius Bridge","Justinianus Köprüsü","Sangarius Bridge"],["Sakarya Province","Sakarya","Sakarya"]],
 samsun:[["Bandırma Ship Museum","Bandırma Gemi Müzesi","Bandırma Ship Museum"],["Samsun Province","Samsun","Samsun"]],
 siirt:[["Great Mosque of Siirt","Siirt Ulu Camii","Great Mosque of Siirt"],["Siirt Province","Siirt","Siirt"]],
 sinop:[["Sinop Fortress Prison","Sinop Tarihi Cezaevi","Sinop Fortress Prison"],["Sinop Province","Sinop","Sinop"]],
 sivas:[["Double Minaret Madrasa (Sivas)","Çifte Minareli Medrese (Sivas)","Double Minaret Madrasa (Sivas)"],["Sivas Province","Sivas","Sivas"]],
 tekirdag:[["Rákóczi Museum","Rakoczi Müzesi","Rákóczi Museum"],["Tekirdağ Province","Tekirdağ","Tekirdağ"]],
 tokat:[["Gök Madrasa (Tokat)","Gök Medrese (Tokat)","Gök Madrasa (Tokat)"],["Tokat Province","Tokat","Tokat"]],
 tunceli:[["Pertek Castle","Pertek Kalesi","Pertek Castle"],["Tunceli Province","Tunceli","Tunceli"]],
 usak:[["Uşak Archaeology Museum","Uşak Arkeoloji Müzesi","Uşak Archaeology Museum"],["Uşak Province","Uşak","Uşak"]],
 yozgat:[["Kerkenes","Kerkenes","Kerkenes"],["Yozgat Province","Yozgat","Yozgat"]],
 zonguldak:[["Tios","Tios Antik Kenti","Tios"],["Zonguldak Province","Zonguldak","Zonguldak"]],
 aksaray:[["Ihlara Valley","Ihlara Vadisi","Ihlara Valley"],["Aksaray Province","Aksaray","Aksaray"]],
 bayburt:[["Bayburt Castle","Bayburt Kalesi","Bayburt Castle"],["Bayburt Province","Bayburt","Bayburt"]],
 karaman:[["Karaman Castle","Karaman Kalesi","Karaman Castle"],["Karaman Province","Karaman","Karaman"]],
 kirikkale:[["Çeşnigir Bridge","Çeşnigir Köprüsü","Çeşnigir Bridge"],["Kırıkkale Province","Kırıkkale","Kırıkkale"]],
 batman:[["Hasankeyf","Hasankeyf","Hasankeyf"],["Batman Province","Batman","Batman"]],
 sirnak:[["Red Madrasa","Kırmızı Medrese","Red Madrasa"],["Şırnak Province","Şırnak","Şırnak"]],
 bartin:[["Amasra Castle","Amasra Kalesi","Amasra Castle"],["Bartın Province","Bartın","Bartın"]],
 ardahan:[["Ardahan Castle","Ardahan Kalesi","Ardahan Castle"],["Ardahan Province","Ardahan","Ardahan"]],
 igdir:[["Iğdır Genocide Memorial and Museum","Iğdır Soykırım Anıtı ve Müzesi","Iğdır Genocide Memorial and Museum"],["Iğdır Province","Iğdır","Iğdır"]],
 yalova:[["Atatürk Mansion (Termal)","Termal Atatürk Köşkü","Atatürk Mansion (Termal)"],["Yalova Province","Yalova","Yalova"]],
 kilis:[["Ravanda Castle","Ravanda Kalesi","Ravanda Castle"],["Kilis Province","Kilis","Kilis"]],
 osmaniye:[["Karatepe","Karatepe-Aslantaş","Karatepe"],["Osmaniye Province","Osmaniye","Osmaniye"]],
 duzce:[["Prusias ad Hypium","Prusias ad Hypium","Prusias ad Hypium"],["Düzce Province","Düzce","Düzce"]],
 mus:[["Malazgirt Castle","Malazgirt Kalesi","Malazgirt Castle"],["Muş Province","Muş","Muş"]]
};
const KEY='gezgin-covers-v2',TTL=7*864e5,W=640;
const LBL={tr:{photo:'Fotoğraf',src:'Wikimedia Commons'},en:{photo:'Photo',src:'Wikimedia Commons'}};
let DATA={};
try{const c=JSON.parse(localStorage.getItem(KEY)||'null');if(c&&Date.now()-c.t<TTL)DATA=c.d||{}}catch{}

const api1=(host,params)=>fetch(`https://${host}/w/api.php?`+new URLSearchParams({action:'query',format:'json',formatversion:'2',origin:'*',...params}))
  .then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
// 50'den fazla başlığı parçalara bölüp sonuçları birleştir
async function api(host,params){
  const all=params.titles.split('|'),q={normalized:[],redirects:[],pages:[]};
  for(let i=0;i<all.length;i+=50){
    const r=await api1(host,{...params,titles:all.slice(i,i+50).join('|')}),x=r.query||{};
    q.normalized.push(...(x.normalized||[]));q.redirects.push(...(x.redirects||[]));q.pages.push(...(x.pages||[]));
  }
  return {query:q};
}
// HTML'li yazar alanını düz metne çevir
const plain=h=>{if(!h)return'';const d=document.createElement('div');d.innerHTML=String(h);return d.textContent.replace(/\s+/g,' ').trim()};
const clip=(s,n)=>s.length>n?s.slice(0,n-1).trimEnd()+'…':s;

async function load(){
  if(Object.keys(DATA).length)return DATA;
  const titles=[...new Set(Object.values(SPOTS).flat().map(s=>s[0]))];
  // 1) maddelerin ana görsel dosya adları (Vikipedi)
  const p=await api('en.wikipedia.org',{prop:'pageimages',piprop:'name',redirects:'1',titles:titles.join('|')});
  const q=p.query||{},alias={};
  (q.normalized||[]).forEach(n=>alias[n.from]=n.to);
  (q.redirects||[]).forEach(n=>alias[n.from]=n.to);
  const res=t=>{let x=t,k=0;while(alias[x]&&k++<3)x=alias[x];return x};
  const fileOf={};(q.pages||[]).forEach(pg=>{if(pg.pageimage)fileOf[pg.title]=pg.pageimage.replace(/_/g,' ')});
  const files=[...new Set(titles.map(t=>fileOf[res(t)]).filter(Boolean))];
  if(!files.length)return DATA;
  // 2) dosyaların Commons bilgileri: küçük görsel, yazar, lisans
  const c=await api('commons.wikimedia.org',{prop:'imageinfo',iiprop:'url|extmetadata',iiurlwidth:String(W),
    iiextmetadatafilter:'Artist|Credit|LicenseShortName|LicenseUrl|NonFree',titles:files.map(f=>'File:'+f).join('|')});
  const cq=c.query||{},calias={};(cq.normalized||[]).forEach(n=>calias[n.from]=n.to);
  const info={};(cq.pages||[]).forEach(pg=>{
    const ii=pg.imageinfo?.[0];if(pg.missing||!ii||!ii.thumburl)return;   // Commons'ta yoksa (yerel/adil kullanım) atla
    const m=ii.extmetadata||{},v=k=>m[k]?.value;
    const nonFree=String(v('NonFree')||'').toLowerCase()==='true';
    const lic=plain(v('LicenseShortName'));
    if(nonFree||!lic)return;
    info[pg.title]={src:ii.thumburl,page:ii.descriptionurl,author:clip(plain(v('Artist'))||plain(v('Credit'))||'',80),lic,licUrl:v('LicenseUrl')||''};
  });
  const out={};
  for(const [id,list] of Object.entries(SPOTS)){
    for(const [title,tr,en] of list){
      const f=fileOf[res(title)];if(!f)continue;
      const ft='File:'+f,hit=info[calias[ft]||ft]||info[ft];
      if(hit){out[id]={...hit,label:[tr,en]};break}
    }
  }
  DATA=out;
  try{if(Object.keys(out).length)localStorage.setItem(KEY,JSON.stringify({t:Date.now(),d:out}))}catch{}
  return DATA;
}

// Genel fotoğraf getirici: Vikipedi (en) madde başlıkları → Commons görseli + yazar + lisans.
// Sonuç { başlık: {src,page,author,lic,licUrl} } olarak 7 gün saklanır.
const PKEY='gezgin-photos-v1';let PH={};
try{const c=JSON.parse(localStorage.getItem(PKEY)||'null');if(c&&Date.now()-c.t<TTL)PH=c.d||{}}catch{}
async function photos(titles,width){
  const need=titles.filter(t=>!(t in PH));if(!need.length)return PH;
  const p=await api('en.wikipedia.org',{prop:'pageimages',piprop:'name',redirects:'1',titles:need.join('|')});
  const q=p.query||{},alias={};(q.normalized||[]).forEach(n=>alias[n.from]=n.to);(q.redirects||[]).forEach(n=>alias[n.from]=n.to);
  const res=t=>{let x=t,k=0;while(alias[x]&&k++<3)x=alias[x];return x};
  const fileOf={};(q.pages||[]).forEach(pg=>{if(pg.pageimage)fileOf[pg.title]=pg.pageimage.replace(/_/g,' ')});
  const files=[...new Set(need.map(t=>fileOf[res(t)]).filter(Boolean))];
  const info={};
  if(files.length){
    const c=await api('commons.wikimedia.org',{prop:'imageinfo',iiprop:'url|extmetadata',iiurlwidth:String(width||1280),
      iiextmetadatafilter:'Artist|Credit|LicenseShortName|LicenseUrl|NonFree',titles:files.map(f=>'File:'+f).join('|')});
    const cq=c.query||{},ca={};(cq.normalized||[]).forEach(n=>ca[n.to]=n.from);
    (cq.pages||[]).forEach(pg=>{const ii=pg.imageinfo?.[0];if(pg.missing||!ii||!ii.thumburl)return;
      const m=ii.extmetadata||{},v=k=>m[k]?.value;if(String(v('NonFree')||'').toLowerCase()==='true')return;
      const lic=plain(v('LicenseShortName'));if(!lic)return;
      info[pg.title]={src:ii.thumburl,page:ii.descriptionurl,author:clip(plain(v('Artist'))||plain(v('Credit'))||'',70),lic,licUrl:v('LicenseUrl')||''}});
  }
  for(const t of need){const f=fileOf[res(t)];PH[t]=f?(info['File:'+f]||null):null}
  try{localStorage.setItem(PKEY,JSON.stringify({t:Date.now(),d:PH}))}catch{}
  return PH;
}

const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safe=u=>/^https:\/\//.test(u||'')?u:'';
const L=lang=>LBL[lang]||{photo:window.I18N?.[lang]?.photo||LBL.en.photo,src:LBL.en.src};

window.Covers={
  load:()=>load().catch(()=>DATA),
  photos:(titles,width)=>photos(titles,width).catch(()=>PH),
  credit(c,lang){if(!c)return'';const l=L(lang);
    const who=safe(c.page)?`<a href="${esc(c.page)}" target="_blank" rel="noopener">${esc(c.author||l.src)}</a>`:esc(c.author||l.src);
    const lic=safe(c.licUrl)?`<a href="${esc(c.licUrl)}" target="_blank" rel="noopener license">${esc(c.lic)}</a>`:esc(c.lic);
    return `${esc(l.photo)}: ${who} · ${lic}`},
  get:id=>DATA[id]||null,
  // rehber kartı: kart bir <button> olduğundan atıf düz metin
  cardHTML(id,lang){const c=DATA[id];if(!c)return'';const l=L(lang);
    return `<img class="gimg" src="${esc(c.src)}" alt="" loading="lazy" decoding="async" onerror="this.closest('.gcard')?.classList.remove('hasimg');this.nextElementSibling?.remove();this.remove()">`+
      `<span class="gcred">${esc(l.photo)}: ${esc(c.author||l.src)} · ${esc(c.lic)}</span>`},
  // şehir sayfası / rehber paneli: bağlantılı atıf
  heroHTML(id,lang){const c=DATA[id];if(!c)return'';const l=L(lang),alt=c.label[lang==='tr'?0:1];
    const who=safe(c.page)?`<a href="${esc(c.page)}" target="_blank" rel="noopener">${esc(c.author||l.src)}</a>`:esc(c.author||l.src);
    const lic=safe(c.licUrl)?`<a href="${esc(c.licUrl)}" target="_blank" rel="noopener license">${esc(c.lic)}</a>`:esc(c.lic);
    return `<figure class="ghero"><img src="${esc(c.src)}" alt="${esc(alt)}" decoding="async" onerror="this.parentNode.remove()">`+
      `<figcaption>${esc(alt)} · ${esc(l.photo)}: ${who} · ${lic} · ${esc(l.src)}</figcaption></figure>`}
};
})();
