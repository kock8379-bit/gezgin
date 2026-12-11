/* Gezgin – uygulama mantığı */
{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store={get(k,d){try{return localStorage.getItem(k)??d}catch{return d}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;

let LANG=window.GZ_LANG&&I18N[GZ_LANG]?GZ_LANG:'en';
/* telefon uygulaması içinde mi (Capacitor)? Paylaşım bağlantıları her zaman web adresini göstersin */
const NATIVE=!!window.Capacitor?.isNativePlatform?.();
const SITE=location.protocol.startsWith('http')?location.origin+location.pathname:'https://gezginharita.com/';
const LOC=()=>(LANGS[LANG]||LANGS.en)[1];
const t=(k,...a)=>{const v=I18N[LANG]?.[k]??I18N.en[k]??I18N.tr[k]??k;return typeof v==='function'?v(...a):v};
const L2=a=>Array.isArray(a)?a[LANG==='tr'?0:1]:a;

const CAT={
  hist:{c:'#a8481f',p:'M4 20h16M6 20V10M10 20V10M14 20V10M18 20V10M3 10l9-6 9 6z'},
  museum:{c:'#2f6b5e',p:'M3 21h18M5 21V9h14v12M2 9l10-6 10 6M9 13h6'},
  event:{c:'#7b3f8c',p:'M9 18V5l11-2v13M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM20 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0z'}
};
const svg=p=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${p}"/></svg>`;
const NOTABLE=new Set(['building','house','memorial','fountain','tower','bridge']);
const BAD=/nikah|nikâh|evlendirme|wedding|bilgi ?evi|gençlik merkezi|kültür merkezi|community|station|istasyon|hospital|hastane|school|okul|üniversite|university|mahalle|neighbo|district|ilçe|street|cadde|sokak|otel|hotel|company|şirket|stadium|stadyum|mall|avm|plaza|belediye|municipality|village|köy/i;
const WGOOD=[[/museum|müze/i,'museum'],
 [/mosque|cami|church|kilise|synagogue|sinagog|monaster|manastır|castle|kale|fortress|hisar|palace|saray|köşk|kasır|kasr|mansion|konak|yalı|tomb|türbe|mausoleum|külliye|madrasa|medrese|caravanserai|kervansaray|hamam|bath|aqueduct|su kemeri|cistern|sarnıç|fountain|çeşme|sebil|bridge|köprü|ruin|harabe|ören|ancient|antik|archaeolog|arkeolo|historic|tarihi|monument|anıt|city wall|surları|tower|kule|obelisk|dikilitaş|necropolis|nekropol|tekke|dergah|bedesten|ottoman|osmanlı|byzantine|bizans|roman |roma |hittite|hitit|urartu|seljuk|selçuklu/i,'hist']];
/* Vikipedi'de koordinatı olan ama gezilecek yer olmayan konular (başkent, imparatorluk, savaş, eski ad...) */
const WNOT=/capital of|başkent|empire|imparatorlu|government|hükûmet|hükümet|metonym|dynasty|hanedan|former name|eski ad|historical name|sultanate|kingdom|krallı|battle|savaş|siege|kuşatma|treaty|antlaşma|uprising|isyan|riot|massacre|katliam|earthquake|deprem|fire of|yangını/i;
const WBLD=/mosque|cami|church|kilise|synagog|sinagog|museum|müze|palace|saray|castle|kale|fortress|tomb|türbe|bridge|köprü|bath|hamam|fountain|çeşme|tower|kule|monaster|manastır|madrasa|medrese|cistern|sarnıç|theatre|tiyatro|temple|tapınak/i;
const wikiCat=s=>{if(BAD.test(s)||(WNOT.test(s)&&!WBLD.test(s)))return null;for(const[r,c]of WGOOD)if(r.test(s))return c;return null};

// Vikidata'dan gelen müze ve tarihi yerleri rehberlere ekle (elle seçilenler başta kalır)
if(window.EXTRA&&!window.__extraMerged){window.__extraMerged=true;for(const g of GUIDES){const x=EXTRA[g.id];if(x){g.nCur=g.p.length;g.p.push(...x)}}}
/* Gizli cennetler (gizli.js): EXTRA'dan sonra eklenir ki mevcut yer kimlikleri değişmesin */
if(window.GIZLI&&!window.__gizliMerged){window.__gizliMerged=true;for(const g of GUIDES){const x=GIZLI[g.id];if(x){g.nGiz=g.p.length;g.p.push(...x)}}}
const REG=new Map();
let S={me:null,center:null,place:'',items:[],filter:'all',wx:null,wxOff:false,sort:store.get('gz-sort','dist'),note:'',hasTM:false,started:false,route:null};
let FAVS=[];try{FAVS=JSON.parse(store.get('gz-favs','[]'))||[]}catch{FAVS=[]}
let VIS=new Set();try{VIS=new Set(JSON.parse(store.get('gz-visited','[]'))||[])}catch{}
const saveFavs=()=>{store.set('gz-favs',JSON.stringify(FAVS));$('#favCount').textContent=FAVS.length};
const saveVis=()=>store.set('gz-visited',JSON.stringify([...VIS]));
const isFav=id=>FAVS.some(f=>f.id===id);
/* son bakılan bölgeler: internet yokken gösterebilmek için bu cihazda saklanır */
let AREAS=[];try{AREAS=JSON.parse(store.get('gz-areas','[]'))||[]}catch{AREAS=[]}
const slimArea=i=>{const o={id:i.id,cat:i.cat,name:i.name,lat:i.lat,lon:i.lon,kind:i.kind,kindKey:i.kindKey,thumb:i.thumb,wiki:i.wiki,wd:i.wd,url:i.url,date:i.date,venue:i.venue};
  if(i.tags){o.tags={};for(const k of['website','contact:website','opening_hours','heritage','fee','charge','wheelchair','start_date','construction_date','historic:civilization','historic:period','architect','description','addr:street','addr:housenumber','addr:district','addr:suburb','phone','contact:phone'])if(i.tags[k])o.tags[k]=i.tags[k]}
  return o};
function saveArea(R){const a={lat:S.center.lat,lon:S.center.lon,place:S.place,R,lang:LANG,ts:Date.now(),items:S.items.filter(i=>i.cat!=='event').map(slimArea)};
  AREAS=[a,...AREAS.filter(x=>dist(x.lat,x.lon,a.lat,a.lon)>300)].slice(0,6);
  while(AREAS.length){try{localStorage.setItem('gz-areas',JSON.stringify(AREAS));break}catch{AREAS.pop()}}}
const savedArea=()=>AREAS.filter(a=>dist(a.lat,a.lon,S.center.lat,S.center.lon)<Math.max(1500,a.R/2)).sort((a,b)=>(a.lang===LANG?0:1)-(b.lang===LANG?0:1))[0];
const fmtTs=ts=>new Date(ts).toLocaleString(LOC(),{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});
const recentHTML=()=>AREAS.length?`<p>${esc(t('recentAreas'))}</p><div class="links">${AREAS.map((a,k)=>`<button class="btn sec" data-area="${k}">${esc(a.place)}</button>`).join('')}</div>`:'';

/* ---------- harita ---------- */
const map=L.map('map').setView([39,35],5);
const darkQ=matchMedia('(prefers-color-scheme: dark)');
const isDark=()=>{const th=document.documentElement.dataset.theme;return th?th==='dark':darkQ.matches};
let tiles=null;
function setTiles(){
  if(tiles)tiles.remove();
  tiles=isDark()
    /* koyu temada da OSM kullanılır (CARTO artık anahtar istiyor); karolar CSS ile koyulaştırılır */
    ?L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,className:'tiles-dark',attribution:'© OpenStreetMap'})
    :L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'});
  tiles.addTo(map);
}
setTiles();darkQ.addEventListener?.('change',setTiles);
const layer=(L.markerClusterGroup?L.markerClusterGroup({showCoverageOnHover:false,maxClusterRadius:42,spiderfyOnMaxZoom:true}):L.layerGroup()).addTo(map);
const routeLayer=L.layerGroup().addTo(map);
let meMarker=null,areaCircle=null;
const pinIcon=(c,ok)=>L.divIcon({className:'',html:`<div class="pin" style="background:${c}${ok?';outline:3px solid #2f8a4e':''}"></div>`,iconSize:[26,26],iconAnchor:[13,26]});
const meIcon=()=>L.divIcon({className:'',html:'<div class="me"></div>',iconSize:[18,18]});
function setMe(){if(meMarker)meMarker.remove();meMarker=L.marker([S.me.lat,S.me.lon],{icon:meIcon(),zIndexOffset:1000}).addTo(map)}

/* ---------- yardımcılar ---------- */
function dist(a,b,c,d){const R=6371e3,r=Math.PI/180,x=(c-a)*r,y=(d-b)*r;const h=Math.sin(x/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin(y/2)**2;return 2*R*Math.asin(Math.sqrt(h))}
const dd=(p,q)=>dist(p.lat,p.lon,q.lat,q.lon);
const fmtD=m=>m<1000?`${Math.round(m/10)*10} m`:`${(m/1000).toLocaleString(LOC(),{minimumFractionDigits:m<10000?1:0,maximumFractionDigits:m<10000?1:0})} km`;
const howLong=m=>{const w=Math.round(m/1000/4.8*60);if(w<=45)return t('walk',Math.max(1,w));if(m<300000)return t('drive',Math.max(5,Math.round(m/1000/40*60)));return t('driveH',(m/1000/80).toFixed(1))};
const norm=s=>String(s||'').toLocaleLowerCase('tr').replace(/[^a-zçğıöşü0-9]/g,'');
async function getJSON(url,opt){const r=await fetch(url,opt);if(!r.ok)throw new Error(r.status);return r.json()}
function status(html){$('#status').innerHTML=html;$('#status').hidden=!html}
const fromMe=()=>!!S.me&&!!S.center&&dd(S.me,S.center)<30000;
const dFrom=i=>{const o=S.me||(S.center&&S.items.includes(i)?S.center:null);return o?dd(o,i):null};
const kindOf=i=>i.kindKey?(i.kindKey.startsWith('h:')?(I18N[LANG]?.histK?.[i.kindKey.slice(2)]||L2(HIST[i.kindKey.slice(2)])):t(i.kindKey)):L2(i.kind)||'';
const nameOf=i=>L2(i.name);
/* müze açık mı: OSM opening_hours → "Şu an açık / Kapalı" etiketi */
const ohState=i=>i.cat==='museum'&&i.tags?.opening_hours&&window.OH?OH.state(i.tags.opening_hours,new Date(),i.guide?'Europe/Istanbul':undefined):null;
const ohBadge=i=>{const s=ohState(i);if(!s)return'';
  const more=s.open?(s.closes?t('ohCloses',s.closes):t('ohAllDay')):(s.opens?t('ohOpens',s.inDays===0?'':s.inDays===1?t('ohTmrw'):t('ohWd')[s.wd],s.opens):'');
  return `<span class="oh ${s.open?'on':'off'}" data-oh="${esc(i.id)}" title="${esc(t('ohNote'))}">${esc(s.open?t('ohOpen'):t('ohClosed'))}${more?' · '+esc(more):''}</span>`};
/* Gitmeden önce bil: Müzekart ve giriş bilgisi (muzekart.js · Bakanlık tarifesi), saat (OSM), erişim */
const mkOf=i=>i&&i.guide&&Array.isArray(i.name)&&window.MUZEKART?.y?.[i.guide+'|'+i.name[0]]||null;
const mkBadge=i=>{const m=mkOf(i);if(!m)return'';if(m[0]==='U')return`<span class="mk free">${esc(t('free'))}</span>`;
  if(LANG==='tr')return m[0]==='K'?`<span class="mk">${esc(t('mkBadge'))}</span>`:'';return m[1]?`<span class="mk">€${m[1]}</span>`:''};
const MKU=(()=>{try{return JSON.parse(store.get('gz-mk')||'{}')||{}}catch{return{}}})();
const MKY=365*864e5,mkUsed=id=>(MKU[id]||[]).filter(x=>Date.now()-x<MKY).length;
function mkUse(id,d){const a=(MKU[id]||[]).filter(x=>Date.now()-x<MKY);if(d>0){if(a.length<2)a.push(Date.now())}else a.pop();
  if(a.length)MKU[id]=a;else delete MKU[id];store.set('gz-mk',JSON.stringify(MKU))}
function bilBox(i){if(!i||i.cat==='event')return'';const g=i.tags||{},m=mkOf(i);
  if(!m&&!g.opening_hours&&!g.fee&&!g.charge&&!g.wheelchair)return'';  // hiç bilgi yoksa kutu gösterilmez
  const r=[],src=[];const row=(k,v)=>r.push(`<dt>${esc(t(k))}</dt><dd>${v}</dd>`);
  const ob=ohBadge(i);
  row('hours',ob?ob+(g.opening_hours?`<small>${esc(g.opening_hours)}</small>`:''):g.opening_hours?esc(g.opening_hours):`<span class="mute">${esc(t('bilHrsNo'))}</span>`);
  if(g.opening_hours)src.push('OpenStreetMap');
  if(m){const k=m[0]==='K'||(LANG!=='tr'&&/^MüzeKart ile girilebilir/.test(m[0]))?'K':m[0];if(k==='K'||k==='U'||LANG==='tr')row('bilCit',esc(k==='K'?t('bilMk'):k==='U'?t('free'):k));
    if(m[1])row('bilForeign',`€${m[1]} <small>${esc(t('bilFrom'))}</small>`);else if(m[0]==='U')row('bilForeign',esc(t('free')));
    src.push(t('bilKtb'))}
  else{const f=g.fee==='no'?t('free'):g.fee==='yes'?t('paid'):g.charge||'';if(f)row('entry',esc(f))}
  const ac={yes:t('accYes'),limited:t('accLim'),no:t('accNo')}[g.wheelchair];if(ac)row('access',esc(ac));
  let mk='';if(m&&m[0]==='K'&&LANG==='tr'){const n=mkUsed(i.id);
    mk=`<div class="mkc"><span>${esc(n>=2?t('mkFull'):t('mkUsed',n))}</span>${n<2?`<button class="sec" data-mk="${esc(i.id)}">${esc(t('mkIn'))}</button>`:''}${n?`<button class="lnk" data-mkundo="${esc(i.id)}">${esc(t('mkUndo'))}</button>`:''}</div>`}
  return `<section class="bil" id="bil"><h4>${esc(t('bilTitle'))}</h4><dl>${r.join('')}</dl>${mk}<p class="bsrc">${esc(t('bilSrc',src.join(' · ')||'—'))}</p></section>`}
setInterval(()=>$$('[data-oh]').forEach(el=>{const i=REG.get(el.dataset.oh)||FAVS.find(f=>f.id===el.dataset.oh);if(i)el.outerHTML=ohBadge(i)||''}),60000);
const score=i=>(i.wd||i.wiki||i.guide?2:0)+(i.thumb?1:0)+(i.tags?.heritage?1:0)+(i.cat==='museum'?.5:0);
function toast(msg){const e=$('#toast');e.textContent=msg;e.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('show'),1900)}
const goExplore=()=>document.getElementById('kesfet').scrollIntoView({behavior:RM?'auto':'smooth'});
const setURL=q=>{try{history.replaceState(null,'',q?`?q=${encodeURIComponent(q)}${location.hash}`:location.pathname+location.hash)}catch{}};

/* ---------- dil ---------- */
function applyI18n(){
  document.documentElement.lang=LANG;
  /* yalnızca değişen metni yaz: aynı metni yeniden yazmak sayfayı boşuna yeniden çizer */
  $$('[data-i]').forEach(e=>{const v=String(t(e.dataset.i));if(e.textContent!==v)e.textContent=v});
  $$('[data-ph]').forEach(e=>{const v=t(e.dataset.ph);if(e.placeholder!==v)e.placeholder=v});
  document.documentElement.dir=RTL[LANG]?'rtl':'ltr';
  const lb=LANG.toUpperCase();if($('#langBtn').textContent!==lb)$('#langBtn').textContent=lb;$('#langBtn').setAttribute('aria-label',LANGS[LANG][0]);
  $$('#langMenu [data-lang]').forEach(b=>b.setAttribute('aria-checked',b.dataset.lang===LANG));
  $('#sort').value=S.sort;
  renderGuides();renderFavs();if(typeof renderShowcase==='function')renderShowcase();
  if(S.started){renderWhere();renderWx();renderChips();render();renderRoute()}
}

/* ---------- konum & arama ---------- */
function locate(){
  S.started=true;goExplore();
  if(!('geolocation' in navigator))return status(`<p>${esc(t('noGeo'))}</p>`);
  status(`<div class="spin"></div><p>${esc(t('locating'))}</p>`);
  navigator.geolocation.getCurrentPosition(async p=>{
    S.me={lat:p.coords.latitude,lon:p.coords.longitude};S.center={...S.me};setMe();
    await reverse();setURL('');load();renderFavs()},
   e=>status(`<p>${esc(e.code===1?t('locDenied'):t('locFail'))}</p>`),{enableHighAccuracy:true,timeout:15000,maximumAge:60000});
}
async function reverse(){
  try{const r=await getJSON(`https://nominatim.openstreetmap.org/reverse?format=json&zoom=14&accept-language=${LANG}&lat=${S.center.lat}&lon=${S.center.lon}`);
    const a=r.address||{};S.place=[a.suburb||a.town||a.village||a.neighbourhood||a.city_district,a.city||a.province||a.state].filter((v,i,x)=>v&&x.indexOf(v)===i).join(', ')||t('hereYou')}
  catch{S.place=t('hereYou')}
}
const placeName=r=>{const a=r.address||{};return [r.name,a.city||a.town||a.province||a.state].filter((v,i,x)=>v&&x.indexOf(v)===i).join(', ')||r.display_name.split(',')[0]};
async function search(q){
  S.started=true;goExplore();$('#q').value=q;hideSug();
  status(`<div class="spin"></div><p>“${esc(q)}” ${esc(t('searching'))}</p>`);
  try{const r=await getJSON(`https://nominatim.openstreetmap.org/search?format=json&limit=1&addressdetails=1&accept-language=${LANG}&q=${encodeURIComponent(q)}`);
    if(!r.length)throw 0;S.center={lat:+r[0].lat,lon:+r[0].lon};S.place=placeName(r[0]);setURL(q);load()}
  catch{const a=AREAS.find(a=>norm(a.place).includes(norm(q)));if(a&&norm(q))return goTo(a.lat,a.lon,a.place);
    if(!navigator.onLine)return status(`<h3>${esc(t('offline'))}</h3><p>${esc(t('offlineSearch'))}</p>${recentHTML()}`);
    status(`<h3>${esc(t('notFound'))}</h3><p>${esc(t('notFoundD'))}</p>`)}
}
function goTo(lat,lon,place,q){S.started=true;S.center={lat,lon};S.place=place;hideSug();goExplore();setURL(q||place);load()}

/* ---------- arama önerileri ---------- */
const SUG=[];let sugT,sugReq=0;
function hideSug(){$$('.sugg').forEach(u=>{u.hidden=true;u.innerHTML=''});$$('[role=combobox]').forEach(i=>i.setAttribute('aria-expanded','false'))}
/* yerel arama: rehberlerdeki yerler ve şehirler internet beklemeden önerilir */
const LIDX=[];let LIDXn=-1;
function localIdx(){const W=WORLD().filter(g=>g.full),n=GUIDES.length*1000+W.length;if(n===LIDXn)return LIDX;LIDX.length=0;LIDXn=n;
  for(const g of GUIDES.concat(W)){LIDX.push({g,k:fold([].concat(g.n||[]).join(' ')+' '+gName(g))});
    for(const i of GP(g))if(i.cat!=='event')LIDX.push({i,k:fold(i.name.join(' '))})}
  return LIDX}
function localHits(q,max=6){const f=fold(q).trim();if(f.length<2)return[];const w=f.split(/\s+/);const out=[];
  for(const e of localIdx()){if(!w.every(x=>e.k.includes(x)))continue;const st=e.k.startsWith(f)||e.k.includes(' '+f)?0:1;out.push({...e,sc:(e.g?-1:0)+st})}
  return out.sort((a,b)=>a.sc-b.sc).slice(0,max)}
function bestLocal(q){const h=localHits(q,1)[0];return h||null}
function openLocal(h){hideSug();if(h.g){document.getElementById('rehberler').scrollIntoView();openGuide(h.g.id)}else openItem(h.i.id)}
function attachSuggest(inp,list){
  let items=[],sel=-1;
  const lab=r=>r.loc?(r.g?gName(r.g):nameOf(r.i)):placeName(r);
  const sub=r=>r.loc?(r.g?t('navGuides'):`${kindOf(r.i)} · ${(()=>{const g=findG(r.i.guide);return g?gName(g):''})()}`):r.display_name;
  const draw=()=>{list.innerHTML=items.length?items.map((r,k)=>`<li role="option" id="${list.id}-${k}" aria-selected="${k===sel}" data-k="${k}">${r.loc?'<span aria-hidden="true">📍 </span>':''}${esc(lab(r))}<small>${esc(sub(r))}</small></li>`).join(''):'';
    list.hidden=!items.length;inp.setAttribute('aria-expanded',String(!!items.length));if(sel>=0)inp.setAttribute('aria-activedescendant',`${list.id}-${sel}`)};
  const pick=k=>{const r=items[k];if(!r)return;items=[];draw();if(r.loc){inp.value=lab(r);inp.blur();return openLocal(r)}inp.value=placeName(r);goTo(+r.lat,+r.lon,placeName(r),inp.value)};
  inp.addEventListener('input',()=>{clearTimeout(sugT);const q=inp.value.trim();if(q.length<2){items=[];return draw()}
    const loc=localHits(q).map(h=>({...h,loc:true}));items=loc;sel=-1;draw();
    sugT=setTimeout(async()=>{const my=++sugReq;
      try{const r=await getJSON(`https://nominatim.openstreetmap.org/search?format=json&limit=${loc.length>=4?2:5}&addressdetails=1&accept-language=${LANG}&q=${encodeURIComponent(q)}`);
        if(my!==sugReq||document.activeElement!==inp)return;items=loc.concat(r);draw()}catch{}},380)});
  inp.addEventListener('keydown',e=>{if(list.hidden)return;
    if(e.key==='ArrowDown'){e.preventDefault();sel=(sel+1)%items.length;draw()}
    else if(e.key==='ArrowUp'){e.preventDefault();sel=(sel-1+items.length)%items.length;draw()}
    else if(e.key==='Enter'&&sel>=0){e.preventDefault();pick(sel)}
    else if(e.key==='Escape'){items=[];draw()}});
  inp.addEventListener('blur',()=>setTimeout(()=>{items=[];draw()},180));
  list.addEventListener('mousedown',e=>{const li=e.target.closest('li');if(li){e.preventDefault();pick(+li.dataset.k)}});
}

/* ---------- veri kaynakları ---------- */
const OVP=['https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter','https://overpass.kumi.systems/api/interpreter'];
async function overpass(q){let err;for(const u of OVP){try{const c=new AbortController(),tm=setTimeout(()=>c.abort(),20000);
  const d=await getJSON(u,{method:'POST',body:new URLSearchParams({data:q}),signal:c.signal});clearTimeout(tm);return d}catch(e){err=e}}throw err}
async function fromOSM(R){
  const a=`(around:${R},${S.center.lat},${S.center.lon})`;
  const d=await overpass(`[out:json][timeout:25];(nwr[historic][name]${a};nwr[tourism=museum][name]${a};nwr[amenity=place_of_worship][name][~"^(wikidata|heritage)$"~"."]${a};);out center tags 400;`);
  return d.elements.map(e=>{const tg=e.tags||{},lat=e.lat??e.center?.lat,lon=e.lon??e.center?.lon;
    const name=[tg['name:tr']||tg.name,tg['name:en']||tg.name];
    if(lat==null||BAD.test(tg.name))return null;
    const ref=!!(tg.wikidata||tg.wikipedia||tg.heritage);let cat,kindKey;
    if(tg.tourism==='museum'){cat='museum';kindKey='museumK'}
    else if(tg.historic&&HIST[tg.historic]&&(!NOTABLE.has(tg.historic)||ref)){cat='hist';kindKey='h:'+tg.historic}
    else if(tg.amenity==='place_of_worship'&&ref){cat='hist';kindKey={muslim:'mosque',christian:'church',jewish:'synagogue'}[tg.religion]||'worship'}
    if(!cat)return null;
    return{id:'o'+e.type[0]+e.id,cat,kindKey,name,lat,lon,tags:tg,wiki:tg.wikipedia||'',wd:tg.wikidata}}).filter(Boolean);
}
async function fromWiki(R,lang){
  const d=await getJSON(`https://${lang}.wikipedia.org/w/api.php?action=query&format=json&origin=*&generator=geosearch&ggscoord=${S.center.lat}|${S.center.lon}&ggsradius=${Math.min(R,10000)}&ggslimit=500&prop=coordinates|pageimages|description&piprop=thumbnail&pithumbsize=200`);
  return Object.values(d.query?.pages||{}).filter(p=>p.coordinates).map(p=>{const cat=wikiCat((p.description||'')+' '+p.title);if(!cat)return null;
    return{id:'w'+lang+p.pageid,cat,kind:p.description||'',kindKey:p.description?null:(cat==='museum'?'museumK':'histPlace'),name:p.title,lat:p.coordinates[0].lat,lon:p.coordinates[0].lon,thumb:p.thumbnail?.source,wiki:lang+':'+p.title}}).filter(Boolean);
}
let EVJ=null;   // günlük konser listesi (events.json), GitHub Actions her gün yeniler
async function fromList(R){
  EVJ=EVJ||getJSON(NATIVE?'https://gezginharita.com/events.json':'./events.json',{cache:'no-cache'}).catch(e=>{EVJ=null;throw e});
  const d=await EVJ;if(!d.updated)return null;
  const day=$('#date').value||today();
  return (d.events||[]).filter(e=>e.ld===day&&dist(S.center.lat,S.center.lon,e.lat,e.lon)<=R*1.05).map(e=>({id:'t'+e.id,cat:'event',kind:e.g,kindKey:e.g?null:'concert',
    name:e.n,lat:e.lat,lon:e.lon,thumb:e.img,url:e.u,date:e.d,venue:e.v,info:''}));
}
async function fromTM(R){
  const key=store.get('tmKey','');if(!key)return fromList(R);
  const day=$('#date').value||today();
  const d=await getJSON(`https://app.ticketmaster.com/discovery/v2/events.json?apikey=${encodeURIComponent(key)}&latlong=${S.center.lat},${S.center.lon}&radius=${Math.max(5,Math.ceil(R/1000))}&unit=km&classificationName=music&startDateTime=${day}T00:00:00Z&endDateTime=${day}T23:59:59Z&size=100&sort=date,asc&locale=*`);
  return (d._embedded?.events||[]).map(e=>{const v=e._embedded?.venues?.[0]||{};const lat=+v.location?.latitude,lon=+v.location?.longitude;if(!lat)return null;
    const g=e.classifications?.[0]?.genre?.name;
    return{id:'t'+e.id,cat:'event',kind:g&&g!=='Undefined'?g:'',kindKey:g&&g!=='Undefined'?null:'concert',name:e.name,lat,lon,
      thumb:(e.images||[]).sort((a,b)=>a.width-b.width).find(i=>i.width>=200)?.url,url:e.url,date:e.dates?.start?.dateTime||e.dates?.start?.localDate,venue:v.name,info:e.info||e.pleaseNote||''}}).filter(Boolean);
}

let loadId=0;
async function load(note){
  const my=++loadId;S.started=true;clearRoute(true);$('#areaBtn').hidden=true;
  status(`<div class="spin"></div><p>${esc(S.place)} ${esc(t('around'))}</p>`);$('#list').innerHTML='';layer.clearLayers();$('#chips').innerHTML='';$('#routeBtn').hidden=true;
  renderWhere();loadWeather();
  const R=+$('#radius').value;
  if(areaCircle)areaCircle.remove();
  areaCircle=L.circle([S.center.lat,S.center.lon],{radius:R,color:'#7a2e1d',weight:1.5,fillOpacity:.04,interactive:false}).addTo(map);
  map.invalidateSize();map.fitBounds(areaCircle.getBounds(),{padding:[10,10]});
  const res=await Promise.allSettled([fromOSM(R),fromWiki(R,LANG),fromTM(R)]);if(my!==loadId)return;
  if(res[0].status==='rejected'){const a=savedArea();
    if(a){$('#radius').value=a.R;S.items=a.items.map(x=>(x.dc=dist(S.center.lat,S.center.lon,x.lat,x.lon),x));S.items.forEach(i=>REG.set(i.id,i));S.hasTM=false;
      areaCircle.setRadius(a.R);map.fitBounds(areaCircle.getBounds(),{padding:[10,10]});
      S.note=t('offlineSaved',fmtTs(a.ts));status('');$('#routeBtn').hidden=S.items.length<2;renderChips();render();return}
    if(!navigator.onLine&&res[1].status==='rejected'){status(`<h3>${esc(t('offline'))}</h3><p>${esc(t('offlineNone'))}</p>${recentHTML()}`);return}}
  let [osm,wiki,ev]=res.map(r=>r.status==='fulfilled'?r.value:[]);osm=osm||[];wiki=wiki||[];
  if(wiki.length<5){try{wiki=wiki.concat(await fromWiki(R,LANG==='en'?'tr':'en'))}catch{}}
  if(my!==loadId)return;
  const seenW=new Set(osm.map(o=>o.wiki&&o.wiki.toLowerCase())),seenN=new Set(osm.flatMap(o=>o.name.map(norm)));
  for(const w of wiki){const o=osm.find(o=>o.name.some(n=>norm(n)===norm(w.name)));if(o&&!o.thumb)o.thumb=w.thumb}
  wiki=wiki.filter((w,i,a)=>!seenW.has(w.wiki.toLowerCase())&&!seenN.has(norm(w.name))&&a.findIndex(x=>norm(x.name)===norm(w.name))===i);
  // aynı yerin başka dildeki maddesi (Ayasofya / Hagia Sophia): 50 m içinde zaten bir yer varsa ekleme
  {const kept=[...osm];wiki=wiki.filter(w=>{if(kept.some(k=>dist(k.lat,k.lon,w.lat,w.lon)<50))return false;kept.push(w);return true})}
  S.items=[...(ev||[]),...osm,...wiki].map(x=>(x.dc=dist(S.center.lat,S.center.lon,x.lat,x.lon),x)).filter(x=>x.dc<=R*1.05);
  S.items.forEach(i=>REG.set(i.id,i));
  S.hasTM=ev!==null&&res[2].status==='fulfilled';
  const nx=[1000,3000,5000,10000,20000].find(x=>x>R);
  if(S.items.filter(i=>i.cat!=='event').length<5&&nx&&res[0].status==='fulfilled'){$('#radius').value=nx;return load(t('widened',fmtD(R),fmtD(nx)))}
  S.note=[note,res[0].status==='rejected'?t('osmFail'):'',S.me&&!fromMe()?t('distFromYou'):''].filter(Boolean).join(' ');
  status(S.items.length?'':`<h3>${esc(t('empty'))}</h3><p>${esc(t('emptyD'))}</p>`);
  if(res[0].status==='fulfilled'&&S.items.length)saveArea(R);
  $('#routeBtn').hidden=S.items.filter(i=>i.cat!=='event').length<2;
  renderChips();render();
}

/* ---------- hava durumu (Open-Meteo, anahtarsız) ---------- */
const WX=[[[0],'☀️','wxClear'],[[1,2],'🌤️','wxPartly'],[[3],'☁️','wxCloudy'],[[45,48],'🌫️','wxFog'],[[51,53,55,56,57],'🌦️','wxDrizzle'],
 [[61,63,65,66,67,80,81,82],'🌧️','wxRain'],[[71,73,75,77,85,86],'❄️','wxSnow'],[[95,96,99],'⛈️','wxStorm']];
const wxInfo=c=>{const r=WX.find(([cs])=>cs.includes(c));return r?{ico:r[1],key:r[2]}:{ico:'🌡️',key:''}};
let wxId=0;
async function loadWeather(){
  const my=++wxId,o=S.center;S.wx=null;S.wxOff=false;renderWx();
  try{const d=await getJSON(`https://api.open-meteo.com/v1/forecast?latitude=${o.lat.toFixed(3)}&longitude=${o.lon.toFixed(3)}&current=temperature_2m,weather_code,precipitation&hourly=precipitation_probability&forecast_hours=3&timezone=auto`);
    if(my!==wxId)return;const c=d.current||{},code=+c.weather_code,pp=Math.max(0,...(d.hourly?.precipitation_probability||[]).filter(Number.isFinite));
    S.wx={temp:Math.round(c.temperature_2m),code,pp,wet:code>=51||c.precipitation>0.1||pp>=60};
    renderWx();if(S.wx.wet&&S.items.length)render()}
  catch{if(my===wxId){S.wx=null;renderWx()}}
}
const wetNow=()=>!!S.wx?.wet&&!S.wxOff;
function renderWx(){
  const box=$('#wx'),w=S.wx;if(!w){box.hidden=true;box.innerHTML='';return}
  const i=wxInfo(w.code),where=S.me&&fromMe()?t('wxHere'):S.place;
  const msg=w.wet?(S.wxOff?t('wxWetOff'):t('wxWet')):t('wxDry');
  box.className='wx'+(w.wet?' wet':'');box.hidden=false;
  box.innerHTML=`<span class="wi" aria-hidden="true">${i.ico}</span><span><b>${esc(w.temp)}°</b> ${esc(i.key?t(i.key):'')}<small>${esc(where)}${w.pp?` · ${esc(t('wxPP',w.pp))}`:''}</small></span><span class="wm">${esc(msg)}</span>${w.wet?`<button class="sec" id="wxToggle">${esc(S.wxOff?t('wxMuseumsFirst'):t('wxNormal'))}</button>`:''}`;
}

/* ---------- keşif listesi ---------- */
function renderWhere(){if(S.center)$('#where').textContent=`${S.me&&fromMe()?t('youAt'):t('searched')} ${S.place}`}
function renderChips(){
  const cnt={};S.items.forEach(i=>cnt[i.cat]=(cnt[i.cat]||0)+1);
  $('#chips').innerHTML=['all','hist','museum','event'].map(k=>`<button class="chip" data-f="${k}" aria-pressed="${S.filter===k}">${k==='all'?'':`<i style="background:${CAT[k].c}"></i>`}${esc(t(k))} <b>${k==='all'?S.items.length:cnt[k]||0}</b></button>`).join('');
}
const rowHTML=(i,sub2)=>{const c=CAT[i.cat],d=dFrom(i);const sub=(typeof sub2==='string'&&sub2)||(i.cat==='event'?[fmtDate(i.date),i.venue].filter(Boolean).join(' · '):kindOf(i));
  return `<li data-q="${esc(Array.isArray(i.name)?i.name.join(' '):i.name||'')}"><button class="item" data-id="${esc(i.id)}"><span class="ic" style="background:${c.c}">${i.thumb?`<img loading="lazy" alt="" src="${esc(i.thumb)}">`:svg(c.p)}${isFav(i.id)?'<span class="fav-dot">♥</span>':''}${VIS.has(i.id)?'<span class="ok-dot">✓</span>':''}</span>
  <span><span class="t">${esc(nameOf(i))}</span><span class="s">${esc(sub)}</span>${ohBadge(i)}${mkBadge(i)}</span>${d==null?'<span></span>':`<span class="d">${fmtD(d)}<small>${esc(howLong(d))}</small></span>`}</button></li>`};
/* liste içi arama (müzeler, kategoriler, il/ülke rehberleri) */
let SFQ='';const fold=s=>norm(s).replace(/[çğıöşü]/g,c=>'cgiosu'['çğıöşü'.indexOf(c)]);
const sfHTML=cap=>`<div class="sfwrap"><input class="sfilter" type="search" enterkeyhint="search" autocomplete="off" data-sf="${cap||0}" value="${esc(SFQ)}" placeholder="${esc(t('sfPh'))}" aria-label="${esc(t('sfPh'))}"></div>`;
function sfRun(){const inp=$('#sheetBody .sfilter');if(!inp)return;const q=fold(inp.value),cap=+inp.dataset.sf||0;let k=0,n=0;
  for(const li of $$('#sheetBody .gl > li')){const ok=q?fold(li.textContent+' '+(li.dataset.q||'')).includes(q):(!cap||k<cap);li.hidden=!ok;k++;if(ok)n++}
  const e=$('#sheetBody .sfempty');if(e)e.hidden=!(q&&!n);const m=$('#sheetBody .catmore');if(m)m.hidden=!!q}
document.addEventListener('input',e=>{if(e.target.matches?.('.sfilter')){SFQ=e.target.value;sfRun()}});
const indoor=(a,b)=>wetNow()?(b.cat==='museum')-(a.cat==='museum'):0;
const sorted=list=>list.sort(S.sort==='top'?(a,b)=>indoor(a,b)||score(b)-score(a)||dFrom(a)-dFrom(b):(a,b)=>indoor(a,b)||dFrom(a)-dFrom(b));
function render(){
  const list=sorted(S.items.filter(i=>S.filter==='all'||i.cat===S.filter));
  layer.clearLayers();
  layer.addLayers?layer.addLayers(list.map(mk)):list.forEach(i=>layer.addLayer(mk(i)));
  let html=S.note?`<li class="note">${esc(S.note)}</li>`:'';
  if(S.items.length&&(S.filter==='event'||S.filter==='all')&&!S.items.some(i=>i.cat==='event'))html+=eventHelp(S.filter==='all');
  html+=list.slice(0,250).map(rowHTML).join('');
  $('#list').innerHTML=html;
}
const mk=i=>L.marker([i.lat,i.lon],{icon:pinIcon(CAT[i.cat].c,VIS.has(i.id)),title:nameOf(i)}).on('click',()=>openItem(i.id));
function fmtDate(s){if(!s)return'';const d=new Date(s.length===10?s+'T12:00':s);
  return d.toLocaleString(LOC(),{day:'numeric',month:'long',weekday:'short',...(s.length>10?{hour:'2-digit',minute:'2-digit'}:{})})}
function eventHelp(compact){
  const day=$('#date').value||today(),city=(S.place.split(',').pop()||S.place).trim(),q=encodeURIComponent(city);
  const dTxt=new Date(day+'T12:00').toLocaleDateString(LOC(),{day:'numeric',month:'long'});
  if(compact)return `<li class="note">${esc(S.hasTM?t('noConcert',dTxt):t('seeConcertTab'))}</li>`;
  return `<li class="status"><h3>${esc(t('concertsOn',dTxt))}</h3><p>${esc(S.hasTM?t('noTMhere'):t('noTM'))}</p>
  <div class="links"><a href="https://www.biletix.com/search/TURKIYE/tr?searchq=${q}" target="_blank" rel="noopener">Biletix · ${esc(city)}</a>
  <a href="https://www.bubilet.com.tr/arama?q=${q}" target="_blank" rel="noopener">Bubilet · ${esc(city)}</a>
  <a href="https://www.passo.com.tr/tr/arama?query=${q}" target="_blank" rel="noopener">Passo · ${esc(city)}</a>
  <a href="https://www.google.com/search?q=${encodeURIComponent(city+' '+t('concertWord')+' '+dTxt)}" target="_blank" rel="noopener">Google · ${esc(city)} ${esc(dTxt)}</a></div></li>`;
}

/* ---------- otomatik rota ---------- */
function buildRoute(){
  const o=S.me&&fromMe()?S.me:S.center;
  const R=+$('#radius').value,reach=Math.max(1500,Math.min(R,4000));
  let pool=S.items.filter(i=>i.cat!=='event'&&!VIS.has(i.id)&&dd(o,i)<=reach);
  if(pool.length<2)pool=S.items.filter(i=>i.cat!=='event'&&dd(o,i)<=reach);
  pool=pool.sort((a,b)=>indoor(a,b)||score(b)-score(a)||dd(o,a)-dd(o,b)).slice(0,8);
  if(pool.length<2){toast(t('routeNone'));return}
  const path=[];let cur=o,left=[...pool];
  while(left.length){left.sort((a,b)=>dd(cur,a)-dd(cur,b));cur=left.shift();path.push(cur)}
  // 2-opt iyileştirme
  const len=p=>p.reduce((s,x,k)=>s+dd(k?p[k-1]:o,x),0);let best=path,improved=true;
  while(improved){improved=false;for(let a=0;a<best.length-1;a++)for(let b=a+1;b<best.length;b++){const n=[...best.slice(0,a),...best.slice(a,b+1).reverse(),...best.slice(b+1)];if(len(n)+1<len(best)){best=n;improved=true}}}
  const m=len(best)*1.25,visit=best.reduce((s,x)=>s+(x.cat==='museum'?45:15),0),mins=Math.round(m/1000/4.5*60+visit);
  S.route={o,stops:best,m,mins};drawRoute();renderRoute();
  document.getElementById('routeBox').scrollIntoView({behavior:RM?'auto':'smooth',block:'nearest'});
}
function drawRoute(){
  routeLayer.clearLayers();if(!S.route)return;const {o,stops}=S.route;
  const pts=[[o.lat,o.lon],...stops.map(s=>[s.lat,s.lon])];
  L.polyline(pts,{color:'#7a2e1d',weight:5,opacity:.85,dashArray:'2 10',lineCap:'round'}).addTo(routeLayer);
  stops.forEach((s,k)=>L.marker([s.lat,s.lon],{icon:L.divIcon({className:'',html:`<div class="rnum">${k+1}</div>`,iconSize:[28,28],iconAnchor:[14,14]}),zIndexOffset:900}).on('click',()=>openItem(s.id)).addTo(routeLayer));
  map.fitBounds(L.latLngBounds(pts),{padding:[30,30]});
}
function clearRoute(silent){S.route=null;routeLayer.clearLayers();if(!silent)renderRoute();else $('#routeBox').innerHTML=''}
function renderRoute(){
  const box=$('#routeBox');if(!S.route){box.innerHTML='';return}
  const {o,stops,m,mins}=S.route;
  const url=`https://www.google.com/maps/dir/?api=1&travelmode=walking&origin=${o.lat},${o.lon}&destination=${stops.at(-1).lat},${stops.at(-1).lon}${stops.length>1?`&waypoints=${encodeURIComponent(stops.slice(0,-1).map(s=>`${s.lat},${s.lon}`).join('|'))}`:''}`;
  let prev=o;
  box.innerHTML=`<div class="rbox"><h3>${esc(t('routeT'))}</h3><p class="sum">${esc(t('routeSum',stops.length,fmtD(m),t('hrs',Math.floor(mins/60),mins%60)))}</p><p class="hint">${esc(t('routeHint'))}</p>
   <ol>${stops.map(s=>{const leg=dd(prev,s)*1.25;prev=s;return `<li><button data-open="${esc(s.id)}">${esc(nameOf(s))}<small>+${fmtD(leg)}</small></button></li>`}).join('')}</ol>
   <div class="actions" style="margin-top:0"><a href="${url}" target="_blank" rel="noopener">${esc(t('routeOpen'))}</a><button class="sec" id="routeAdd">${esc(t('routeAddAll'))}</button><button class="sec" id="routeClear">${esc(t('routeClear'))}</button></div></div>`;
}

/* ---------- Vikipedi ---------- */
async function wikiSummary(lang,title){
  try{const w=await getJSON(`https://${lang}.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.replace(/ /g,'_'))}`);w._lang=lang;return w}catch{return null}}
async function wikiFind(lang,q){
  try{const d=await getJSON(`https://${lang}.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(q)}&srlimit=1&format=json&origin=*`);
    const h=d.query?.search?.[0];return h?wikiSummary(lang,h.title):null}catch{return null}}
async function wikiLangLink(from,title){
  try{const d=await getJSON(`https://${from}.wikipedia.org/w/api.php?action=query&prop=langlinks&lllang=${LANG}&redirects=1&format=json&origin=*&titles=${encodeURIComponent(title)}`);
    const pg=Object.values(d.query?.pages||{})[0];return pg?.langlinks?.[0]?.['*']||null}catch{return null}}
async function wikidataLinks(q){try{const d=await getJSON(`https://www.wikidata.org/wiki/Special:EntityData/${q}.json`);const e=d.entities[q];
  return{tr:e.sitelinks?.trwiki?.title,en:e.sitelinks?.enwiki?.title,own:e.sitelinks?.[LANG+'wiki']?.title,desc:e.descriptions?.[LANG]?.value||e.descriptions?.en?.value}}catch{return null}}
async function summaryFor(i){
  if(i.guide){
    const enT=i.wen||(Array.isArray(i.name)?i.name[1]:nameOf(i)),world=/^w-/.test(i.guide);
    if(LANG!=='tr'&&LANG!=='en'){ // önce İngilizce/Türkçe maddeyi bul, oradan seçilen dildeki karşılığına geç
      let b=await wikiSummary('en',enT);if(!b?.extract&&i.wtr)b=await wikiSummary('tr',i.wtr);
      const own=b?.extract?await wikiLangLink(b._lang,b.titles?.canonical||b.title):null;
      const w=own?await wikiSummary(LANG,own):null;if(w?.extract)return{w};if(b?.extract&&b.type!=='disambiguation')return{w:b}}
    let w=LANG==='tr'&&i.wtr?await wikiSummary('tr',i.wtr):null;
    if(world){if(!w?.extract)w=await wikiSummary('en',enT);return{w}}
    const wl=LANG==='tr'?'tr':'en';
    if(!w?.extract)w=await wikiSummary(wl,nameOf(i));if(!w||w.type==='disambiguation'||!w.extract)w=await wikiFind(wl,nameOf(i));return{w}}
  let lang,title,desc='';
  if(i.wd){const l=await wikidataLinks(i.wd);if(l){if(l.own){lang=LANG;title=l.own}else if(l.tr||l.en){const pre=LANG==='tr'?'tr':'en';lang=l[pre]?pre:(pre==='tr'?'en':'tr');title=l[lang]}desc=l.desc||''}}
  if(!title&&i.wiki){const m=/^([a-z-]+):(.+)$/.exec(i.wiki);if(m){lang=m[1];title=m[2]}}
  const w=title?await wikiSummary(lang,title):null;return{w,desc};
}
async function gallery(w){
  const title=w?.titles?.canonical;if(!title)return[];
  try{const d=await getJSON(`https://${w._lang||LANG}.wikipedia.org/api/rest_v1/page/media-list/${encodeURIComponent(title)}`);
    return (d.items||[]).filter(x=>x.type==='image'&&x.srcset?.length&&!/\.svg/i.test(x.title||'')&&!/logo|icon|map|harita|flag|bayrak|locator/i.test(x.title||''))
      .map(x=>{const u=x.srcset[0].src;return u.startsWith('//')?'https:'+u:u}).slice(0,8)}catch{return[]}
}

/* ---------- videolar: Wikimedia Commons (özgür lisanslı) ----------
   Yerin Commons kategorisi (Vikidata P373) ve alt kategorilerinde video aranır; başlığında yerin adı
   geçmeyenler atılır (ör. Kolezyum kategorisindeki geçit töreni videoları). Kategori yoksa başlıkta ada göre aranır. */
const VIDC=new Map();
const vnorm=s=>String(s||'').toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/ı/g,'i').replace(/[^\p{L}\p{N}]/gu,'');
const plainTxt=h=>{const d=document.createElement('div');d.innerHTML=String(h||'');return d.textContent.replace(/\s+/g,' ').trim()};
async function videosFor(i,w){
  const q=i.wd||i.qid||w?.wikibase_item||'',key=q||('n:'+nameOf(i));
  if(VIDC.has(key))return VIDC.get(key);
  const LK='gz-vid-'+key;try{const c=JSON.parse(store.get(LK,'null'));if(c&&Date.now()-c.ts<7*864e5){const p=Promise.resolve(c.v);VIDC.set(key,p);return p}}catch{}
  let hata=false;
  const pr=(async()=>{
    const names=new Set([...(Array.isArray(i.name)?i.name:[i.name]),i.wen,i.wtr,w?.title,w?.titles?.normalized].filter(Boolean).map(vnorm).filter(n=>n.length>=4));
    let cat=null;
    if(q){try{const d=await getJSON(`https://www.wikidata.org/w/api.php?action=wbgetclaims&entity=${encodeURIComponent(q)}&property=P373&format=json&origin=*`);
      cat=d.claims?.P373?.[0]?.mainsnak?.datavalue?.value||null}catch{hata=true}}
    if(cat&&vnorm(cat).length>=4)names.add(vnorm(cat));
    if(!names.size)return[];
    const search=async sq=>{const u=new URLSearchParams({action:'query',format:'json',origin:'*',generator:'search',gsrnamespace:'6',gsrlimit:'24',gsrsearch:sq,
      prop:'videoinfo|coordinates',coprimary:'all',colimit:'max',viprop:'url|size|mediatype|derivatives|extmetadata',viurlwidth:'640',viextmetadatafilter:'Artist|LicenseShortName|LicenseUrl|ObjectName|NonFree'});
      try{const d=await getJSON('https://commons.wikimedia.org/w/api.php?'+u);return Object.values(d.query?.pages||{})}catch(e){hata=true;throw e}};
    const ok=p=>{const v=p.videoinfo?.[0];if(!v||v.mediatype!=='VIDEO'||!v.thumburl)return false;
      const m=v.extmetadata||{};if(String(m.NonFree?.value||'').toLowerCase()==='true'||!m.LicenseShortName?.value)return false;
      const dur=+v.duration||0;if(dur<4||dur>900)return false;const tt=vnorm(p.title);
      if(/\b(interview|about|speech|lecture|conference|press|röportaj|konferans|konuşma|vortrag|entretien)\b/i.test(p.title))return false;
      return[...names].some(n=>tt.includes(n))};
    // yedek (başlık) aramasında aynı adlı başka yerleri ele: çekim yeri 5 km'den yakın ya da başlıkta şehir/ülke adı
    const g=i.guide&&findG(i.guide),ctx=new Set([...(g?(isW(g)?[g.n[0],g.n[1],regionName(g.iso)]:[g.il,...(g.n||[]),'turkey','türkiye','turkiye']):[]),...String(S.place||'').split(/[,·]/)].filter(Boolean).map(vnorm).filter(n=>n.length>=4));
    const near=p=>(p.coordinates||[]).some(c=>dist(i.lat,i.lon,c.lat,c.lon)<5000)||[...ctx].some(n=>vnorm(p.title).includes(n));
    let res=[];
    if(cat){try{res=(await search(`filetype:video deepcat:"${cat.replace(/"/g,'')}"`)).filter(ok)}catch{}
      if(!res.length){try{res=(await search(`filetype:video incategory:"${cat.replace(/"/g,'')}"`)).filter(ok)}catch{}}}
    if(!res.length){const n=i.wen||w?.title||(Array.isArray(i.name)?i.name[1]:i.name);
      if(n&&vnorm(n).length>=5){try{res=(await search(`filetype:video intitle:"${String(n).replace(/"/g,'')}"`)).filter(p=>ok(p)&&near(p))}catch{}}}
    return res.sort((a,b)=>(b.videoinfo[0].height>=720)-(a.videoinfo[0].height>=720)||(a.videoinfo[0].duration-b.videoinfo[0].duration)).slice(0,4).map(p=>{
      const v=p.videoinfo[0],m=v.extmetadata||{},der=v.derivatives||[];
      const pick=(re,max)=>der.filter(x=>re.test(x.type||'')&&(x.height||0)<=max).sort((a,b)=>(b.height||0)-(a.height||0))[0];
      const srcs=[pick(/webm/,720),pick(/mp4|quicktime/,720)].filter(Boolean).map(x=>({src:x.src,type:x.type}));
      if(!srcs.length)srcs.push({src:v.url,type:''});
      return{title:plainTxt(m.ObjectName?.value)||p.title.replace(/^File:/,'').replace(/\.[a-z0-9]+$/i,''),poster:v.thumburl,page:v.descriptionurl,
        author:plainTxt(m.Artist?.value).slice(0,70),lic:plainTxt(m.LicenseShortName?.value),licUrl:m.LicenseUrl?.value||'',dur:Math.round(+v.duration||0),srcs}})
  })().then(v=>{if(!hata)store.set(LK,JSON.stringify({ts:Date.now(),v}));return v}).catch(()=>[]);
  VIDC.set(key,pr);return pr;
}
const mmss=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
function videosHTML(vs){
  const safe=u=>/^https:\/\//.test(u||'')?u:'';
  return `${vs.map(v=>`<figure class="vid"><video controls preload="none" playsinline poster="${esc(safe(v.poster))}">${v.srcs.filter(x=>safe(x.src)).map(x=>`<source src="${esc(x.src)}"${x.type?` type='${esc(x.type)}'`:''}>`).join('')}</video>
    <figcaption><b>${esc(v.title)}</b> · ${mmss(v.dur)}<br>${esc(t('video'))}: ${safe(v.page)?`<a href="${esc(v.page)}" target="_blank" rel="noopener">${esc(v.author||'Wikimedia Commons')}</a>`:esc(v.author||'Wikimedia Commons')} · ${safe(v.licUrl)?`<a href="${esc(v.licUrl)}" target="_blank" rel="noopener license">${esc(v.lic)}</a>`:esc(v.lic)}</figcaption></figure>`).join('')}`;
}
/* YouTube: her gece tools/youtube.mjs ile bulunan videolar yt/<rehber>.json içinde.
   Kullanıcı dokunana kadar YouTube hiç yüklenmez (yalnızca küçük resim); oynatıcı youtube-nocookie.com'dan gelir. */
const YTC=new Map();
const ytLoad=gid=>{if(!YTC.has(gid))YTC.set(gid,getJSON(`${NATIVE?'https://gezginharita.com/':''}yt/${encodeURIComponent(gid)}.json`).catch(()=>({})));return YTC.get(gid)};
async function ytFor(i){if(!i.guide)return[];const d=await ytLoad(i.guide),k=i.qid||(Array.isArray(i.name)?i.name[0]:i.name);
  return(d?.[k]?.v||[]).filter(v=>/^[\w-]{11}$/.test(v[0]))}
const ytHTML=v=>`<figure class="vid"><button type="button" class="ytf" data-yt="${esc(v[0])}" aria-label="${esc(t('play'))}: ${esc(v[1])}">
  <img src="https://i.ytimg.com/vi/${esc(v[0])}/hqdefault.jpg" alt="" loading="lazy" decoding="async"><span class="ytplay" aria-hidden="true"></span></button>
  <figcaption><b>${esc(v[1])}</b>${v[3]?` · ${mmss(v[3])}`:''}<br>YouTube · ${esc(v[2])}</figcaption></figure>`;
function ytStopAll(){document.querySelectorAll('#sheet iframe.ytif').forEach(f=>{const id=f.dataset.yt,b=document.createElement('button');
  b.type='button';b.className='ytf';b.dataset.yt=id;b.innerHTML=`<img src="https://i.ytimg.com/vi/${esc(id)}/hqdefault.jpg" alt=""><span class="ytplay" aria-hidden="true"></span>`;f.replaceWith(b)})}
document.addEventListener('click',e=>{const b=e.target.closest('.ytf');if(!b)return;const id=b.dataset.yt;if(!/^[\w-]{11}$/.test(id))return;
  stopSpeak();document.querySelectorAll('#sheet video').forEach(v=>v.pause());
  if(NATIVE){window.open(`https://www.youtube.com/watch?v=${id}`,'_blank');return}   // uygulama içinde YouTube uygulamasında aç
  ytStopAll();const f=document.createElement('iframe');f.className='ytif';f.dataset.yt=id;
  f.src=`https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&playsinline=1&hl=${LANG}`;
  f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.title='YouTube';
  b.replaceWith(f)});
/* Gezgin'in kendi tanıtım videoları (dikey, Türkçe seslendirme): rehber + yer adı → dosya */
const GVID={'istanbul|Ayasofya':{f:'ayasofya',en:'ayasofya-en',t:['Ayasofya','Hagia Sophia']}};
{const v=(f,tr,en,keys)=>{for(const k of keys)GVID[k]={f,en:f.endsWith('-en')?f:f+'-en',t:[tr,en]}};
v('topkapi','Topkapı Sarayı','Topkapı Palace',['istanbul|Topkapı Sarayı']);
v('kapadokya','Kapadokya','Cappadocia',['kapadokya|Göreme Açık Hava Müzesi','kapadokya|Uçhisar Kalesi','kapadokya|Derinkuyu Yeraltı Şehri','kapadokya|Kaymaklı Yeraltı Şehri','kapadokya|Zelve Açık Hava Müzesi','kapadokya|Paşabağları']);
v('efes','Efes','Ephesus',['efes|Efes Antik Kenti','efes|Celsus Kütüphanesi']);
v('pamukkale','Pamukkale','Pamukkale',['pamukkale|Hierapolis','pamukkale|Hierapolis Tiyatrosu','pamukkale|Antik Havuz']);
v('gobeklitepe','Göbeklitepe','Göbekli Tepe',['sanliurfa|Göbeklitepe']);
v('sumela','Sümela Manastırı','Sümela Monastery',['trabzon|Sümela Manastırı']);
v('mardin','Mardin','Mardin',['mardin|Zinciriye Medresesi','mardin|Deyrulzafaran Manastırı','mardin|Kasımiye Medresesi','mardin|Mardin Ulu Camii']);
v('safranbolu','Safranbolu','Safranbolu',['safranbolu|Cinci Hanı']);
/* rehberde olmayan yerler: koordinat + yarıçap + adlar */
const at=(f,tr,en,lat,lon,r,n)=>{GVID['@'+f]={f,en:f+'-en',t:[tr,en],at:[lat,lon,r,n]}};
at('nemrut','Nemrut Dağı','Mount Nemrut',37.9806,38.7406,1500,['Nemrut Dağı','Mount Nemrut','Nemrut Dağı Milli Parkı']);
at('ani','Ani','Ani',40.5075,43.5728,1600,['Ani','Ani Ören Yeri','Ani Arkeolojik Alanı','Ani Archaeological Site']);
at('safranbolu','Safranbolu','Safranbolu',41.2432,32.6930,700,['Safranbolu']);
at('mardin','Mardin','Mardin',37.3129,40.7350,900,['Mardin','Eski Mardin'])}
// Rehber kartı dışındaki kartlar (dünya verisi, keşfet, arama) için: aynı ad ya da alanın içinde kalan yer
const GVR={'istanbul|Ayasofya':120,'istanbul|Topkapı Sarayı':350,'efes|Efes Antik Kenti':1600,'efes|Celsus Kütüphanesi':150,'pamukkale|Hierapolis':900,'pamukkale|Hierapolis Tiyatrosu':200,'pamukkale|Antik Havuz':150,'sanliurfa|Göbeklitepe':600,'kapadokya|Göreme Açık Hava Müzesi':400,'kapadokya|Uçhisar Kalesi':300,'kapadokya|Derinkuyu Yeraltı Şehri':400,'kapadokya|Kaymaklı Yeraltı Şehri':400,'kapadokya|Zelve Açık Hava Müzesi':500,'kapadokya|Paşabağları':400};
let GVP=null;
/* gece görevinin eklediği videolar: video/liste.json → [{f,en,t:[tr,en],at:[lat,lon,r,[adlar]]}] */
const GVL=fetch(`${NATIVE?'https://gezginharita.com/':''}video/liste.json?d=${Math.floor(Date.now()/36e5)}`).then(r=>r.ok?r.json():[]).then(l=>{for(const v of l||[])if(v&&v.f&&v.at&&!GVID['@'+v.f])GVID['@'+v.f]={f:v.f,en:v.en||v.f+'-en',t:v.t,at:v.at};GVP=null}).catch(()=>{});const gvNorm=x=>String(x||'').toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9ıçşğüö]+/g,'');
const gvPlaces=()=>GVP||(GVP=Object.keys(GVID).map(k=>{const A=GVID[k].at;if(A)return{k,lat:A[0],lon:A[1],r:A[2],n:A[3].map(gvNorm)};const[gid,tr]=k.split('|'),g=GUIDES.find(x=>x.id===gid),p=g&&g.p.find(x=>x[0]===tr);return p&&{k,lat:p[3],lon:p[4],r:GVR[k]||200,n:[gvNorm(p[0]),gvNorm(p[1])]}}).filter(Boolean));
const gvFor=i=>{const nm=Array.isArray(i.name)?i.name:[i.name];
  if(i.guide){const v=GVID[`${i.guide}|${nm[0]}`];if(v)return v}
  if(i.cat==='event'||i.lat==null)return null;
  const ns=nm.concat(i.tags?.name||[],i.tags?.['name:en']||[]).map(gvNorm).filter(Boolean);let best=null,bd=1e9;
  for(const q of gvPlaces()){const d=dist(i.lat,i.lon,q.lat,q.lon);if(ns.some(n=>q.n.includes(n))&&d<20000)return GVID[q.k];if(d<=q.r&&d<bd){bd=d;best=q}}
  return best&&GVID[best.k]};
const gvHTML=v=>{const f=LANG!=='tr'&&v.en?v.en:v.f,b=`${NATIVE?'https://gezginharita.com/':''}video/${f}`;
  return `<figure class="vid gv"><video controls preload="none" playsinline poster="${b}.jpg"><source src="${b}.mp4" type="video/mp4"></video>
  <figcaption><b>${esc(t('gvLabel'))}</b><br>${esc(L2(v.t))}</figcaption></figure>`};
/* video bölümü: önce Gezgin videosu, sonra YouTube, sonra Commons; hangisi önce gelirse bölüm onunla açılır */
function vidAdd(i,html,first){if($('#sheet').dataset.cur!=='item:'+i.id||!html)return;const box=$('#vidBox');if(!box)return;
  if(!box.firstChild)box.innerHTML=`<h4>${esc(t('videos'))}</h4><div class="vids"></div>`;
  const row=box.querySelector('.vids'),gv=row.querySelector('.gv');
  if(first&&gv)gv.insertAdjacentHTML('afterend',html);else row.insertAdjacentHTML(first?'afterbegin':'beforeend',html)}
const ytURL=i=>{const g=i.guide&&findG(i.guide),ctx=g?(isW(g)?gName(g):(g.il||L2(g.n))):'';return`https://www.youtube.com/results?search_query=${encodeURIComponent([nameOf(i),ctx].filter(Boolean).join(' '))}`};

/* ---------- sesli rehber ---------- */
const TTS='speechSynthesis' in window&&'SpeechSynthesisUtterance' in window;
let ttsId=null;
const ttsVoice=l=>{const vs=speechSynthesis.getVoices();
  return vs.find(v=>v.lang.toLowerCase().startsWith(l)&&v.localService)||vs.find(v=>v.lang.toLowerCase().startsWith(l))||null};
const ttsBtn=i=>TTS||i._sayTitle?`<button class="sec" data-speak="${esc(i.id)}" aria-pressed="false">${esc(t('listen'))}</button>`:'';
const SESAPI='https://gezgin-api.gezginharita.workers.dev/dinle';
let ttsAudio=null,ttsHazir=false;
function ttsMark(on){$$('[data-speak]').forEach(b=>{const p=on&&b.dataset.speak===ttsId;b.className=p?'on':'sec';b.setAttribute('aria-pressed',String(p));
  b.textContent=p?(ttsHazir?t('stopListen'):(LANG==='tr'?'Ses hazırlanıyor…':'Preparing audio…')):t('listen')})}
function stopSpeak(){ttsId=null;if(ttsAudio){ttsAudio.pause();ttsAudio.src='';ttsAudio=null}if(TTS)speechSynthesis.cancel();ttsMark(false)}
function speakTarayici(id,text,lang){
  const l=lang||LANG,ul=(LANGS[l]||LANGS.en)[1];
  if(!TTS){ttsId=null;ttsMark(false);return}
  speechSynthesis.cancel();ttsId=id;ttsHazir=true;
  const v=ttsVoice(l);if(!v&&speechSynthesis.getVoices().length)toast(t('noVoice'));
  // Uzun metinler bazı tarayıcılarda yarıda kesildiği için cümle cümle okunur
  const parts=text.match(/[^.!?…]+[.!?…]*\s*/g)||[text];
  parts.forEach((p,k)=>{const u=new SpeechSynthesisUtterance(p.trim());u.lang=ul;if(v)u.voice=v;u.rate=.95;
    if(k===parts.length-1)u.onend=()=>{if(ttsId===id){ttsId=null;ttsMark(false)}};
    u.onerror=e=>{if(e.error!=='interrupted'&&e.error!=='canceled'&&ttsId===id){ttsId=null;ttsMark(false)}};
    speechSynthesis.speak(u)});
  ttsMark(true);
}
/* Sesli rehber: önce doğal ses (Gemini, sunucuda bir kez üretilip saklanır), olmazsa tarayıcının sesi */
function speak(id,text,lang){
  if(ttsId===id)return stopSpeak();
  stopSpeak();
  const i=REG.get(id);
  if(!i?._sayTitle)return speakTarayici(id,text,lang);
  ttsId=id;ttsHazir=false;ttsMark(true);
  const a=new Audio(`${SESAPI}?dil=${encodeURIComponent(i._sayLang||LANG)}&baslik=${encodeURIComponent(i._sayTitle)}&ad=${encodeURIComponent(nameOf(i))}`);
  a.preload='auto';ttsAudio=a;
  let bitti=false;const yedek=()=>{if(bitti||ttsId!==id)return;bitti=true;if(ttsAudio===a)ttsAudio=null;speakTarayici(id,text,lang)};
  const zaman=setTimeout(yedek,45000);
  a.addEventListener('playing',()=>{clearTimeout(zaman);bitti=true;ttsHazir=true;if(ttsId===id)ttsMark(true)});
  a.addEventListener('ended',()=>{if(ttsId===id){ttsId=null;ttsAudio=null;ttsMark(false)}});
  a.addEventListener('error',()=>{clearTimeout(zaman);yedek()});
  a.play().catch(()=>{clearTimeout(zaman);yedek()});
}
if(TTS){speechSynthesis.getVoices();addEventListener('pagehide',stopSpeak)}

/* ---------- detay kartı ---------- */
function notesFrom(i){const g=i.tags||{},n=[],add=(k,v)=>v&&n.push([t(k),v]);const d=dFrom(i);
  add('type',kindOf(i));if(d!=null)add(S.me?'distYou':'distC',`${fmtD(d)} · ${howLong(d)}`);
  if(i.cat==='event'){add('date',fmtDate(i.date));add('venue',i.venue)}
  if(i.guide)add('note',L2(i.note));
  add('built',g.start_date||g.construction_date);add('period',g['historic:civilization']||g['historic:period']);add('architect',g.architect);
  add('heritage',g.heritage?t('heritageV'):'');
  if(i.cat==='event'){add('hours',g.opening_hours);add('entry',g.fee==='no'?t('free'):g.fee==='yes'?t('paid'):g.charge||'')}
  add('address',[g['addr:street'],g['addr:housenumber'],g['addr:district']||g['addr:suburb']].filter(Boolean).join(' '));add('phone',g.phone||g['contact:phone']);
  return n}
const favBtn=i=>`<button class="${isFav(i.id)?'on':'sec'}" data-fav="${esc(i.id)}">${esc(isFav(i.id)?t('inFav'):t('addFav'))}</button>`;
const visBtn=i=>`<button class="${VIS.has(i.id)?'ok':'sec'}" data-vis="${esc(i.id)}">${esc(VIS.has(i.id)?t('visitedOn'):t('visitedOff'))}</button>`;
function nearbyOf(i){
  const pool=i.guide&&findG(i.guide)?GP(findG(i.guide)):S.items;
  return pool.filter(x=>x.id!==i.id&&x.cat!=='event').map(x=>({x,d:dd(i,x)})).filter(o=>o.d<5000).sort((a,b)=>a.d-b.d).slice(0,6);
}
async function openItem(id){
  stopSpeak();
  const i=REG.get(id)||FAVS.find(f=>f.id===id);if(!i)return;REG.set(i.id,i);
  const c=CAT[i.cat],d=dFrom(i);
  if(!i.guide&&S.started)map.setView([i.lat,i.lon],Math.max(map.getZoom(),15),{animate:!RM});
  const head=`<div class="sb"><span class="tag" style="background:${c.c}">${esc(t(i.cat))}</span><h2>${esc(nameOf(i))}</h2><div class="meta">${esc(kindOf(i))}${d!=null?` · ${fmtD(d)} ${esc(t('away'))}`:''}</div>${ohBadge(i)}`;
  $('#sheetBody').innerHTML=head+`<div class="spin" style="margin:20px auto"></div></div>`;openSheet('item:'+i.id);$('#sheet').scrollTop=0;
  const {w,desc:wdDesc}=await summaryFor(i);
  if($('#sheet').dataset.cur!=='item:'+i.id)return;
  let desc=i.info||i.tags?.description||(i.guide?'':wdDesc)||'';
  if(w?.extract)desc=w.extract.length>750?w.extract.slice(0,750).replace(/\s\S*$/,'')+'…':w.extract;
  if(!desc&&i.guide)desc=L2(i.note);
  const wt=w?.thumbnail?.source&&!/logo|icon|\.svg/i.test(w.thumbnail.source)?w.thumbnail.source:'';  // vikipedi logosu kapak olmasın
  const img=wt?wt.replace(/\/\d+px-/,'/640px-'):i.thumb;
  if(wt&&!i.thumb){i.thumb=w.thumbnail.source;const f=FAVS.find(x=>x.id===i.id);if(f){f.thumb=i.thumb;saveFavs()}}
  const web=i.url||i.tags?.website||i.tags?.['contact:website'],wurl=w?.content_urls?.mobile?.page;
  const near=nearbyOf(i);
  i._say=desc?`${nameOf(i)}. ${desc}`:'';i._sayLang=w?.extract?w._lang:(LANG==='tr'?'tr':'en');i._sayTitle=w?.extract&&w.title?w.title:'';
  $('#sheetBody').innerHTML=`${img?`<img class="hero-img" alt="" src="${esc(img)}" onerror="this.remove()">`:''}${head}
  <p>${desc?esc(desc):`<span style="color:var(--mute)">${esc(t('noDesc'))}</span>`}</p>
  ${bilBox(i)}<dl class="notes">${notesFrom(i).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl>
  <div class="actions">${i._say?ttsBtn(i):''}${favBtn(i)}${i.cat!=='event'?visBtn(i):''}<a href="https://www.google.com/maps/dir/?api=1&destination=${i.lat},${i.lon}" target="_blank" rel="noopener">${esc(t('route'))}</a>
  <button class="sec" data-share="${esc(i.id)}">${esc(t('share'))}</button>
  ${i.cat!=='event'?`<a class="sec yt" href="${esc(ytURL(i))}" target="_blank" rel="noopener">${esc(t('ytWatch'))}</a>`:''}
  ${wurl?`<a class="sec" href="${esc(wurl)}" target="_blank" rel="noopener">${esc(t('readWiki'))}</a>`:''}
  ${web&&/^https?:/.test(web)?`<a class="sec" href="${esc(web)}" target="_blank" rel="noopener">${esc(i.cat==='event'?t('ticket'):t('site'))}</a>`:''}
  <button class="sec" data-close>${esc(t('close'))}</button></div>
  <div id="galBox"></div><div id="vidBox"></div>
  ${near.length?`<h4>${esc(t('nearby'))}</h4><div class="near">${near.map(o=>`<button data-open="${esc(o.x.id)}">${esc(nameOf(o.x))} · ${fmtD(o.d)}</button>`).join('')}</div>`:''}
  ${i.cat!=='event'&&window.Comments?Comments.html(Comments.placeTerm(i),LANG):''}</div>`;
  if(i.cat!=='event'){GVL.then(()=>{const g=gvFor(i);if(g&&!$('#vidBox .gv'))vidAdd(i,gvHTML(g),true)});
    ytFor(i).then(v=>v.length&&vidAdd(i,v.map(ytHTML).join(''),true)).catch(()=>{});
    videosFor(i,w).then(vs=>vs.length&&vidAdd(i,videosHTML(vs),false))}
  const pics=(await gallery(w)).filter(u=>!img||u.split('/').pop().replace(/^\d+px-/,'')!==img.split('/').pop().replace(/^\d+px-/,''));
  if($('#sheet').dataset.cur!=='item:'+i.id||pics.length<2)return;
  $('#galBox').innerHTML=`<h4>${esc(t('photos'))}</h4><div class="gal" style="padding:0">${pics.map(u=>`<img loading="lazy" alt="" src="${esc(u)}" onerror="this.remove()">`).join('')}</div>`;
}
/* aynı anda tek video: biri başlayınca diğerleri ve sesli okuma durur */
document.addEventListener('play',e=>{if(e.target.tagName!=='VIDEO')return;stopSpeak();ytStopAll();document.querySelectorAll('#sheet video').forEach(v=>v!==e.target&&v.pause())},true);
let sheetReturn=null;
function openSheet(cur){const sh=$('#sheet');if(!sh.classList.contains('open'))sheetReturn=document.activeElement;
  sh.dataset.cur=cur||'';sh.setAttribute('aria-label',sh.querySelector('h2')?.textContent.trim()||t('details'));
  sh.classList.add('open');$('#bg').classList.add('open');sh.focus({preventScroll:true})}
/* kartı aşağı çekerek kapatma (telefon): en üstteyken parmakla aşağı sürüklenince kart izler, yeterince çekilince kapanır */
{const sh=$('#sheet'),bg=$('#bg');let y0=0,x0=0,t0=0,dy=0,drag=false,can=false;
 sh.addEventListener('touchstart',e=>{if(!sh.classList.contains('open')||e.touches.length>1)return;const t=e.touches[0];y0=t.clientY;x0=t.clientX;t0=Date.now();dy=0;drag=false;
   can=sh.scrollTop<=0||!!e.target.closest('.grab')},{passive:true});
 sh.addEventListener('touchmove',e=>{if(!can)return;const t=e.touches[0],d=t.clientY-y0,dx=Math.abs(t.clientX-x0);
   if(!drag){if(d>8&&d>dx*1.2&&sh.scrollTop<=0)drag=true;else{if(d<-4||dx>12)can=false;return}}
   e.preventDefault();dy=Math.max(0,d);sh.style.transition='none';sh.style.transform=`translateY(${dy}px)`;bg.style.opacity=String(Math.max(0,1-dy/(sh.offsetHeight||600)))},{passive:false});
 const end=()=>{if(!drag){can=false;return}drag=false;can=false;const v=dy/Math.max(1,Date.now()-t0);sh.style.transition='';bg.style.opacity='';
   if(dy>Math.min(140,sh.offsetHeight*.25)||(v>.6&&dy>40)){sh.style.transform='';closeSheet()}else sh.style.transform=''};
 sh.addEventListener('touchend',end);sh.addEventListener('touchcancel',end);}
function closeSheet(){stopSpeak();document.querySelectorAll('#sheet video').forEach(v=>v.pause());const sh=$('#sheet'),was=sh.classList.contains('open');sh.classList.remove('open');$('#bg').classList.remove('open');sh.dataset.cur='';
  if(was&&sheetReturn?.isConnected)sheetReturn.focus({preventScroll:true});sheetReturn=null}
function refreshViews(){renderFavs();renderGuides();if(S.started)render()}
function toggleFav(id){
  const i=REG.get(id)||FAVS.find(f=>f.id===id);if(!i)return;
  if(isFav(id)){FAVS=FAVS.filter(f=>f.id!==id);toast(t('removed'))}
  else{FAVS.push(slim(i));toast(t('added'))}
  saveFavs();$$(`[data-fav="${CSS.escape(id)}"]`).forEach(b=>{b.className=isFav(id)?'on':'sec';b.textContent=isFav(id)?t('inFav'):t('addFav')});
  refreshViews();
}
const slim=i=>({id:i.id,cat:i.cat,name:i.name,lat:i.lat,lon:i.lon,kind:i.kind,kindKey:i.kindKey,thumb:i.thumb,wiki:i.wiki,wd:i.wd,guide:i.guide,note:i.note,url:i.url,date:i.date,venue:i.venue,tags:i.tags?{website:i.tags.website,opening_hours:i.tags.opening_hours,heritage:i.tags.heritage,fee:i.tags.fee}:undefined});
function toggleVis(id){
  VIS.has(id)?VIS.delete(id):VIS.add(id);saveVis();
  $$(`[data-vis="${CSS.escape(id)}"]`).forEach(b=>{b.className=VIS.has(id)?'ok':'sec';b.textContent=VIS.has(id)?t('visitedOn'):t('visitedOff')});
  refreshViews();
}
async function share(i){
  const url=`${SITE}?q=${encodeURIComponent(nameOf(i))}`;
  const data={title:`${nameOf(i)} · Gezgin`,text:`${nameOf(i)} – ${kindOf(i)}`,url};
  try{if(navigator.share){await navigator.share(data);return}}catch(e){if(e?.name==='AbortError')return}
  try{await navigator.clipboard.writeText(url);toast(t('shared'))}catch{toast(url)}
}

/* ---------- rehberler ---------- */
const GPC=new Map();
const GP=g=>{if(GPC.has(g.id))return GPC.get(g.id);const a=g.p.map((p,k)=>{const it={id:p[11]?`g-${g.id}-${p[11]}`:`g-${g.id}-${k}`,guide:g.id,name:[p[0],p[1]],cat:p[2],lat:p[3],lon:p[4],note:[p[5],p[6]],wtr:p[7]||'',wen:p[8]||'',qid:p[11]||'',auto:k>=(g.nCur??g.p.length),kindKey:p[2]==='museum'?'museumK':'histPlace',gizli:(g.nGiz!=null&&k>=g.nGiz)||!!window.GIZLI_ISARET?.some(x=>x[0]===g.id&&x[1]===p[0])};REG.set(it.id,it);return it});GPC.set(g.id,a);return a};
/* ---------- dünya rehberleri (world.js, ihtiyaç olunca yüklenir) ---------- */
let WLOAD=null;
const WORLD=()=>window.WORLD||[];
function loadWorld(){
  if(window.WORLD)return Promise.resolve(window.WORLD);
  if(!WLOAD)WLOAD=new Promise((ok,no)=>{const sc=document.createElement('script');
    sc.src=`world.js?v=${(document.querySelector('script[src^="app.js"]')?.src.split('v=')[1])||'1'}`;
    sc.onload=()=>window.WORLD?ok(window.WORLD):no();sc.onerror=()=>{WLOAD=null;no()};document.head.appendChild(sc)})
    .then(w=>{renderStats();renderWorldShow();if(GTAB==='world'){renderRegions();renderGuides()}else renderGTabs();return w});
  return WLOAD}
const findG=id=>GUIDES.find(g=>g.id===id)||WORLD().find(g=>g.id===id);
const isW=g=>!!g?.iso;
/* ülkenin tüm yerleri world/<iso>.js içinde; ülke açılınca bir kez yüklenir */
const CLOAD=new Map();
function loadCountry(g){
  if(!isW(g)||g.full)return Promise.resolve(g);
  if(window.WP?.[g.id]){g.p=WP[g.id];g.full=true;GPC.delete(g.id);return Promise.resolve(g)}
  if(!CLOAD.has(g.id))CLOAD.set(g.id,new Promise((ok,no)=>{const sc=document.createElement('script');
    sc.src=`world/${g.iso.toLowerCase()}.js?v=${(document.querySelector('script[src^="app.js"]')?.src.split('v=')[1])||'1'}`;
    sc.onload=()=>{if(window.WP?.[g.id]){g.p=WP[g.id];g.full=true;GPC.delete(g.id);ok(g)}else no()};
    sc.onerror=()=>{CLOAD.delete(g.id);no()};document.head.appendChild(sc)}));
  return CLOAD.get(g.id)}
const gCount=g=>g.cnt??g.p.length;
const gVisited=g=>{if(!isW(g))return GP(g).filter(i=>VIS.has(i.id)).length;const pre=`g-${g.id}-`;let n=0;for(const v of VIS)if(v.startsWith(pre))n++;return n};
let RDN=null,RDNL='';
const regionName=iso=>{try{if(RDNL!==LANG){RDN=new Intl.DisplayNames([LOC(),'en'],{type:'region'});RDNL=LANG}return RDN.of(iso)}catch{return null}};
const gName=g=>isW(g)?(regionName(g.iso)||L2(g.n)):L2(g.n);
const gSub=g=>isW(g)?t('ct_'+g.cont):L2(g.r);
const flag=iso=>/^[A-Z]{2}$/.test(iso||'')?String.fromCodePoint(...[...iso].map(c=>127397+c.charCodeAt(0))):'';
const CONTS=['eu','as','af','na','sa','oc'];
let GTAB='tr';
/* dünya kartı ve ülke paneli için fotoğraf: ülkenin en bilinen yerinin İngilizce Vikipedi görseli */
const wPhotoT=g=>g.p.find(p=>p[8])?.[8]||'';
function wPhotos(list){const ts=list.map(wPhotoT).filter(t=>t&&!(t in PHOTOS));if(!ts.length||!window.Covers?.photos)return;
  for(let k=0;k<ts.length;k+=40)Covers.photos(ts.slice(k,k+40),640).then(p=>{Object.assign(PHOTOS,p||{});if(GTAB==='world')renderGuides();renderWorldShow()})}
function renderGTabs(){
  const n=WORLD().length;
  $('#gtabs').innerHTML=[['tr',t('tabTr'),GUIDES.length],['world',t('tabWorld'),n]].map(([k,l,c])=>
    `<button type="button" role="tab" class="gtab" data-gtab="${k}" aria-selected="${GTAB===k}">${esc(l)}${c?` <b>${c}</b>`:''}</button>`).join('');
}
/* Dünyanın harikaları: en bilinen ülkelerin en bilinen yerleri */
function renderWorldShow(){
  const box=$('#wtrack');if(!box)return;const W=WORLD();if(!W.length){box.innerHTML='';return}
  const picks=W.slice(0,16).map(g=>{const k=g.p.findIndex(p=>p[8]);return k<0?null:{g,i:GP(g)[k]}}).filter(Boolean);
  wPhotos(picks.map(o=>o.g));
  box.innerHTML=picks.map(({g,i})=>{if(PHOTOS[i.wen]&&!i.thumb)i.thumb=PHOTOS[i.wen].src;
    return `<button class="vcard" data-id="${esc(i.id)}">${photoImg(i.wen,nameOf(i))}<span class="vc-shade"></span>${PHOTOS[i.wen]?`<span class="vc-cred">${esc(credTxt(i.wen))}</span>`:''}
    <span class="vc-txt"><b>${esc(nameOf(i))}</b><small>${flag(g.iso)} ${esc(gName(g))}</small><em>${esc(L2(i.note))}</em></span></button>`}).join('');
  const fmt=n=>n.toLocaleString(LOC()),all={length:W.reduce((s,g)=>s+gCount(g),0)},mus=W.reduce((s,g)=>s+(g.mus??g.p.filter(p=>p[2]==='museum').length),0);
  $('#wstats').innerHTML=[[W.length,'statCountry'],[all.length,'statPlace'],[mus,'statMuseum']].map(([n,k])=>`<div class="stat"><b>${fmt(n)}</b><span>${esc(t(k))}</span></div>`).join('');
}
const ART=['M10 90h80M20 90V60h60v30M30 60a20 20 0 0 1 40 0M15 90V35M85 90V35','M15 90c4-30 8-45 14-48c6 3 10 18 14 48M55 90c4-35 9-52 16-55c7 3 12 20 16 55','M10 90h80M18 90V45h64v45M14 45h72L50 22zM28 50v35M42 50v35M58 50v35M72 50v35'];
const FEATURED=17;let showAllG=false;
const GORDER=GUIDES.map((g,k)=>({g,k})).sort((a,b)=>a.k<FEATURED||b.k<FEATURED?a.k-b.k:a.g.il.localeCompare(b.g.il,'tr'));
function renderGuides(){
  renderGTabs();
  const f=norm($('#gfilter').value);
  if(GTAB==='world')return renderWorldGuides(f);
  let list=GORDER.filter(({g})=>!REGSEL||REGION_OF[g.il]===REGSEL).filter(({g})=>!f||norm(g.n[0]).includes(f)||norm(g.n[1]).includes(f)||norm(g.il).includes(f)||g.p.some(p=>norm(p[0]).includes(f)));
  const total=list.length,cut=!f&&!showAllG&&!REGSEL?12:total;
  $('#gmore').innerHTML=!f&&!REGSEL&&total>12?`<button class="btn sec" id="gmoreBtn" type="button">${esc(showAllG?t('fewerGuides'):t('allGuides',total-12))}</button>`:'';
  $('#guides').innerHTML=list.slice(0,cut).map(({g,k})=>{
    const items=GP(g),v=items.filter(i=>VIS.has(i.id)).length;
    const cov=window.Covers?.cardHTML(g.id,LANG)||'';
    return `<button class="gcard${cov?' hasimg':''}" data-guide="${g.id}" style="background:${g.col}">${cov}
   <svg class="bgs" viewBox="0 0 100 100" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"><path d="${ART[k%3]}"/></svg>
   <span class="cnt">${esc(v?t('progress',v,items.length):t('places',items.length))}</span><h3>${esc(L2(g.n))}</h3><p>${esc(g.il&&g.il!==g.n[0]?`${g.il} · ${L2(g.r)}`:L2(g.r))}</p>
   ${v?`<span class="prog"><i style="width:${Math.round(v/items.length*100)}%"></i></span>`:''}</button>`}).join('');
}
function renderWorldGuides(f){
  const W=WORLD();
  if(!W.length){$('#guides').innerHTML=`<p class="note">${esc(t('searching'))}</p>`;$('#gmore').innerHTML='';loadWorld().catch(()=>{$('#guides').innerHTML=`<p class="note">${esc(t('offline'))}</p>`});return}
  const hit=g=>!f||[gName(g),g.n[0],g.n[1],regionName(g.iso)].some(x=>x&&norm(x).includes(f))||g.p.some(p=>norm(p[0]).includes(f)||norm(p[1]).includes(f));
  const list=W.map((g,k)=>({g,k})).filter(({g})=>(!REGSEL||g.cont===REGSEL)&&hit(g));
  const total=list.length,cut=!f&&!showAllG?12:total,shown=list.slice(0,cut);
  $('#gmore').innerHTML=!f&&total>12?`<button class="btn sec" id="gmoreBtn" type="button">${esc(showAllG?t('fewerGuides'):t('allCountries',total-12))}</button>`:'';
  wPhotos(shown.map(o=>o.g));
  $('#guides').innerHTML=shown.length?shown.map(({g,k})=>{
    const total=gCount(g),v=gVisited(g),ph=PHOTOS[wPhotoT(g)];
    const cov=ph?`<img class="gimg" src="${esc(ph.src)}" alt="" loading="lazy" decoding="async" onerror="this.closest('.gcard')?.classList.remove('hasimg');this.nextElementSibling?.remove();this.remove()"><span class="gcred">${esc(t('photo'))}: ${esc(ph.author||'Wikimedia Commons')} · ${esc(ph.lic)}</span>`:'';
    return `<button class="gcard${cov?' hasimg':''}" data-guide="${g.id}" style="background:${g.col}">${cov}
   <svg class="bgs" viewBox="0 0 100 100" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"><path d="${ART[k%3]}"/></svg>
   <span class="cnt">${esc(v?t('progress',v,total):t('places',total))}</span><h3><span class="flag" aria-hidden="true">${flag(g.iso)}</span> ${esc(gName(g))}</h3><p>${esc(gSub(g))}</p>
   ${v?`<span class="prog"><i style="width:${Math.round(v/total*100)}%"></i></span>`:''}</button>`}).join(''):`<p class="note">${esc(t('emptyD'))}</p>`;
}
let GF='all';
const gList=items=>items.filter(i=>GF==='all'||i.cat===GF);
const gChips=items=>{const n=k=>k==='all'?items.length:items.filter(i=>i.cat===k).length;
  return `<div class="chips" style="padding:10px 0 2px">${['all','museum','hist'].filter(k=>n(k)).map(k=>`<button class="chip" data-gf="${k}" aria-pressed="${GF===k}">${k==='all'?'':`<i style="background:${CAT[k].c}"></i>`}${esc(t(k))} <b>${n(k)}</b></button>`).join('')}</div>`};
function wHero(g){const k=g.p.findIndex(p=>p[8]);if(k<0)return'';const ph=PHOTOS[g.p[k][8]];if(!ph)return'';const alt=L2([g.p[k][0],g.p[k][1]]);
  return `<figure class="ghero"><img src="${esc(ph.src)}" alt="${esc(alt)}" decoding="async" onerror="this.parentNode.remove()"><figcaption>${esc(alt)} · ${window.Covers.credit(ph,LANG)} · Wikimedia Commons</figcaption></figure>`}
function openGuide(id,keep){
  if(!keep){GF='all';SFQ=''}
  const g=findG(id);if(!g){if(/^w-/.test(id))loadWorld().then(()=>findG(id)&&openGuide(id,keep)).catch(()=>{});return}
  if(isW(g)&&!g.full){
    $('#sheetBody').innerHTML=`${wHero(g)}<div class="sb"><span class="tag" style="background:${g.col}">${esc(gSub(g))}</span><h2><span class="flag" aria-hidden="true">${flag(g.iso)}</span> ${esc(gName(g))}</h2><p class="note">${esc(t('searching'))}</p></div>`;
    if(!keep){openSheet('guide:'+id);$('#sheet').scrollTop=0}
    loadCountry(g).then(()=>{if($('#sheet').dataset.cur==='guide:'+id)openGuide(id,true)}).catch(()=>{if($('#sheet').dataset.cur==='guide:'+id)$('#sheetBody .note').textContent=t('offline')});
    return}const items=GP(g),v=items.filter(i=>VIS.has(i.id)).length;
  $('#sheetBody').innerHTML=`${isW(g)?wHero(g):window.Covers?.heroHTML(g.id,LANG)||''}<div class="sb"><span class="tag" style="background:${g.col}">${esc(gSub(g))}</span><h2>${isW(g)?`<span class="flag" aria-hidden="true">${flag(g.iso)}</span> `:''}${esc(gName(g))}</h2>
   <div class="meta">${esc(t('progress',v,items.length))}</div>
   <div class="actions" style="margin:8px 0 4px"><button data-goguide="${g.id}">${esc(t('showMap'))}</button><button class="sec" data-close>${esc(t('close'))}</button></div>
   ${gChips(items)}${items.length>8?sfHTML(0):''}<ul class="gl">${gList(items).map(rowHTML).join('')}</ul><p class="note sfempty" hidden>${esc(t('sfNone'))}</p>${items.some(i=>i.auto)?`<p class="note" style="margin-top:12px">${esc(t('autoNote'))}</p>`:''}</div>`;
  sfRun();if(!keep){openSheet('guide:'+id);$('#sheet').scrollTop=0}
  guideHours(g).then(ch=>{if(ch&&$('#sheet').dataset.cur==='guide:'+id){$('#sheetBody .gl').innerHTML=gList(items).map(rowHTML).join('');sfRun()}});
}
/* rehberdeki müzelerin ziyaret saatlerini OSM'den bir kez çek, 7 gün sakla */
async function guideHours(g){
  const items=GP(g).filter(i=>i.cat==='museum').slice(0,40),key='gz-oh-'+g.id;if(!items.length)return false;
  const put=h=>{let ch=false;items.forEach(i=>{const v=h[i.id.split('-').pop()];if(v&&i.tags?.opening_hours!==v){i.tags={...i.tags,opening_hours:v};ch=true}});return ch};
  try{const c=JSON.parse(store.get(key,'null'));if(c&&Date.now()-c.ts<7*864e5)return put(c.h)}catch{}
  try{
    const d=await overpass(`[out:json][timeout:25];(${items.map(i=>`nwr[opening_hours][tourism=museum](around:300,${i.lat},${i.lon});`).join('')});out center tags;`);
    const els=(d.elements||[]).map(e=>({oh:e.tags.opening_hours,n:[e.tags.name,e.tags['name:tr'],e.tags['name:en']].map(norm).filter(Boolean),lat:e.lat??e.center?.lat,lon:e.lon??e.center?.lon})).filter(e=>e.lat!=null);
    const h={};
    for(const i of items){const nn=i.name.map(norm);
      const c=els.map(e=>({e,d:dd(i,e),m:e.n.some(n=>nn.some(x=>n.includes(x)||x.includes(n)))})).filter(o=>o.m?o.d<300:o.d<120).sort((a,b)=>b.m-a.m||a.d-b.d)[0];
      if(c)h[i.id.split('-').pop()]=c.e.oh}
    store.set(key,JSON.stringify({ts:Date.now(),h}));return put(h)}
  catch{return false}
}

/* ---------- gezi listem ---------- */
function renderFavs(){
  $('#favCount').textContent=FAVS.length;
  $('#vcount').textContent=VIS.size?t('visitedCount',VIS.size):'';
  if(!FAVS.length){$('#favBox').innerHTML=`<div class="status"><p>${esc(t('emptyList'))}</p></div>`;return}
  $('#favBox').innerHTML=`<ol class="favs">${FAVS.map((f,k)=>{const d=dFrom(f);return `<li class="fav"><div><button class="nm" data-open="${esc(f.id)}">${VIS.has(f.id)?'✓ ':''}${esc(nameOf(f))}</button>
   <span class="s">${esc(kindOf(f))}${d!=null?` · ${fmtD(d)}`:''}</span><span class="pr-only">${(+f.lat).toFixed(5)}, ${(+f.lon).toFixed(5)}${f.note?` · ${esc(L2(f.note))}`:''}</span>${ohBadge(f)}</div>
   <div class="ops"><button class="ib" data-mv="${k}" data-dir="-1" aria-label="${esc(t('up'))}" ${k===0?'disabled':''}>↑</button>
   <button class="ib" data-mv="${k}" data-dir="1" aria-label="${esc(t('down'))}" ${k===FAVS.length-1?'disabled':''}>↓</button>
   <button class="ib" data-rm="${esc(f.id)}" aria-label="${esc(t('remove'))}">✕</button></div></li>`}).join('')}</ol>
   <div class="lacts"><a class="btn" style="display:inline-flex;align-items:center;text-decoration:none" href="${routeURL()}" target="_blank" rel="noopener">${esc(t('openRoute'))}</a>
   <button class="btn sec" id="shareList">${esc(t('shareList'))}</button><button class="btn sec" id="printList">${esc(t('printList'))}</button>
   <button class="btn sec" id="copyList">${esc(t('copyList'))}</button><button class="btn sec" id="clearList">${esc(t('clear'))}</button></div>
   ${FAVS.length>(S.me?9:10)?`<p class="note">${esc(t('routeLimit'))}</p>`:''}`;
}
function routeURL(){
  const pts=FAVS.slice(0,S.me?9:10).map(f=>`${f.lat},${f.lon}`);if(!pts.length)return'#';
  const dest=pts.pop(),o=S.me?`${S.me.lat},${S.me.lon}`:pts.shift();
  return `https://www.google.com/maps/dir/?api=1${o?`&origin=${o}`:''}&destination=${dest}${pts.length?`&waypoints=${encodeURIComponent(pts.join('|'))}`:''}`;
}

/* ---------- listeyi paylaş / içe al / PDF ---------- */
const b64e=u8=>{let s='';for(const b of u8)s+=String.fromCharCode(b);return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const b64d=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const zpipe=async(u8,T)=>new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(T)).arrayBuffer());
const r5=v=>Math.round(+v*1e5)/1e5;
/* Rehber yerleri yalnızca kimliğiyle (g-istanbul-3), diğerleri kısa bir diziyle kodlanır. */
const packItem=f=>/^g-/.test(f.id)&&f.guide?f.id:[f.id,f.cat,f.name,r5(f.lat),r5(f.lon),f.kindKey||0,f.kindKey?0:f.kind||0,f.wiki||0,f.wd||0,f.date||0,f.venue||0,f.url||0];
function unpackItem(x){
  if(typeof x==='string'){const w=x.match(/^g-(w-[a-z]{2})-(Q\d+)$/);if(w){const g=findG(w[1]);return g?GP(g).find(i=>i.id===x)||null:null}
    const m=x.match(/^g-(.+)-(\d+)$/),g=m&&findG(m[1]);return g?GP(g)[+m[2]]||null:null}
  if(!Array.isArray(x))return null;
  const [id,cat,name,lat,lon,kindKey,kind,wiki,wd,date,venue,url]=x;
  if(typeof id!=='string'||!CAT[cat]||!isFinite(lat)||!isFinite(lon)||!(typeof name==='string'||Array.isArray(name)))return null;
  const i={id,cat,name,lat:+lat,lon:+lon};
  Object.entries({kindKey,kind,wiki,wd,date,venue,url}).forEach(([k,v])=>{if(v)i[k]=v});
  if(i.url&&!/^https?:\/\//.test(i.url))delete i.url;
  return i;
}
async function listLink(){
  let raw=new TextEncoder().encode(JSON.stringify(FAVS.map(packItem))),pre='j';
  if(window.CompressionStream){try{raw=await zpipe(raw,new CompressionStream('deflate-raw'));pre='z'}catch{}}
  return `${SITE}?liste=${pre}${b64e(raw)}`;
}
async function readListParam(v){
  let u8=b64d(v.slice(1));
  if(v[0]==='z')u8=await zpipe(u8,new DecompressionStream('deflate-raw'));
  const arr=JSON.parse(new TextDecoder().decode(u8));
  if(!Array.isArray(arr))return[];
  const ws=[...new Set(arr.filter(x=>typeof x==='string').map(x=>x.match(/^g-(w-[a-z]{2})-/)?.[1]).filter(Boolean))];
  if(ws.length){try{await loadWorld();await Promise.all(ws.map(id=>findG(id)&&loadCountry(findG(id)).catch(()=>{})))}catch{}}
  return arr.slice(0,100).map(unpackItem).filter(Boolean);
}
async function shareList(){
  if(!FAVS.length)return;
  const url=await listLink();
  try{if(navigator.share){await navigator.share({title:t('listShareTitle'),text:t('listShareText',FAVS.length),url});return}}catch(e){if(e?.name==='AbortError')return}
  try{await navigator.clipboard.writeText(url);toast(t('listLinkCopied'))}catch{prompt(t('listLinkCopied'),url)}
}
let INCOMING=[];
function openIncoming(items){
  INCOMING=items;
  const fresh=items.filter(i=>!isFav(i.id)).length;
  $('#sheetBody').innerHTML=`<div class="sb"><h2>${esc(t('sharedListT'))}</h2>
   <div class="meta">${esc(t('sharedListD',items.length,fresh))}</div>
   <ol class="gl shl">${items.map(i=>`<li><b>${esc(nameOf(i))}</b> <span class="s">${esc(kindOf(i))}</span></li>`).join('')}</ol>
   <div class="actions">${fresh?`<button id="impAdd">${esc(t('sharedAdd'))}</button>`:''}${FAVS.length?`<button class="sec" id="impReplace">${esc(t('sharedReplace'))}</button>`:''}<button class="sec" data-close>${esc(t('close'))}</button></div></div>`;
  openSheet('import');$('#sheet').scrollTop=0;
}
function importList(replace){
  if(replace)FAVS=[];
  INCOMING.forEach(i=>{REG.set(i.id,i);if(!isFav(i.id))FAVS.push(slim(i))});
  INCOMING=[];saveFavs();closeSheet();refreshViews();toast(t('sharedDone'));
  $('#listem').scrollIntoView({behavior:RM?'auto':'smooth'});
}
function printList(){
  $('#printHead').innerHTML=`<b>Gezgin · ${esc(t('lTitle'))}</b><span>${esc(new Date().toLocaleDateString(LOC(),{day:'numeric',month:'long',year:'numeric'}))} · ${esc(t('places',FAVS.length))}</span>`;
  window.print();
}

/* ---------- ayarlar ---------- */
function openSettings(){
  $('#sheetBody').innerHTML=`<div class="sb set"><h2>${esc(t('settings'))}</h2>
  <label for="tm">${esc(t('tmLabel'))}</label><input id="tm" value="${esc(store.get('tmKey',''))}" placeholder="${esc(t('tmPh'))}" autocomplete="off">
  <p class="meta">${esc(t('privacy'))}</p>
  <div class="actions"><button id="saveSet">${esc(t('save'))}</button><button class="sec" data-close>${esc(t('close'))}</button></div></div>`;openSheet('settings');
  window.GezginNative?.settings?.($('#sheetBody .set'));
}

/* ---------- olaylar ---------- */
$('#date').value=today();$('#date').min=today();
$('#radius').value=store.get('gz-radius','5000');
attachSuggest($('#heroQ'),$('#heroSug'));attachSuggest($('#q'),$('#qSug'));
$('#heroForm').addEventListener('submit',e=>{e.preventDefault();const q=$('#heroQ').value.trim();if(!q)return;$('#heroQ').blur();const h=bestLocal(q);if(h&&!h.g)return openLocal(h);search(q)});
$('#searchForm').addEventListener('submit',e=>{e.preventDefault();const q=$('#q').value.trim();if(q){$('#q').blur();search(q)}});
$('#heroLoc').addEventListener('click',locate);$('#locBtn').addEventListener('click',locate);
$('#setBtn').addEventListener('click',openSettings);
$('#routeBtn').addEventListener('click',buildRoute);
$('#gfilter').addEventListener('input',renderGuides);
$('#sort').addEventListener('change',()=>{S.sort=$('#sort').value;store.set('gz-sort',S.sort);if(S.started)render()});
/* dil menüsü: 14 dil; seçilen dilin metin dosyası gerekirse o an yüklenir */
const langMenu=$('#langMenu'),langBtn=$('#langBtn');
langMenu.innerHTML=Object.entries(LANGS).map(([c,[n]])=>`<button type="button" role="menuitemradio" data-lang="${c}" lang="${c}" dir="${RTL[c]?'rtl':'ltr'}" aria-checked="${c===LANG}">${esc(n)}<small>${c.toUpperCase()}</small></button>`).join('');
const langItems=()=>[...langMenu.querySelectorAll('[data-lang]')];
function langOpen(on,focus){langMenu.hidden=!on;langBtn.setAttribute('aria-expanded',String(on));
  if(on&&focus)(langMenu.querySelector('[aria-checked="true"]')||langItems()[0]).focus()}
const loadLang=c=>I18N[c]?Promise.resolve():new Promise((ok,no)=>{const sc=document.createElement('script');
  sc.src=`i18n/${c}.js?v=${(document.querySelector('script[src^="app.js"]')?.src.split('v=')[1])||'1'}`;sc.onload=()=>I18N[c]?ok():no();sc.onerror=no;document.head.appendChild(sc)});
async function setLang(c){langOpen(false);langBtn.focus();if(c===LANG||!LANGS[c])return;
  try{await loadLang(c)}catch{toast(t('offline'));return}
  LANG=c;store.set('gz-lang',c);stopSpeak();closeSheet();applyI18n();if(S.center)load()}
langBtn.addEventListener('click',e=>{e.stopPropagation();langOpen(langMenu.hidden,e.detail===0)});
langMenu.addEventListener('click',e=>{const b=e.target.closest('[data-lang]');if(b){e.stopPropagation();setLang(b.dataset.lang)}});
langMenu.addEventListener('keydown',e=>{const it=langItems(),k=it.indexOf(document.activeElement);
  if(e.key==='Escape'){langOpen(false);langBtn.focus()}
  else if(['ArrowDown','ArrowUp','Home','End'].includes(e.key)){e.preventDefault();const n=e.key==='Home'?0:e.key==='End'?it.length-1:(k+(e.key==='ArrowDown'?1:-1)+it.length)%it.length;it[n].focus()}});
langBtn.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();langOpen(true,true)}});
document.addEventListener('click',e=>{if(!langMenu.hidden&&!e.target.closest('.langw'))langOpen(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!langMenu.hidden){langOpen(false);langBtn.focus()}});
$('#radius').addEventListener('change',()=>{store.set('gz-radius',$('#radius').value);if(S.center)load()});
$('#date').addEventListener('change',()=>{if(S.center)load()});
$('#bg').addEventListener('click',closeSheet);
map.on('dragend',()=>{if(!S.center)return;const c=map.getCenter();$('#areaBtn').hidden=dist(c.lat,c.lng,S.center.lat,S.center.lon)<(+$('#radius').value)*.45});
$('#areaBtn').addEventListener('click',async()=>{const c=map.getCenter();S.center={lat:c.lat,lon:c.lng};$('#areaBtn').hidden=true;await reverse();setURL(S.place);load()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeSheet()});
let clearArmed=false;
document.addEventListener('click',async e=>{
  const T=e.target;
  const it=T.closest('.item');if(it)return openItem(it.dataset.id);
  const gf=T.closest('[data-gf]');if(gf){GF=gf.dataset.gf;const cur=$('#sheet').dataset.cur;if(cur.startsWith('guide:'))openGuide(cur.slice(6),true);return}
  const ch=T.closest('.chip');if(ch){S.filter=ch.dataset.f;renderChips();render();return}
  const gc=T.closest('[data-guide]');if(gc)return openGuide(gc.dataset.guide);
  const gg=T.closest('[data-goguide]');if(gg){const g=findG(gg.dataset.goguide);if(!g)return;closeSheet();return goTo(g.c[0],g.c[1],gName(g))}
  const fv=T.closest('[data-fav]');if(fv)return toggleFav(fv.dataset.fav);
  const vs=T.closest('[data-vis]');if(vs)return toggleVis(vs.dataset.vis);
  const mkb=T.closest('[data-mk],[data-mkundo]');if(mkb){const id=mkb.dataset.mk||mkb.dataset.mkundo;mkUse(id,mkb.dataset.mk?1:-1);const b=$('#bil');if(b)b.outerHTML=bilBox(REG.get(id)||FAVS.find(f=>f.id===id));if(mkb.dataset.mk)toast(t('mkSaved'));return}
  const sp=T.closest('[data-speak]');if(sp){const i=REG.get(sp.dataset.speak);return i?._say&&speak(i.id,i._say,i._sayLang)}
  const sh=T.closest('[data-share]');if(sh)return share(REG.get(sh.dataset.share));
  const op=T.closest('[data-open]');if(op)return openItem(op.dataset.open);
  const ar=T.closest('[data-area]');if(ar){const a=AREAS[+ar.dataset.area];if(a)return goTo(a.lat,a.lon,a.place)}
  const mv=T.closest('[data-mv]');if(mv){const k=+mv.dataset.mv,j=k+(+mv.dataset.dir);[FAVS[k],FAVS[j]]=[FAVS[j],FAVS[k]];saveFavs();return renderFavs()}
  const rm=T.closest('[data-rm]');if(rm){FAVS=FAVS.filter(f=>f.id!==rm.dataset.rm);saveFavs();return refreshViews()}
  if(T.id==='wxToggle'){S.wxOff=!S.wxOff;renderWx();return render()}
  if(T.id==='gmoreBtn'){showAllG=!showAllG;renderGuides();if(!showAllG)document.getElementById('rehberler').scrollIntoView({behavior:RM?'auto':'smooth'});return}
  if(T.id==='routeClear')return clearRoute();
  if(T.id==='routeAdd'&&S.route){S.route.stops.forEach(s=>{if(!isFav(s.id))FAVS.push(slim(s))});saveFavs();refreshViews();return toast(t('allAdded'))}
  if(T.id==='clearList'){if(!clearArmed){clearArmed=true;T.textContent=t('confirmClear');setTimeout(()=>{clearArmed=false;const b=$('#clearList');if(b)b.textContent=t('clear')},3000);return}
    FAVS=[];saveFavs();return refreshViews()}
  if(T.id==='shareList')return shareList();
  if(T.id==='printList')return printList();
  if(T.id==='impAdd')return importList(false);
  if(T.id==='impReplace')return importList(true);
  if(T.id==='copyList'){const txt=FAVS.map((f,k)=>`${k+1}. ${nameOf(f)} – https://www.google.com/maps/search/?api=1&query=${f.lat},${f.lon}`).join('\n');
    try{await navigator.clipboard.writeText(txt);toast(t('copied'))}catch{toast(t('copyFail'))}return}
  if(T.closest('[data-close]'))return closeSheet();
  if(T.id==='saveSet'){store.set('tmKey',$('#tm').value.trim());closeSheet();if(S.center)load()}
});
/* ---------- vitrin, kategoriler, bölgeler ---------- */
const REGIONS={mar:'İstanbul Edirne Kırklareli Tekirdağ Çanakkale Kocaeli Yalova Sakarya Bilecik Bursa Balıkesir',
  ege:'İzmir Manisa Aydın Denizli Muğla Afyonkarahisar Kütahya Uşak',
  akd:'Antalya Isparta Burdur Mersin Adana Hatay Osmaniye Kahramanmaraş',
  ic:'Ankara Konya Kayseri Eskişehir Sivas Kırıkkale Aksaray Karaman Kırşehir Niğde Nevşehir Yozgat Çankırı',
  kar:'Rize Trabzon Artvin Giresun Ordu Samsun Sinop Kastamonu Bartın Zonguldak Karabük Düzce Bolu Amasya Tokat Çorum Gümüşhane Bayburt',
  dog:'Erzurum Erzincan Kars Ardahan Iğdır Ağrı Van Muş Bitlis Bingöl Tunceli Elazığ Malatya Hakkari',
  gd:'Gaziantep Şanlıurfa Diyarbakır Mardin Batman Siirt Şırnak Kilis Adıyaman'};
const REGION_OF={};for(const[k,v]of Object.entries(REGIONS))v.split(' ').forEach(il=>REGION_OF[il]=k);
let REGSEL='';
function renderRegions(){
  if(GTAB==='world'){const W=WORLD();$('#regions').innerHTML=['',...CONTS.filter(k=>!W.length||W.some(g=>g.cont===k))].map(k=>`<button class="chip" data-reg="${k}" aria-pressed="${REGSEL===k}">${esc(k?t('ct_'+k):t('allWorld'))}${k&&W.length?` <b>${W.filter(g=>g.cont===k).length}</b>`:''}</button>`).join('');return}
  $('#regions').innerHTML=['',...Object.keys(REGIONS)].map(k=>`<button class="chip" data-reg="${k}" aria-pressed="${REGSEL===k}">${esc(k?t('r_'+k):t('allRegions'))}${k?` <b>${REGIONS[k].split(' ').length}</b>`:''}</button>`).join('');
}
// [rehber, yerin Türkçe adı (data.js), İngilizce Vikipedi başlığı (fotoğraf için)]
const VITRIN=[['istanbul','Ayasofya','Hagia Sophia'],['kapadokya','Göreme Açık Hava Müzesi','Göreme'],['efes','Celsus Kütüphanesi','Library of Celsus'],
  ['adiyaman','Nemrut Dağı','Mount Nemrut'],['pamukkale','Hierapolis','Pamukkale'],['sanliurfa','Göbeklitepe','Göbekli Tepe'],
  ['trabzon','Sümela Manastırı','Sümela Monastery'],['kars','Ani Örenyeri','Ani'],['antalya','Aspendos Antik Tiyatrosu','Aspendos'],
  ['edirne','Selimiye Camii','Selimiye Mosque'],['corum','Hattuşa','Hattusa'],['mardin','Deyrulzafaran Manastırı','Mor Hananyo Monastery']];
const featItem=([gid,tr])=>{const g=GUIDES.find(x=>x.id===gid);return g?GP(g).find(i=>i.name[0]===tr):null};
const CATS=[
  ['museum',null,'Istanbul Archaeology Museums'],
  ['antik',/antik|ancient|örenyeri|ören yeri|harabe|ruins|tiyatro|theatre|höyük|arkeolojik|archaeolog|tapına|temple|nekropol|necropolis/i,'Aphrodisias'],
  ['kale',/kale|castle|fortress|hisar|surları|\bsur\b|walls|\bfort\b|kule|tower/i,'Rumelihisarı'],
  ['cami',/cami|mosque|külliye|mescit|medrese|madrasa|türbe|tomb|kümbet|mausoleum|tekke|dergah/i,'Süleymaniye Mosque'],
  ['kilise',/kilise|church|manastır|monaster|katedral|cathedral|sinagog|synagogue|bazilika|basilica/i,'Cathedral of the Holy Cross, Aghtamar'],
  ['saray',/saray|palace|köşk|konak|mansion|kasr|kasır|yalı/i,'Dolmabahçe Palace'],
  ['han',/köprü|bridge|\bhan\b|hanı|kervansaray|caravanserai|bedesten|çarşı|bazaar|su kemeri|aqueduct/i,'Sultan Han'],
  ['kaya',/yeraltı|underground|kaya|rock|mağara|cave|vadi|valley|obruk/i,'Derinkuyu underground city']];
const ALL=()=>GUIDES.flatMap(g=>GP(g).map(i=>({i,g})));
const catList=k=>{const c=CATS.find(x=>x[0]===k);return ALL().filter(({i})=>k==='museum'?i.cat==='museum':i.cat==='hist'&&c[1].test(nameOf(i)+' '+i.name.join(' ')))};
let PHOTOS={};
const photoImg=(title,alt)=>{const p=PHOTOS[title];return p?`<img src="${esc(p.src)}" alt="${esc(alt||'')}" loading="lazy" decoding="async" onerror="this.remove()">`:''};
const credTxt=title=>{const p=PHOTOS[title];return p?`${t('photo')}: ${p.author||'Wikimedia Commons'} · ${p.lic}`:''};
function renderStats(){
  const all=ALL(),mus=all.filter(x=>x.i.cat==='museum').length;
  const fmt=n=>n.toLocaleString(LOC());
  $('#stats').innerHTML=[[GUIDES.length,'statIl'],[all.length,'statPlace'],[mus,'statMuseum']].map(([n,k])=>`<div class="stat"><b data-n="${n}">${fmt(n)}</b><span>${esc(t(k))}</span></div>`).join('');
  if(RM||!('IntersectionObserver' in window))return;
  const io=new IntersectionObserver(es=>{if(!es.some(e=>e.isIntersecting))return;io.disconnect();
    $$('#stats b').forEach(b=>{const n=+b.dataset.n,t0=performance.now();const step=now=>{const k=Math.min(1,(now-t0)/1100);b.textContent=fmt(Math.round(n*(1-Math.pow(1-k,3))));if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)})});
  io.observe($('#stats'));
}
function renderVitrin(){
  $('#vtrack').innerHTML=VITRIN.map(f=>{const i=featItem(f);if(!i)return'';if(PHOTOS[f[2]]&&!i.thumb)i.thumb=PHOTOS[f[2]].src;const g=GUIDES.find(x=>x.id===f[0]);
    return `<button class="vcard" data-id="${esc(i.id)}">${photoImg(f[2],nameOf(i))}<span class="vc-shade"></span>${PHOTOS[f[2]]?`<span class="vc-cred">${esc(credTxt(f[2]))}</span>`:''}
    <span class="vc-txt"><b>${esc(nameOf(i))}</b><small>${esc(g.il)}</small><em>${esc(L2(i.note))}</em></span></button>`}).join('');
  $('#vtPrev').setAttribute('aria-label',t('prev'));$('#vtNext').setAttribute('aria-label',t('next'));
}
function renderCats(){
  $('#ctiles').innerHTML=CATS.map(([k,,ph])=>`<button class="ctile" data-cat="${k}" style="background:${k==='museum'?CAT.museum.c:CAT.hist.c}">${photoImg(ph)}<span class="ct-shade"></span>
    <span class="ct-t"><b>${esc(t('c_'+k))}</b><small>${esc(t('nPlaces',catList(k).length))}</small></span></button>`).join('');
}
function openCat(k){
  SFQ='';
  const list=catList(k).sort((a,b)=>(a.i.auto-b.i.auto)||a.g.il.localeCompare(b.g.il,'tr')),N=150;
  const ph=CATS.find(x=>x[0]===k)[2];
  $('#sheetBody').innerHTML=`${PHOTOS[ph]?`<img class="hero-img" alt="" src="${esc(PHOTOS[ph].src)}" onerror="this.remove()">`:''}<div class="sb"><span class="tag" style="background:${k==='museum'?CAT.museum.c:CAT.hist.c}">${esc(t('catAllTr',list.length))}</span><h2>${esc(t('c_'+k))}</h2>
    <div class="actions" style="margin:8px 0 4px"><button class="sec" data-close>${esc(t('close'))}</button></div>
    ${sfHTML(N)}<ul class="gl">${list.map(({i,g})=>rowHTML(i,`${g.il} · ${kindOf(i)}`)).join('')}</ul><p class="note sfempty" hidden>${esc(t('sfNone'))}</p>
    ${list.length>N?`<p class="note catmore" style="margin-top:12px">${esc(t('catMore',N,list.length))}</p>`:''}
    ${PHOTOS[ph]?`<p class="note">${Covers.credit(PHOTOS[ph],LANG)}</p>`:''}</div>`;
  sfRun();openSheet('cat:'+k);$('#sheet').scrollTop=0;
}
let showT=0;
function heroShow(){
  const box=$('#hshow'),list=VITRIN.slice(0,6).filter(f=>PHOTOS[f[1+1]]);if(!list.length)return;
  box.innerHTML=list.map((f,k)=>`<img src="${esc(PHOTOS[f[2]].src)}" alt="" decoding="async"${k?' loading="lazy"':''} class="${k?'':'on'}">`).join('')+`<button type="button" class="hs-open">${esc(t('readStory'))}</button><figcaption></figcaption>`;
  box.hidden=false;let k=0;
  box.onclick=e=>{if(e.target.closest('a'))return;const i=featItem(list[k]);if(i)openItem(i.id)};
  box.closest('.scene').removeAttribute('aria-hidden');
  const cap=()=>{const f=list[k],i=featItem(f);$('#hshow figcaption').innerHTML=`<b>${esc(i?nameOf(i):f[1])}</b>${Covers.credit(PHOTOS[f[2]],LANG)}`};
  cap();clearInterval(showT);if(RM||list.length<2)return;
  showT=setInterval(()=>{if(document.hidden)return;const im=$$('#hshow img');im[k].classList.remove('on');k=(k+1)%list.length;im[k].classList.add('on');cap()},6000);
}
function renderShowcase(){renderStats();renderVitrin();renderCats();renderRegions();renderWorldShow()}
$('#wtPrev').addEventListener('click',()=>$('#wtrack').scrollBy({left:-$('#wtrack').clientWidth*.8,behavior:RM?'auto':'smooth'}));
$('#wtNext').addEventListener('click',()=>$('#wtrack').scrollBy({left:$('#wtrack').clientWidth*.8,behavior:RM?'auto':'smooth'}));
/* dünya verisini, dünya bölümü ya da rehberler ekrana yaklaşınca yükle */
if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){io.disconnect();loadWorld().catch(()=>{})}},{rootMargin:'600px'});
  ['#dunya','#rehberler'].forEach(q=>$(q)&&io.observe($(q)))}else loadWorld().catch(()=>{});
$('#vtPrev').addEventListener('click',()=>$('#vtrack').scrollBy({left:-$('#vtrack').clientWidth*.8,behavior:RM?'auto':'smooth'}));
$('#vtNext').addEventListener('click',()=>$('#vtrack').scrollBy({left:$('#vtrack').clientWidth*.8,behavior:RM?'auto':'smooth'}));
$('#vtrack').addEventListener('keydown',e=>{if(e.key==='ArrowRight')$('#vtNext').click();if(e.key==='ArrowLeft')$('#vtPrev').click()});
document.addEventListener('click',e=>{
  const v=e.target.closest('.vcard');if(v){openItem(v.dataset.id);return}
  const fa=e.target.closest('[data-act]');if(fa){if(fa.dataset.act==='loc')locate();else{const q=$('#heroQ');q.scrollIntoView({behavior:RM?'auto':'smooth',block:'center'});setTimeout(()=>q.focus({preventScroll:true}),RM?0:350)}return}
  const c=e.target.closest('[data-cat]');if(c){openCat(c.dataset.cat);return}
  const gt=e.target.closest('[data-gtab]');if(gt){if(GTAB!==gt.dataset.gtab){GTAB=gt.dataset.gtab;REGSEL='';showAllG=false;$('#gfilter').placeholder=t(GTAB==='world'?'worldFilter':'guideFilter');renderRegions();renderGuides()}return}
  const r=e.target.closest('[data-reg]');if(r){REGSEL=r.dataset.reg;showAllG=false;renderRegions();renderGuides();return}
});
if(window.Covers?.photos){
  const titles=[...VITRIN.map(f=>f[2]),...CATS.map(c=>c[2])];
  Covers.photos(titles,1280).then(p=>{PHOTOS=p||{};renderVitrin();renderCats();heroShow()});
}

applyI18n();
window.Covers?.load().then(()=>renderGuides());
if('serviceWorker' in navigator&&location.protocol.startsWith('http'))navigator.serviceWorker.register('sw.js').catch(()=>{});
const q0=new URLSearchParams(location.search).get('q');
if(q0){$('#heroQ').value=q0;search(q0)}
const g0=new URLSearchParams(location.search).get('g');
if(g0&&GUIDES.some(g=>g.id===g0)){document.getElementById('rehberler').scrollIntoView();openGuide(g0)}
else if(g0&&/^w-[a-z]{2}$/.test(g0))loadWorld().then(()=>{if(findG(g0)){GTAB='world';renderRegions();renderGuides();document.getElementById('rehberler').scrollIntoView();openGuide(g0)}}).catch(()=>{});
const y0=new URLSearchParams(location.search).get('yer');
if(y0){const m=/^g-([a-z0-9-]+)-\d+$/.exec(y0),g=m&&GUIDES.find(x=>x.id===m[1]);if(g){GP(g);if(REG.has(y0))setTimeout(()=>openItem(y0),50)}}
const l0=new URLSearchParams(location.search).get('liste');
if(l0){try{history.replaceState(null,'',location.pathname+location.hash)}catch{}
  readListParam(l0).then(a=>a.length?openIncoming(a):toast(t('sharedBad'))).catch(()=>toast(t('sharedBad')))}
navigator.permissions?.query({name:'geolocation'}).then(p=>{if(p.state==='granted'){
  navigator.geolocation.getCurrentPosition(p=>{S.me={lat:p.coords.latitude,lon:p.coords.longitude};setMe();renderFavs();if(S.started)render()},()=>{})}}).catch(()=>{});

/* uygulama (iOS/Android) eklentisi için küçük köprü: yer açma, vitrin listesi, metinler */
window.Gezgin={open:id=>openItem(id),showcase:()=>VITRIN.map(f=>{const i=featItem(f);return i?{id:i.id,name:nameOf(i)}:null}).filter(Boolean),t:(k,...a)=>t(k,...a),lang:()=>LANG,toast};
window.GezginNative?.ready?.();
/* yeni özellikler (ozellik.js: plan, Gezgin AI, pasaport, puan, eşitleme) için iç köprü */
window.GZ={map,GUIDES:()=>GUIDES,WORLD,findG,isW,gName,loadWorld,loadCountry,GP,REG,openItem,openSheet,closeSheet,
  FAVS:()=>FAVS,setFavs:a=>{FAVS=a;saveFavs()},VIS:()=>VIS,setVis:v=>{VIS=v;saveVis()},isFav,slim,toggleFav,refreshViews,
  t,lang:()=>LANG,esc,dist,S:()=>S,nameOf,kindOf,L2,CAT,toast,store,photo:title=>PHOTOS[title],summaryFor,getJSON};
window.dispatchEvent(new Event('gz-ready'));
}
