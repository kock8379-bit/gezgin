/* Gezgin Zaman – Zaman Makinesi: tarihi bir yerin eski fotoğrafları/gravürleri yıllara göre, Vikiveri'den tarih çizelgesi
   ve "dün – bugün" kaydırmalı karşılaştırma. Görseller Wikimedia Commons'tan (özgür lisanslı), yazar ve lisansıyla gösterilir.
   Yalnızca tarihli (1960 öncesi) görseller alınır; tarihi bilinmeyen görsel "eski" diye sunulmaz. */
(function(){
const TX={
tr:{h:'⏳ Gezgin Zaman',sub:'Bu yerin geçmişteki görünümleri ve tarihi',today:'Bugün',cmp:'Dün – bugün karşılaştır',cmpNote:'Aynı yapının dışı; açılar biraz farklı olabilir.',cmpOk:'Eski fotoğraf bugünkü bakış açısına göre seçildi.',inNote:'Bu görsel yapının içinden; bugünle karşılaştırma yalnızca dış görünüşlerde yapılır.',
 tl:'Tarih çizelgesi',built:'Yapımı',opened:'Açılışı',ended:'Sona erdi',heritage:'Koruma altına alındı',architect:'Mimar',none:'Bu yer için tarihli eski görsel bulamadık.',
 src:'Kaynak: Wikimedia Commons ve Vikiveri',close:'Kapat',acc:{Q24192182:'♿ Tekerlekli sandalyeyle erişilebilir',Q24192184:'♿ Tekerlekli sandalyeyle erişilemez',Q24192183:'♿ Kısmen erişilebilir'},
 c:y=>`${y}`,bc:y=>`MÖ ${y}`,cent:c=>`${c}. yüzyıl`},
en:{h:'⏳ Gezgin Time',sub:'How this place looked in the past, and its history',today:'Today',cmp:'Compare then and now',cmpNote:'Both show the outside; angles may differ a little.',cmpOk:'This old photo was picked to match today’s view.',inNote:'This image shows the interior; then-and-now comparison is only shown for exterior views.',
 tl:'Timeline',built:'Built',opened:'Opened',ended:'Ended',heritage:'Protected as heritage',architect:'Architect',none:'We couldn’t find dated historic images of this place.',
 src:'Source: Wikimedia Commons and Wikidata',close:'Close',acc:{Q24192182:'♿ Wheelchair accessible',Q24192184:'♿ Not wheelchair accessible',Q24192183:'♿ Partially wheelchair accessible'},
 c:y=>`${y}`,bc:y=>`${y} BC`,cent:c=>`${c}th century`}};

function start(){
const G=window.GZ;if(!G)return;
const L=()=>G.lang()==='tr'?TX.tr:TX.en,T=(k,...a)=>{const v=L()[k];return typeof v==='function'?v(...a):v};
const esc=G.esc,$=s=>document.querySelector(s),getJSON=G.getJSON,store=G.store;
const lg=()=>G.lang()==='tr'?'tr':G.lang();

const css=document.createElement('style');css.textContent=`
.gzt{margin:18px 0 6px;border-top:1px solid var(--line);padding-top:14px}
.gzt h4{margin:0}.gzt .sb2{font-size:13px;color:var(--mute);margin:2px 0 10px}
.gzt .rail{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}
.gzt .cd{flex:none;width:190px;scroll-snap-align:start;border:0;padding:0;background:none;text-align:start;cursor:pointer;color:inherit;font:inherit}
.gzt .cd img{width:190px;height:140px;object-fit:cover;border-radius:12px;display:block;background:var(--line);filter:sepia(.15)}
.gzt .cd.on img{outline:3px solid var(--brand2);outline-offset:2px}
.gzt .cd b{display:inline-block;margin-top:6px;background:var(--brand);color:var(--cream);border-radius:10px;padding:1px 8px;font-size:13px}
.gzt .cd span{display:block;font-size:12.5px;color:var(--mute);line-height:1.35;margin-top:3px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.gzt .cd.now b{background:#2e7d32}
.gzt .cmp{position:relative;margin:12px 0 4px;border-radius:14px;overflow:hidden;aspect-ratio:4/3;background:#111;user-select:none;touch-action:pan-y}
.gzt .cmp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.gzt .cmp .old{clip-path:inset(0 calc(100% - var(--x,50%)) 0 0);filter:sepia(.25)}
.gzt .cmp .bar{position:absolute;top:0;bottom:0;left:var(--x,50%);width:3px;margin-left:-1.5px;background:#fff;box-shadow:0 0 6px rgba(0,0,0,.5)}
.gzt .cmp .bar::after{content:'⇆';position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:38px;height:38px;border-radius:50%;background:#fff;color:#222;display:grid;place-items:center;font-size:18px}
.gzt .cmp .lb{position:absolute;bottom:8px;padding:2px 10px;border-radius:10px;background:rgba(0,0,0,.6);color:#fff;font-size:13px;font-weight:700}
.gzt .cmp input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0}
.gzt ol{list-style:none;margin:10px 0 0;padding:0 0 0 14px;border-inline-start:2px solid var(--line)}
.gzt ol li{position:relative;padding:4px 0 8px 10px;font-size:14.5px}.gzt ol li::before{content:'';position:absolute;inset-inline-start:-21px;top:10px;width:10px;height:10px;border-radius:50%;background:var(--brand2)}
.gzt ol li b{display:inline-block;min-width:68px;color:var(--brand2)}
.gzt .cr{font-size:11.5px;color:var(--mute);margin:6px 0 0}
.gzt .acc{margin:8px 0 0;font-weight:600;font-size:14px}
`;document.head.appendChild(css);

/* ---- Vikiveri ---- */
function yearOf(v){ // Vikiveri zamanı → {y, txt}
  const m=/^([+-])0*(\d+)-(\d\d)-(\d\d)/.exec(v?.time||'');if(!m)return null;
  const y=+m[2]*(m[1]==='-'?-1:1),p=v.precision;
  if(p<=7){const c=Math.ceil(Math.abs(y)/100);return {y,txt:y<0?T('bc',T('cent',c)):T('cent',c)}}
  return {y,txt:y<0?T('bc',-y):String(y)};
}
async function labels(ids){
  if(!ids.length)return {};
  try{const d=await getJSON(`https://www.wikidata.org/w/api.php?action=wbgetentities&ids=${ids.slice(0,40).join('|')}&props=labels&languages=${lg()}|en&format=json&origin=*`);
    const o={};for(const[k,e] of Object.entries(d.entities||{}))o[k]={l:e.labels?.[lg()]?.value||'',e:e.labels?.en?.value||''};return o}catch{return {}}
}
async function timeline(q){
  const d=await getJSON(`https://www.wikidata.org/wiki/Special:EntityData/${q}.json`);const e=d.entities?.[q]||Object.values(d.entities||{})[0];if(!e)return {ev:[],cat:null};
  const C=e.claims||{},ev=[],need=new Set();
  const tv=s=>s?.mainsnak?.datavalue?.value,qual=(s,p)=>s?.qualifiers?.[p]?.[0]?.datavalue?.value;
  for(const s of C.P571||[]){const y=yearOf(tv(s));if(y){ev.push({...y,k:'built'});break}}
  for(const s of C.P1619||[]){const y=yearOf(tv(s));if(y&&!ev.some(x=>x.y===y.y)){ev.push({...y,k:'opened'});break}}
  for(const s of C.P793||[]){const id=tv(s)?.id,y=yearOf(qual(s,'P585')||qual(s,'P580'));if(id&&y){ev.push({...y,id});need.add(id)}}
  for(const s of C.P1435||[]){const id=tv(s)?.id,y=yearOf(qual(s,'P580'));if(id&&y){ev.push({...y,id,k:'heritage'});need.add(id)}}
  const arch=(C.P84||[]).map(s=>tv(s)?.id).filter(Boolean).slice(0,2);arch.forEach(a=>need.add(a));
  const lb=await labels([...need]);
  for(const x of ev)x.label=x.k==='heritage'?`${T('heritage')}${lb[x.id]?.l?` (${lb[x.id].l})`:''}`:x.id?(lb[x.id]?.l||''):T(x.k);  // olay adı yalnızca site dilinde varsa gösterilir
  const by=new Map();for(const x of ev){if(!x.label)continue;x.label=x.label.charAt(0).toLocaleUpperCase(lg())+x.label.slice(1);const p=by.get(x.y);if(!p||(!p.k&&x.k)||(!p.k===!x.k&&x.label.length>p.label.length))by.set(x.y,x)}  // aynı yıla tek olay
  const out=[...by.values()].sort((a,b)=>a.y-b.y);
  const p18=tv((C.P18||[])[0]);
  return {ev:out,cat:tv((C.P373||[])[0])||null,arch:arch.map(a=>lb[a]?.l||lb[a]?.e).filter(Boolean),acc:tv((C.P2846||[])[0])?.id||null,
    now:p18?`https://commons.wikimedia.org/wiki/Special:FilePath/${encodeURIComponent(p18.replace(/ /g,'_'))}?width=960`:''};
}
/* ---- Commons: eski görseller ---- */
const CAPI='https://commons.wikimedia.org/w/api.php?';
const plain=h=>{const d=document.createElement('div');d.innerHTML=String(h||'');return d.textContent.replace(/\s+/g,' ').trim()};
const CM=async(title,type)=>{try{const d=await getJSON(CAPI+new URLSearchParams({action:'query',list:'categorymembers',cmtitle:'Category:'+title,cmtype:type,cmlimit:'200',format:'json',origin:'*'}));
  return (d.query?.categorymembers||[]).map(x=>x.title.replace(/^Category:/,''))}catch{return []}};
const decOf=c=>{let m=/in the (\d{3}0)s$/.exec(c);if(m)return {y:+m[1],lab:`${m[1]}${G.lang()==='tr'?'’ler':'s'}`};
  m=/ in (\d{4})$/.exec(c);if(m)return {y:+m[1],lab:m[1]};
  m=/in the (\d+)(?:st|nd|rd|th) century$/.exec(c);if(m){const n=+m[1];return {y:(n-1)*100+50,lab:T('cent',n)}}return null};
async function oldImages(cat){
  const sub=await CM(cat,'subcat'),dated=[],extra=[];
  for(const c of sub){
    if(/ by (decade|century|year)$/.test(c)){for(const d of await CM(c,'subcat')){const x=decOf(d);if(x&&x.y<1960)dated.push({c:d,...x})}}
    else{const x=decOf(c);if(x&&x.y<1960)dated.push({c,...x});else if(/^(History of|Old (photographs|images) of)|in art$|(engravings|postcards|lithographs|photochroms)/i.test(c))extra.push(c)}
  }
  const seen=new Set(),cats=[...dated.sort((a,b)=>a.y-b.y).filter(x=>!seen.has(x.c)&&seen.add(x.c)),...extra.slice(0,4).map(c=>({c}))].slice(0,30);
  if(!cats.length)return [];
  const info=new Map(cats.map(x=>[x.c,x])),files=new Map();
  for(let i=0;i<cats.length;i+=10){
    const part=cats.slice(i,i+10);
    try{const d=await getJSON(CAPI+new URLSearchParams({action:'query',generator:'search',gsrnamespace:'6',gsrlimit:'50',gsrsearch:`filetype:bitmap incategory:"${part.map(x=>x.c.replace(/"/g,'')).join('|')}"`,
      prop:'imageinfo|categories',clcategories:part.map(x=>'Category:'+x.c).join('|'),cllimit:'max',iiprop:'url|extmetadata',iiurlwidth:'640',
      iiextmetadatafilter:'DateTimeOriginal|ObjectName|ImageDescription|Artist|LicenseShortName|GPSLatitude|GPSLongitude',iiextmetadatalanguage:lg(),format:'json',origin:'*'}));
      for(const p of Object.values(d.query?.pages||{}))if(!files.has(p.title))files.set(p.title,p)}catch{}
  }
  const out=[];
  for(const p of files.values()){
    const ii=p.imageinfo?.[0],m=ii?.extmetadata||{};if(!ii?.thumburl)continue;
    if(/\b(map|plan|harita|coat|seal|stamp|banknote|coin|diagram|section|kesit|floor|index|chronicle|manuscript|book|kitap|bd\.|pg\d+|page|sayfa|letter|document|belge)\b/i.test(p.title))continue;
    const dt=plain(m.DateTimeOriginal?.value),ym=/\b(1[0-8]\d\d|19[0-5]\d)\b/.exec(dt);
    const cc=(p.categories||[]).map(c=>info.get(c.title.replace(/^Category:/,''))).find(x=>x&&x.y!=null);
    let y,lab;
    if(ym){y=+ym[1];lab=/ca\.|circa|c\.|~|yaklaşık/i.test(dt)?`~${y}`:String(y)}else if(cc){y=cc.y;lab=cc.lab}else continue;
    if(y>1959)continue;
    const cap=plain(m.ObjectName?.value)||plain(m.ImageDescription?.value)||p.title.replace(/^File:|\.[a-z]+$/gi,'');
    const la=parseFloat(plain(m.GPSLatitude?.value)),lo=parseFloat(plain(m.GPSLongitude?.value));
    out.push({y,dt:lab,src:ii.thumburl,cam:isFinite(la)&&isFinite(lo)?[la,lo]:null,f:p.title.replace(/^File:/,''),page:ii.descriptionurl,cap:cap.slice(0,140),by:plain(m.Artist?.value).slice(0,60),lic:plain(m.LicenseShortName?.value)});
  }
  out.sort((a,b)=>a.y-b.y);
  // dönemlere yay: her on yıldan en fazla 1, toplam 10
  const per={},D=[];for(const x of out){const k=Math.floor(x.y/10);if(!per[k]){per[k]=1;D.push(x)}}
  // tüm zaman aralığına eşit yay (en eski ve en yeni dahil)
  const N=Math.min(10,D.length),sel=[];for(let i=0;i<N;i++){const x=D[Math.round(i*(D.length-1)/Math.max(1,N-1))];if(!sel.includes(x))sel.push(x)}
  return sel;
}
async function dataFor(i){
  const key='gz-zaman9-'+i.id+'-'+lg();
  try{const c=JSON.parse(store.get(key,'null'));if(c&&Date.now()-c.ts<7*864e5)return c.v}catch{}
  let q=i.wd||i.qid||'';
  if(!q){try{const s=await G.summaryFor(i);q=s?.w?.wikibase_item||''}catch{}}
  if(!q)return null;
  const tl=await timeline(q).catch(()=>({ev:[]}));
  const imgs=tl.cat?await oldImages(tl.cat).catch(()=>[]):[];
  try{const N=await getJSON('zp-noktalar.json'),e=(N[q]||[])[0];
    if(e?.src){const k=imgs.findIndex(x=>x.f===e.f);if(k>=0)imgs.splice(k,1);
      const yy=parseInt(String(e.yil).replace(/\D/g,''))||1900,kay=String(e.kay||'').split(' · Nokta')[0];
      imgs.unshift({y:yy,dt:e.yil,src:e.src||e.src2,cam:[e.lat,e.lon],f:e.f,page:'https://commons.wikimedia.org/wiki/File:'+encodeURIComponent(e.f.replace(/ /g,'_')),cap:e.f.replace(/\.[a-z]+$/i,''),by:'',lic:kay,esle:true})}}catch{}
  const v={q,...tl,imgs};store.set(key,JSON.stringify({ts:Date.now(),v}));return v;
}

/* İç mekân, detay ya da çizim-plan görseli bugünkü (dış) fotoğrafla karşılaştırılmaz */
const IC=/interior|inside|int[ée]rieur|innen|inneres|interno|\biç\b|içi\b|içinden|içeri|nave|mihrab|minbar|altar|apse|mosaic|mozaik|fresco|fresk|ceiling|tavan|gallery|galeri|column|sütun|detail|detay|tomb|türbe içi|sarcophag|lahit|throne|taht/i;
const EX=/fa[çc]ade|exterior|ext[ée]rieur|au[sß]enansicht|perspective|panorama|general view|vue g[ée]n[ée]rale|görünüm|dıştan/i;
const disi=x=>{if(!x)return false;if(x.esle||x.cam)return true;const t=`${x.f||''} ${x.cap||''}`;return !IC.test(t)&&(x.y>=1850||EX.test(t))};  // 1850 öncesi gravürler çoğu zaman iç mekân ya da hayal ürünü
const cmpK=v=>{const k=v.imgs.findIndex(disi);return k};
function html(v,todaySrc){
  const ck=cmpK(v),sk=ck>=0?ck:0;
  const cards=v.imgs.map((x,k)=>`<button type="button" class="cd${k===sk?' on':''}" data-k="${k}"><img loading="lazy" alt="${esc(x.cap)}" src="${esc(x.src)}"><b>${esc(x.dt)}</b><span>${esc(x.cap)}</span></button>`).join('')
    +(todaySrc?`<div class="cd now"><img alt="" src="${esc(todaySrc)}"><b>${esc(T('today'))}</b></div>`:'');
  const o=v.imgs[sk],c=ck>=0?v.imgs[ck]:null;
  return `<h4>${esc(T('h'))}</h4><p class="sb2">${esc(T('sub'))}</p>
    ${v.imgs.length?`<div class="rail">${cards}</div>`:`<p class="sb2">${esc(T('none'))}</p>`}
    ${c&&todaySrc?`<div class="cmp" style="--x:50%"><img class="new" alt="" src="${esc(todaySrc)}"><img class="old" alt="" src="${esc(c.src)}"><div class="bar"></div>
      <span class="lb" style="left:8px">${esc(c.dt)}</span><span class="lb" style="right:8px">${esc(T('today'))}</span>
      <input type="range" min="0" max="100" value="50" aria-label="${esc(T('cmp'))}"></div><p class="cr cmpn">${esc(T(c.esle?'cmpOk':'cmpNote'))}</p>`:''}
    ${o?`<p class="cr cap">${esc(o.cap)} · ${esc(o.by||'')} · ${esc(o.lic||'')} · <a href="${esc(o.page)}" target="_blank" rel="noopener">Commons</a></p>`:''}
    ${v.ev.length||v.arch?.length?`<h4 style="margin-top:14px;font-size:16px">${esc(T('tl'))}</h4><ol>${v.ev.map(x=>`<li><b>${esc(x.txt)}</b> ${esc(x.label)}</li>`).join('')}${v.arch?.length?`<li><b>${esc(T('architect'))}</b> ${esc(v.arch.join(', '))}</li>`:''}</ol>`:''}
    ${v.acc&&L().acc[v.acc]?`<p class="acc">${esc(L().acc[v.acc])} <span class="cr">(Vikiveri)</span></p>`:''}
    <p class="cr">${esc(T('src'))}</p>`;
}
/* Bugün fotoğrafı yüklenmezse sıradaki kaynağı dene; hiçbiri olmazsa karşılaştırmayı gizle */
function todayFix(box,list){
  const imgs=[box.querySelector('.cmp img.new'),box.querySelector('.cd.now img')].filter(Boolean);if(!imgs.length)return;
  let k=0;
  const fail=()=>{k++;if(k<list.length){imgs.forEach(im=>{im.src=list[k]});return}
    const cm=box.querySelector('.cmp');if(cm){const n=cm.nextElementSibling;if(n?.classList.contains('cr'))n.remove();cm.remove()}
    box.querySelector('.cd.now')?.remove()};
  let busy=false;
  imgs.forEach(im=>im.addEventListener('error',()=>{if(busy)return;busy=true;setTimeout(()=>{busy=false;fail()},k===0?1500:400)}));
}
/* Eski fotoğraf yüklenmezse bir kez yeniden dene; yine olmazsa o kartı kaldır, karşılaştırmada sıradakine geç */
const retryURL=u=>u+(u.includes('?')?'&':'?')+'gzr=1';
function oldFix(box){
  const drop=c=>{const was=c.classList.contains('on');c.remove();
    if(was){const n=box.querySelector('.cd[data-k]');if(n)n.click();else{const cm=box.querySelector('.cmp');if(cm){cm.nextElementSibling?.classList.contains('cr')&&cm.nextElementSibling.remove();cm.remove()}}}};
  box.querySelectorAll('.cd[data-k] img').forEach(im=>im.addEventListener('error',()=>{
    if(!im.dataset.r){im.dataset.r=1;setTimeout(()=>{im.src=retryURL(im.src)},1200);return}
    const c=im.closest('.cd');if(c)drop(c)}));
  const old=box.querySelector('.cmp .old');
  if(old)old.addEventListener('error',()=>{
    const cur=box.querySelector('.cd.on');
    if(!old.dataset.r){old.dataset.r=1;setTimeout(()=>{old.src=retryURL(old.src)},1200);return}
    old.dataset.r='';if(cur)drop(cur)});
}
async function inject(){
  const sh=$('#sheet'),cur=sh?.dataset.cur||'';if(!cur.startsWith('item:'))return;
  const id=cur.slice(5),i=G.REG.get(id);if(!i||i.cat!=='hist'&&i.cat!=='museum'||$('#sheetBody .gzt'))return;
  const anchor=$('#sheetBody .gzs')||$('#sheetBody .actions');if(!anchor)return;
  const box=document.createElement('section');box.className='gzt';box.innerHTML=`<h4>${esc(T('h'))}</h4><div class="spin" style="margin:10px 0"></div>`;
  anchor.before(box);
  const v=await dataFor(i).catch(()=>null);
  if(!box.isConnected)return;
  if(!v||(!v.imgs.length&&!v.ev.length&&!v.acc)){box.remove();return}
  const h=$('#sheetBody .hero-img'),alts=[];
  if(h?.src&&!(h.complete&&!h.naturalWidth)&&!/logo|icon|\.svg/i.test(h.src))alts.push(h.src);  // logo/çizim 'bugün' fotoğrafı olamaz
  if(v.now){const f=decodeURIComponent((/FilePath\/([^?]+)/.exec(v.now)||[])[1]||'');
    if(f){try{const d=await getJSON(CAPI+new URLSearchParams({action:'query',titles:'File:'+f,prop:'imageinfo',iiprop:'url',iiurlwidth:'960',format:'json',origin:'*'}));
      const ii=Object.values(d.query?.pages||{})[0]?.imageinfo?.[0];if(ii?.thumburl)alts.push(ii.thumburl);}catch{}}
    if(!box.isConnected)return;
    alts.push(v.now,v.now.replace('width=960','width=640'),v.now.replace(/\?width=\d+$/,''))}
  const list=[...new Set(alts)];
  box.innerHTML=html(v,list[0]||'');box._v=v;box._i=i;box.dispatchEvent(new Event('gzt-hazir',{bubbles:true}));
  todayFix(box,list);oldFix(box);
}
new MutationObserver(()=>{clearTimeout(inject.t);inject.t=setTimeout(inject,60)}).observe($('#sheetBody'),{childList:true});
document.addEventListener('input',e=>{const r=e.target.closest('.gzt .cmp input');if(r)r.closest('.cmp').style.setProperty('--x',r.value+'%')});
document.addEventListener('click',e=>{const c=e.target.closest('.gzt .cd[data-k]');if(!c)return;const box=c.closest('.gzt'),x=box._v?.imgs[+c.dataset.k];if(!x)return;
  box.querySelectorAll('.cd').forEach(b=>b.classList.toggle('on',b===c));
  const cm=box.querySelector('.cmp'),cn=box.querySelector('.cmpn');
  if(cm){const ok=disi(x);cm.hidden=!ok;if(ok){const o=cm.querySelector('.old');o.dataset.r='';o.src=x.src;cm.querySelector('.lb').textContent=x.dt}
    if(cn)cn.textContent=T(!ok?'inNote':x.esle?'cmpOk':'cmpNote')}
  const cp=box.querySelector('.cap');if(cp)cp.innerHTML=`${esc(x.cap)} · ${esc(x.by||'')} · ${esc(x.lic||'')} · <a href="${esc(x.page)}" target="_blank" rel="noopener">Commons</a>`});
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
