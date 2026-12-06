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
 bodrum:[['Bodrum Castle','Bodrum Kalesi','Bodrum Castle'],['Bodrum','Bodrum','Bodrum']]
};
const KEY='gezgin-covers-v1',TTL=7*864e5,W=640;
const LBL={tr:{photo:'Fotoğraf',src:'Wikimedia Commons'},en:{photo:'Photo',src:'Wikimedia Commons'}};
let DATA={};
try{const c=JSON.parse(localStorage.getItem(KEY)||'null');if(c&&Date.now()-c.t<TTL)DATA=c.d||{}}catch{}

const api=(host,params)=>fetch(`https://${host}/w/api.php?`+new URLSearchParams({action:'query',format:'json',formatversion:'2',origin:'*',...params}))
  .then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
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

const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safe=u=>/^https:\/\//.test(u||'')?u:'';
const L=lang=>LBL[lang]||LBL.tr;

window.Covers={
  load:()=>load().catch(()=>DATA),
  get:id=>DATA[id]||null,
  // rehber kartı: kart bir <button> olduğundan atıf düz metin
  cardHTML(id,lang){const c=DATA[id];if(!c)return'';const l=L(lang);
    return `<img class="gimg" src="${esc(c.src)}" alt="" loading="lazy" decoding="async" onerror="this.closest('.gcard')?.classList.remove('hasimg');this.nextElementSibling?.remove();this.remove()">`+
      `<span class="gcred">${esc(l.photo)}: ${esc(c.author||l.src)} · ${esc(c.lic)}</span>`},
  // şehir sayfası / rehber paneli: bağlantılı atıf
  heroHTML(id,lang){const c=DATA[id];if(!c)return'';const l=L(lang),alt=c.label[lang==='en'?1:0];
    const who=safe(c.page)?`<a href="${esc(c.page)}" target="_blank" rel="noopener">${esc(c.author||l.src)}</a>`:esc(c.author||l.src);
    const lic=safe(c.licUrl)?`<a href="${esc(c.licUrl)}" target="_blank" rel="noopener license">${esc(c.lic)}</a>`:esc(c.lic);
    return `<figure class="ghero"><img src="${esc(c.src)}" alt="${esc(alt)}" decoding="async" onerror="this.parentNode.remove()">`+
      `<figcaption>${esc(alt)} · ${esc(l.photo)}: ${who} · ${lic} · ${esc(l.src)}</figcaption></figure>`}
};
})();
