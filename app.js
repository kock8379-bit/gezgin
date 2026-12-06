/* Gezgin – uygulama mantığı */
{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store={get(k,d){try{return localStorage.getItem(k)??d}catch{return d}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const today=()=>{const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};

let LANG=store.get('gz-lang',(navigator.language||'tr').startsWith('tr')?'tr':'en');
const t=(k,...a)=>{const v=I18N[LANG][k]??I18N.tr[k]??k;return typeof v==='function'?v(...a):v};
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
const wikiCat=s=>{if(BAD.test(s))return null;for(const[r,c]of WGOOD)if(r.test(s))return c;return null};

const REG=new Map();               // id -> yer
let S={me:null,center:null,place:'',items:[],filter:'all',note:'',hasTM:false,started:false};
let FAVS=[];try{FAVS=JSON.parse(store.get('gz-favs','[]'))||[]}catch{FAVS=[]}
const saveFavs=()=>{store.set('gz-favs',JSON.stringify(FAVS));$('#favCount').textContent=FAVS.length};
const isFav=id=>FAVS.some(f=>f.id===id);
/* son bakılan bölgeler: internet yokken gösterebilmek için bu cihazda saklanır */
let AREAS=[];try{AREAS=JSON.parse(store.get('gz-areas','[]'))||[]}catch{AREAS=[]}
const slim=i=>{const o={id:i.id,cat:i.cat,name:i.name,lat:i.lat,lon:i.lon,kind:i.kind,kindKey:i.kindKey,thumb:i.thumb,wiki:i.wiki,wd:i.wd,url:i.url,date:i.date,venue:i.venue};
  if(i.tags){o.tags={};for(const k of['website','contact:website','opening_hours','heritage','fee','charge','wheelchair','start_date','construction_date','historic:civilization','historic:period','architect','description','addr:street','addr:housenumber','addr:district','addr:suburb','phone','contact:phone'])if(i.tags[k])o.tags[k]=i.tags[k]}
  return o};
function saveArea(R){const a={lat:S.center.lat,lon:S.center.lon,place:S.place,R,lang:LANG,ts:Date.now(),items:S.items.filter(i=>i.cat!=='event').map(slim)};
  AREAS=[a,...AREAS.filter(x=>dist(x.lat,x.lon,a.lat,a.lon)>300)].slice(0,6);
  while(AREAS.length){try{localStorage.setItem('gz-areas',JSON.stringify(AREAS));break}catch{AREAS.pop()}}}
const savedArea=()=>AREAS.filter(a=>dist(a.lat,a.lon,S.center.lat,S.center.lon)<Math.max(1500,a.R/2)).sort((a,b)=>(a.lang===LANG?0:1)-(b.lang===LANG?0:1))[0];
const fmtTs=ts=>new Date(ts).toLocaleString(LANG==='tr'?'tr-TR':'en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});
const recentHTML=()=>AREAS.length?`<p>${esc(t('recentAreas'))}</p><div class="links">${AREAS.map((a,k)=>`<button class="btn sec" data-area="${k}">${esc(a.place)}</button>`).join('')}</div>`:'';

/* ---------- harita ---------- */
const map=L.map('map').setView([39,35],5);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(map);
const layer=L.layerGroup().addTo(map);let meMarker=null,areaCircle=null;
const pinIcon=c=>L.divIcon({className:'',html:`<div class="pin" style="background:${c}"></div>`,iconSize:[26,26],iconAnchor:[13,26]});

/* ---------- yardımcılar ---------- */
function dist(a,b,c,d){const R=6371e3,r=Math.PI/180,x=(c-a)*r,y=(d-b)*r;const h=Math.sin(x/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin(y/2)**2;return 2*R*Math.asin(Math.sqrt(h))}
const fmtD=m=>m<1000?`${Math.round(m/10)*10} m`:`${(m/1000).toFixed(m<10000?1:0).replace('.',LANG==='tr'?',':'.')} km`;
const howLong=m=>{const w=Math.round(m/1000/4.8*60);if(w<=45)return t('walk',Math.max(1,w));if(m<300000)return t('drive',Math.max(5,Math.round(m/1000/40*60)));return t('driveH',(m/1000/80).toFixed(1))};
const norm=s=>String(s||'').toLocaleLowerCase('tr').replace(/[^a-zçğıöşü0-9]/g,'');
async function getJSON(url,opt){const r=await fetch(url,opt);if(!r.ok)throw new Error(r.status);return r.json()}
function status(html){$('#status').innerHTML=html;$('#status').hidden=!html}
const origin=()=>S.me||S.center;
const fromMe=()=>!!S.me&&!!S.center&&dist(S.me.lat,S.me.lon,S.center.lat,S.center.lon)<30000;
const dFrom=i=>{const o=S.me||(S.center&&S.items.includes(i)?S.center:null);return o?dist(o.lat,o.lon,i.lat,i.lon):null};
const kindOf=i=>i.kindKey?(i.kindKey.startsWith('h:')?L2(HIST[i.kindKey.slice(2)]):t(i.kindKey)):L2(i.kind)||'';
const nameOf=i=>L2(i.name);
function toast(msg){const e=$('#toast');e.textContent=msg;e.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('show'),1800)}
const goExplore=()=>document.getElementById('kesfet').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});

/* ---------- dil ---------- */
function applyI18n(){
  document.documentElement.lang=LANG;
  $$('[data-i]').forEach(e=>e.textContent=t(e.dataset.i));
  $$('[data-ph]').forEach(e=>e.placeholder=t(e.dataset.ph));
  $('#langBtn').textContent=LANG==='tr'?'EN':'TR';
  renderGuides();renderFavs();
  if(S.started){renderWhere();renderChips();render()}
}

/* ---------- konum & arama ---------- */
function locate(){
  S.started=true;goExplore();
  if(!('geolocation' in navigator))return status(`<p>${esc(t('noGeo'))}</p>`);
  status(`<div class="spin"></div><p>${esc(t('locating'))}</p>`);
  navigator.geolocation.getCurrentPosition(async p=>{
    S.me={lat:p.coords.latitude,lon:p.coords.longitude};S.center={...S.me};
    if(meMarker)meMarker.remove();
    meMarker=L.marker([S.me.lat,S.me.lon],{icon:L.divIcon({className:'',html:'<div class="me"></div>',iconSize:[18,18]}),zIndexOffset:1000}).addTo(map);
    await reverse();load();renderFavs()},
   e=>status(`<p>${esc(e.code===1?t('locDenied'):t('locFail'))}</p>`),{enableHighAccuracy:true,timeout:15000,maximumAge:60000});
}
async function reverse(){
  try{const r=await getJSON(`https://nominatim.openstreetmap.org/reverse?format=json&zoom=14&accept-language=${LANG}&lat=${S.center.lat}&lon=${S.center.lon}`);
    const a=r.address||{};S.place=[a.suburb||a.town||a.village||a.neighbourhood,a.city||a.province||a.state].filter(Boolean).join(', ')}
  catch{S.place=t('hereYou')}
}
async function search(q){
  S.started=true;goExplore();$('#q').value=q;
  status(`<div class="spin"></div><p>“${esc(q)}” ${esc(t('searching'))}</p>`);
  try{const r=await getJSON(`https://nominatim.openstreetmap.org/search?format=json&limit=1&addressdetails=1&accept-language=${LANG}&q=${encodeURIComponent(q)}`);
    if(!r.length)throw 0;const a=r[0].address||{};
    S.center={lat:+r[0].lat,lon:+r[0].lon};
    S.place=[r[0].name,a.city||a.province||a.state].filter((v,i,x)=>v&&x.indexOf(v)===i).join(', ')||r[0].display_name.split(',')[0];
    load()}
  catch{const a=AREAS.find(a=>norm(a.place).includes(norm(q)));if(a&&norm(q))return goTo(a.lat,a.lon,a.place);
    if(!navigator.onLine)return status(`<h3>${esc(t('offline'))}</h3><p>${esc(t('offlineSearch'))}</p>${recentHTML()}`);
    status(`<h3>${esc(t('notFound'))}</h3><p>${esc(t('notFoundD'))}</p>`)}
}
function goTo(lat,lon,place){S.started=true;S.center={lat,lon};S.place=place;goExplore();load()}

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
async function fromTM(R){
  const key=store.get('tmKey','');if(!key)return null;
  const day=$('#date').value||today();
  const d=await getJSON(`https://app.ticketmaster.com/discovery/v2/events.json?apikey=${encodeURIComponent(key)}&latlong=${S.center.lat},${S.center.lon}&radius=${Math.max(5,Math.ceil(R/1000))}&unit=km&classificationName=music&startDateTime=${day}T00:00:00Z&endDateTime=${day}T23:59:59Z&size=100&sort=date,asc&locale=*`);
  return (d._embedded?.events||[]).map(e=>{const v=e._embedded?.venues?.[0]||{};const lat=+v.location?.latitude,lon=+v.location?.longitude;if(!lat)return null;
    const g=e.classifications?.[0]?.genre?.name;
    return{id:'t'+e.id,cat:'event',kind:g&&g!=='Undefined'?g:'',kindKey:g&&g!=='Undefined'?null:'concert',name:e.name,lat,lon,
      thumb:(e.images||[]).sort((a,b)=>a.width-b.width).find(i=>i.width>=200)?.url,url:e.url,date:e.dates?.start?.dateTime||e.dates?.start?.localDate,venue:v.name,info:e.info||e.pleaseNote||''}}).filter(Boolean);
}

let loadId=0;
async function load(note){
  const my=++loadId;S.started=true;
  status(`<div class="spin"></div><p>${esc(S.place)} ${esc(t('around'))}</p>`);$('#list').innerHTML='';layer.clearLayers();$('#chips').innerHTML='';
  renderWhere();
  const R=+$('#radius').value;
  if(areaCircle)areaCircle.remove();
  areaCircle=L.circle([S.center.lat,S.center.lon],{radius:R,color:'#7a2e1d',weight:1.5,fillOpacity:.04}).addTo(map);
  map.invalidateSize();map.fitBounds(areaCircle.getBounds(),{padding:[10,10]});
  const res=await Promise.allSettled([fromOSM(R),fromWiki(R,LANG),fromTM(R)]);if(my!==loadId)return;
  if(res[0].status==='rejected'){const a=savedArea();
    if(a){$('#radius').value=a.R;S.items=a.items.map(x=>(x.dc=dist(S.center.lat,S.center.lon,x.lat,x.lon),x));S.items.forEach(i=>REG.set(i.id,i));S.hasTM=false;
      areaCircle.setRadius(a.R);map.fitBounds(areaCircle.getBounds(),{padding:[10,10]});
      S.note=t('offlineSaved',fmtTs(a.ts));status('');renderChips();render();return}
    if(!navigator.onLine&&res[1].status==='rejected'){status(`<h3>${esc(t('offline'))}</h3><p>${esc(t('offlineNone'))}</p>${recentHTML()}`);return}}
  let [osm,wiki,ev]=res.map(r=>r.status==='fulfilled'?r.value:[]);osm=osm||[];wiki=wiki||[];
  if(wiki.length<5){try{wiki=wiki.concat(await fromWiki(R,LANG==='tr'?'en':'tr'))}catch{}}
  const seenW=new Set(osm.map(o=>o.wiki&&o.wiki.toLowerCase())),seenN=new Set(osm.flatMap(o=>o.name.map(norm)));
  for(const w of wiki){const o=osm.find(o=>o.name.some(n=>norm(n)===norm(w.name)));if(o&&!o.thumb)o.thumb=w.thumb}
  wiki=wiki.filter((w,i,a)=>!seenW.has(w.wiki.toLowerCase())&&!seenN.has(norm(w.name))&&a.findIndex(x=>norm(x.name)===norm(w.name))===i);
  S.items=[...(ev||[]),...osm,...wiki].map(x=>(x.dc=dist(S.center.lat,S.center.lon,x.lat,x.lon),x)).filter(x=>x.dc<=R*1.05);
  S.items.forEach(i=>REG.set(i.id,i));
  S.hasTM=ev!==null&&res[2].status==='fulfilled';
  const nx=[1000,3000,5000,10000,20000].find(x=>x>R);
  if(S.items.filter(i=>i.cat!=='event').length<5&&nx&&res[0].status==='fulfilled'){$('#radius').value=nx;return load(t('widened',fmtD(R),fmtD(nx)))}
  S.note=[note,res[0].status==='rejected'?t('osmFail'):'',S.me&&!fromMe()?t('distFromYou'):''].filter(Boolean).join(' ');
  status(S.items.length?'':`<h3>${esc(t('empty'))}</h3><p>${esc(t('emptyD'))}</p>`);
  if(res[0].status==='fulfilled'&&S.items.length)saveArea(R);
  renderChips();render();
}

/* ---------- keşif listesi ---------- */
function renderWhere(){if(S.center)$('#where').textContent=`${S.me&&fromMe()?t('youAt'):t('searched')} ${S.place}`}
function renderChips(){
  const cnt={};S.items.forEach(i=>cnt[i.cat]=(cnt[i.cat]||0)+1);
  $('#chips').innerHTML=['all','hist','museum','event'].map(k=>`<button class="chip" data-f="${k}" aria-pressed="${S.filter===k}">${k==='all'?'':`<i style="background:${CAT[k].c}"></i>`}${esc(t(k))} <b>${k==='all'?S.items.length:cnt[k]||0}</b></button>`).join('');
}
const rowHTML=i=>{const c=CAT[i.cat],d=dFrom(i);const sub=i.cat==='event'?[fmtDate(i.date),i.venue].filter(Boolean).join(' · '):kindOf(i);
  return `<li><button class="item" data-id="${esc(i.id)}"><span class="ic" style="background:${c.c}">${i.thumb?`<img loading="lazy" alt="" src="${esc(i.thumb)}">`:svg(c.p)}${isFav(i.id)?'<span class="fav-dot">♥</span>':''}</span>
  <span><span class="t">${esc(nameOf(i))}</span><span class="s">${esc(sub)}</span></span>${d==null?'<span></span>':`<span class="d">${fmtD(d)}<small>${esc(howLong(d))}</small></span>`}</button></li>`};
function render(){
  const list=S.items.filter(i=>S.filter==='all'||i.cat===S.filter).sort((a,b)=>dFrom(a)-dFrom(b));
  layer.clearLayers();
  list.forEach(i=>L.marker([i.lat,i.lon],{icon:pinIcon(CAT[i.cat].c),title:nameOf(i)}).on('click',()=>openItem(i.id)).addTo(layer));
  let html=S.note?`<li class="note">${esc(S.note)}</li>`:'';
  if(S.items.length&&(S.filter==='event'||S.filter==='all')&&!S.items.some(i=>i.cat==='event'))html+=eventHelp(S.filter==='all');
  html+=list.slice(0,250).map(rowHTML).join('');
  $('#list').innerHTML=html;
}
function fmtDate(s){if(!s)return'';const d=new Date(s.length===10?s+'T12:00':s);
  return d.toLocaleString(LANG==='tr'?'tr-TR':'en-GB',{day:'numeric',month:'long',weekday:'short',...(s.length>10?{hour:'2-digit',minute:'2-digit'}:{})})}
function eventHelp(compact){
  const day=$('#date').value||today(),city=(S.place.split(',').pop()||S.place).trim(),q=encodeURIComponent(city);
  const dTxt=new Date(day+'T12:00').toLocaleDateString(LANG==='tr'?'tr-TR':'en-GB',{day:'numeric',month:'long'});
  if(compact)return `<li class="note">${esc(S.hasTM?t('noConcert',dTxt):t('seeConcertTab'))}</li>`;
  return `<li class="status"><h3>${esc(t('concertsOn',dTxt))}</h3><p>${esc(S.hasTM?t('noTMhere'):t('noTM'))}</p>
  <div class="links"><a href="https://www.biletix.com/search/TURKIYE/tr?searchq=${q}" target="_blank" rel="noopener">Biletix · ${esc(city)}</a>
  <a href="https://www.bubilet.com.tr/arama?q=${q}" target="_blank" rel="noopener">Bubilet · ${esc(city)}</a>
  <a href="https://www.passo.com.tr/tr/arama?query=${q}" target="_blank" rel="noopener">Passo · ${esc(city)}</a>
  <a href="https://www.google.com/search?q=${encodeURIComponent(city+(LANG==='tr'?' konser ':' concerts ')+dTxt)}" target="_blank" rel="noopener">Google · ${esc(city)} ${esc(dTxt)}</a></div></li>`;
}

/* ---------- Vikipedi ---------- */
async function wikiSummary(lang,title){
  try{return await getJSON(`https://${lang}.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.replace(/ /g,'_'))}`)}catch{return null}}
async function wikiFind(lang,q){
  try{const d=await getJSON(`https://${lang}.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(q)}&srlimit=1&format=json&origin=*`);
    const h=d.query?.search?.[0];return h?wikiSummary(lang,h.title):null}catch{return null}}
async function wikidataLinks(q){try{const d=await getJSON(`https://www.wikidata.org/wiki/Special:EntityData/${q}.json`);const e=d.entities[q];
  return{tr:e.sitelinks?.trwiki?.title,en:e.sitelinks?.enwiki?.title,desc:e.descriptions?.[LANG]?.value||e.descriptions?.en?.value}}catch{return null}}
async function summaryFor(i){
  if(i.guide){let w=await wikiSummary(LANG,nameOf(i));if(!w||w.type==='disambiguation'||!w.extract)w=await wikiFind(LANG,nameOf(i));return{w}}
  let lang,title,desc='';
  if(i.wd){const l=await wikidataLinks(i.wd);if(l){if(l[LANG]){lang=LANG;title=l[LANG]}else if(l.tr||l.en){lang=l.tr?'tr':'en';title=l.tr||l.en}desc=l.desc||''}}
  if(!title&&i.wiki){const m=/^([a-z-]+):(.+)$/.exec(i.wiki);if(m){lang=m[1];title=m[2]}}
  const w=title?await wikiSummary(lang,title):null;return{w,desc};
}

/* ---------- detay kartı ---------- */
function notesFrom(i){const g=i.tags||{},n=[],add=(k,v)=>v&&n.push([t(k),v]);const d=dFrom(i);
  add('type',kindOf(i));if(d!=null)add(S.me?'distYou':'distC',`${fmtD(d)} · ${howLong(d)}`);
  if(i.cat==='event'){add('date',fmtDate(i.date));add('venue',i.venue)}
  if(i.guide)add('note',L2(i.note));
  add('built',g.start_date||g.construction_date);add('period',g['historic:civilization']||g['historic:period']);add('architect',g.architect);
  add('heritage',g.heritage?t('heritageV'):'');add('hours',g.opening_hours);
  add('entry',g.fee==='no'?t('free'):g.fee==='yes'?t('paid'):g.charge||'');
  add('access',{yes:t('accYes'),limited:t('accLim'),no:t('accNo')}[g.wheelchair]);
  add('address',[g['addr:street'],g['addr:housenumber'],g['addr:district']||g['addr:suburb']].filter(Boolean).join(' '));add('phone',g.phone||g['contact:phone']);
  return n}
const favBtn=i=>`<button class="${isFav(i.id)?'on':'sec'}" data-fav="${esc(i.id)}">${esc(isFav(i.id)?t('inFav'):t('addFav'))}</button>`;
async function openItem(id){
  const i=REG.get(id)||FAVS.find(f=>f.id===id);if(!i)return;REG.set(i.id,i);
  const c=CAT[i.cat],d=dFrom(i);
  if(!i.guide&&S.started)map.setView([i.lat,i.lon],Math.max(map.getZoom(),15));
  const head=`<div class="sb"><span class="tag" style="background:${c.c}">${esc(t(i.cat))}</span><h2>${esc(nameOf(i))}</h2><div class="meta">${esc(kindOf(i))}${d!=null?` · ${fmtD(d)} ${esc(t('away'))}`:''}</div>`;
  $('#sheetBody').innerHTML=head+`<div class="spin" style="margin:20px auto"></div></div>`;openSheet(nameOf(i));
  const {w,desc:wdDesc}=await summaryFor(i);
  if(!$('#sheet').classList.contains('open')||$('#sheet').dataset.cur!==nameOf(i))return;
  let desc=i.info||i.tags?.description||(i.guide?'':wdDesc)||'';
  if(w?.extract)desc=w.extract.length>750?w.extract.slice(0,750).replace(/\s\S*$/,'')+'…':w.extract;
  if(!desc&&i.guide)desc=L2(i.note);
  const img=w?.thumbnail?.source?w.thumbnail.source.replace(/\/\d+px-/,'/640px-'):i.thumb;
  if(img&&!i.thumb){i.thumb=w.thumbnail.source;const f=FAVS.find(x=>x.id===i.id);if(f){f.thumb=i.thumb;saveFavs()}}
  const web=i.url||i.tags?.website||i.tags?.['contact:website'],wurl=w?.content_urls?.mobile?.page;
  $('#sheetBody').innerHTML=`${img?`<img class="hero-img" alt="" src="${esc(img)}" onerror="this.remove()">`:''}${head}
  <p>${desc?esc(desc):`<span style="color:var(--mute)">${esc(t('noDesc'))}</span>`}</p>
  <dl class="notes">${notesFrom(i).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl>
  <div class="actions">${favBtn(i)}<a href="https://www.google.com/maps/dir/?api=1&destination=${i.lat},${i.lon}" target="_blank" rel="noopener">${esc(t('route'))}</a>
  ${wurl?`<a class="sec" href="${esc(wurl)}" target="_blank" rel="noopener">${esc(t('readWiki'))}</a>`:''}
  ${web&&/^https?:/.test(web)?`<a class="sec" href="${esc(web)}" target="_blank" rel="noopener">${esc(i.cat==='event'?t('ticket'):t('site'))}</a>`:''}
  <button class="sec" data-close>${esc(t('close'))}</button></div></div>`;
}
function openSheet(cur){$('#sheet').dataset.cur=cur||'';$('#sheet').classList.add('open');$('#bg').classList.add('open')}
function closeSheet(){$('#sheet').classList.remove('open');$('#bg').classList.remove('open');$('#sheet').dataset.cur=''}
function toggleFav(id){
  const i=REG.get(id)||FAVS.find(f=>f.id===id);if(!i)return;
  if(isFav(id)){FAVS=FAVS.filter(f=>f.id!==id);toast(t('removed'))}
  else{FAVS.push({id:i.id,cat:i.cat,name:i.name,lat:i.lat,lon:i.lon,kind:i.kind,kindKey:i.kindKey,thumb:i.thumb,wiki:i.wiki,wd:i.wd,guide:i.guide,note:i.note,url:i.url,date:i.date,venue:i.venue,tags:i.tags?{website:i.tags.website,opening_hours:i.tags.opening_hours,heritage:i.tags.heritage,fee:i.tags.fee}:undefined});toast(t('added'))}
  saveFavs();$$(`[data-fav="${CSS.escape(id)}"]`).forEach(b=>{b.className=isFav(id)?'on':'sec';b.textContent=isFav(id)?t('inFav'):t('addFav')});
  renderFavs();if(S.started)render();
}

/* ---------- rehberler ---------- */
const GP=g=>g.p.map((p,k)=>{const it={id:`g-${g.id}-${k}`,guide:g.id,name:[p[0],p[1]],cat:p[2],lat:p[3],lon:p[4],note:[p[5],p[6]],kindKey:p[2]==='museum'?'museumK':'histPlace'};REG.set(it.id,it);return it});
const ART=['M10 90h80M20 90V60h60v30M30 60a20 20 0 0 1 40 0M15 90V35M85 90V35','M15 90c4-30 8-45 14-48c6 3 10 18 14 48M55 90c4-35 9-52 16-55c7 3 12 20 16 55','M10 90h80M18 90V45h64v45M14 45h72L50 22zM28 50v35M42 50v35M58 50v35M72 50v35'];
function renderGuides(){
  $('#guides').innerHTML=GUIDES.map((g,k)=>`<button class="gcard" data-guide="${g.id}" style="background:${g.col}">
   <svg class="bgs" viewBox="0 0 100 100" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"><path d="${ART[k%3]}"/></svg>
   <span class="cnt">${esc(t('places',g.p.length))}</span><h3>${esc(L2(g.n))}</h3><p>${esc(L2(g.r))}</p></button>`).join('');
}
function openGuide(id){
  const g=GUIDES.find(x=>x.id===id);if(!g)return;const items=GP(g);
  $('#sheetBody').innerHTML=`<div class="sb"><span class="tag" style="background:${g.col}">${esc(L2(g.r))}</span><h2>${esc(L2(g.n))}</h2>
   <div class="actions" style="margin:8px 0 4px"><button data-goguide="${g.id}">${esc(t('showMap'))}</button><button class="sec" data-close>${esc(t('close'))}</button></div>
   <ul class="gl">${items.map(rowHTML).join('')}</ul></div>`;
  openSheet('guide:'+id);
}

/* ---------- gezi listem ---------- */
function renderFavs(){
  $('#favCount').textContent=FAVS.length;
  if(!FAVS.length){$('#favBox').innerHTML=`<div class="status"><p>${esc(t('emptyList'))}</p></div>`;return}
  $('#favBox').innerHTML=`<ol class="favs">${FAVS.map((f,k)=>{const d=dFrom(f);return `<li class="fav"><div><button class="nm" data-open="${esc(f.id)}">${esc(nameOf(f))}</button>
   <span class="s">${esc(kindOf(f))}${d!=null?` · ${fmtD(d)}`:''}</span></div>
   <div class="ops"><button class="ib" data-mv="${k}" data-dir="-1" aria-label="${esc(t('up'))}" ${k===0?'disabled':''}>↑</button>
   <button class="ib" data-mv="${k}" data-dir="1" aria-label="${esc(t('down'))}" ${k===FAVS.length-1?'disabled':''}>↓</button>
   <button class="ib" data-rm="${esc(f.id)}" aria-label="${esc(t('remove'))}">✕</button></div></li>`}).join('')}</ol>
   <div class="lacts"><a class="btn" style="display:inline-flex;align-items:center;text-decoration:none" href="${routeURL()}" target="_blank" rel="noopener" id="routeLink">${esc(t('openRoute'))}</a>
   <button class="btn sec" id="copyList">${esc(t('copyList'))}</button><button class="btn sec" id="clearList">${esc(t('clear'))}</button></div>
   ${FAVS.length>(S.me?9:10)?`<p class="note">${esc(t('routeLimit'))}</p>`:''}`;
}
function routeURL(){
  const pts=FAVS.slice(0,S.me?9:10).map(f=>`${f.lat},${f.lon}`);if(!pts.length)return'#';
  const dest=pts.pop(),o=S.me?`${S.me.lat},${S.me.lon}`:pts.shift();
  return `https://www.google.com/maps/dir/?api=1${o?`&origin=${o}`:''}&destination=${dest}${pts.length?`&waypoints=${encodeURIComponent(pts.join('|'))}`:''}`;
}

/* ---------- ayarlar ---------- */
function openSettings(){
  $('#sheetBody').innerHTML=`<div class="sb set"><h2>${esc(t('settings'))}</h2>
  <label for="tm">${esc(t('tmLabel'))}</label><input id="tm" value="${esc(store.get('tmKey',''))}" placeholder="${esc(t('tmPh'))}" autocomplete="off">
  <p class="meta">${esc(t('privacy'))}</p>
  <div class="actions"><button id="saveSet">${esc(t('save'))}</button><button class="sec" data-close>${esc(t('close'))}</button></div></div>`;openSheet('settings');
}

/* ---------- olaylar ---------- */
$('#date').value=today();$('#date').min=today();
$('#radius').value=store.get('gz-radius','5000');
$('#heroForm').addEventListener('submit',e=>{e.preventDefault();const q=$('#heroQ').value.trim();if(q){$('#heroQ').blur();search(q)}});
$('#searchForm').addEventListener('submit',e=>{e.preventDefault();const q=$('#q').value.trim();if(q){$('#q').blur();search(q)}});
$('#heroLoc').addEventListener('click',locate);$('#locBtn').addEventListener('click',locate);
$('#setBtn').addEventListener('click',openSettings);
$('#langBtn').addEventListener('click',()=>{LANG=LANG==='tr'?'en':'tr';store.set('gz-lang',LANG);closeSheet();applyI18n();if(S.center)load()});
$('#radius').addEventListener('change',()=>{store.set('gz-radius',$('#radius').value);if(S.center)load()});
$('#date').addEventListener('change',()=>{if(S.center)load()});
$('#bg').addEventListener('click',closeSheet);
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeSheet()});
let clearArmed=false;
document.addEventListener('click',async e=>{
  const T=e.target;
  const it=T.closest('.item');if(it)return openItem(it.dataset.id);
  const ch=T.closest('.chip');if(ch){S.filter=ch.dataset.f;renderChips();render();return}
  const gc=T.closest('[data-guide]');if(gc)return openGuide(gc.dataset.guide);
  const gg=T.closest('[data-goguide]');if(gg){const g=GUIDES.find(x=>x.id===gg.dataset.goguide);closeSheet();return goTo(g.c[0],g.c[1],L2(g.n))}
  const fv=T.closest('[data-fav]');if(fv)return toggleFav(fv.dataset.fav);
  const op=T.closest('[data-open]');if(op)return openItem(op.dataset.open);
  const ar=T.closest('[data-area]');if(ar){const a=AREAS[+ar.dataset.area];if(a)return goTo(a.lat,a.lon,a.place)}
  const mv=T.closest('[data-mv]');if(mv){const k=+mv.dataset.mv,j=k+(+mv.dataset.dir);[FAVS[k],FAVS[j]]=[FAVS[j],FAVS[k]];saveFavs();return renderFavs()}
  const rm=T.closest('[data-rm]');if(rm){FAVS=FAVS.filter(f=>f.id!==rm.dataset.rm);saveFavs();renderFavs();if(S.started)render();return}
  if(T.id==='clearList'){if(!clearArmed){clearArmed=true;T.textContent=t('confirmClear');setTimeout(()=>{clearArmed=false;const b=$('#clearList');if(b)b.textContent=t('clear')},3000);return}
    FAVS=[];saveFavs();renderFavs();if(S.started)render();return}
  if(T.id==='copyList'){const txt=FAVS.map((f,k)=>`${k+1}. ${nameOf(f)} – https://www.google.com/maps/search/?api=1&query=${f.lat},${f.lon}`).join('\n');
    try{await navigator.clipboard.writeText(txt);toast(t('copied'))}catch{toast(t('copyFail'))}return}
  if(T.closest('[data-close]'))return closeSheet();
  if(T.id==='saveSet'){store.set('tmKey',$('#tm').value.trim());closeSheet();if(S.center)load()}
});
applyI18n();
if('serviceWorker' in navigator&&location.protocol.startsWith('http'))navigator.serviceWorker.register('sw.js').catch(()=>{});
navigator.permissions?.query({name:'geolocation'}).then(p=>{if(p.state==='granted'){
  navigator.geolocation.getCurrentPosition(p=>{S.me={lat:p.coords.latitude,lon:p.coords.longitude};renderFavs();
    meMarker=L.marker([S.me.lat,S.me.lon],{icon:L.divIcon({className:'',html:'<div class="me"></div>',iconSize:[18,18]}),zIndexOffset:1000}).addTo(map)},()=>{})}}).catch(()=>{});
}
