/* Gezgin AI sohbet paneli: ekranın köşesindeki düğmeye basınca açılır.
   Sunucu (worker /ai/sohbet) yalnızca bizim gönderdiğimiz gerçek yerlerden öneri yapar; önerilen yerler tıklanabilir kart olur. */
(function(){
const API='https://gezgin-api.gezginharita.workers.dev';
const TX={
tr:{btn:'Gezgin AI',title:'Gezgin AI',sub:'Gezi asistanın',ph:'Bir şey sor… (ör. Mardin’de 1 gün)',send:'Gönder',close:'Kapat',clear:'Yeni sohbet',
 hi:'Merhaba! Ben Gezgin AI. Nereye gitmek istediğini, ne kadar vaktin olduğunu ya da neleri sevdiğini yaz; sitedeki gerçek yerlerden sana öneri yapayım.',
 ex:['Yakınımda ne gezebilirim?','İstanbul’da 1 günde ne görmeliyim?','Kapadokya için 2 günlük plan','Yağmurlu günde Ankara’da ne yapılır?'],
 wait:'Düşünüyorum…',err:'Bağlantı kurulamadı, biraz sonra tekrar dene.',note:'Gezgin AI hata yapabilir; saatleri ve ücretleri gitmeden kontrol et.',near:'yakınım'},
en:{btn:'Gezgin AI',title:'Gezgin AI',sub:'Your travel assistant',ph:'Ask anything… (e.g. 1 day in Rome)',send:'Send',close:'Close',clear:'New chat',
 hi:'Hi! I’m Gezgin AI. Tell me where you’re going, how much time you have or what you love, and I’ll suggest real places from Gezgin.',
 ex:['What can I visit near me?','What should I see in Istanbul in one day?','A 2-day plan for Cappadocia','Rainy day ideas in Ankara'],
 wait:'Thinking…',err:'Couldn’t connect, please try again shortly.',note:'Gezgin AI can make mistakes; check hours and tickets before you go.',near:'near'}};

function start(){
const G=window.GZ;if(!G)return;
const T=k=>(G.lang()==='tr'?TX.tr:TX.en)[k];
const esc=G.esc,store=G.store,$=s=>document.querySelector(s);
const fold=s=>String(s||'').toLocaleLowerCase('tr').replace(/ı/g,'i').normalize('NFD').replace(/[̀-ͯ]/g,'');
const SK='gz-sohbet';
const jget=(k,d)=>{try{const v=JSON.parse(store.get(k,'null'));return v??d}catch{return d}};
let msgs=jget(SK,[]);if(!Array.isArray(msgs))msgs=[];
let ctx=jget(SK+'-ctx',null),busy=false;if(ctx&&typeof ctx!=='object')ctx=null;

const css=document.createElement('style');css.textContent=`
.gzai-fab{position:fixed;inset-inline-end:max(16px,env(safe-area-inset-right));bottom:calc(18px + env(safe-area-inset-bottom));z-index:1900;display:flex;align-items:center;gap:8px;
 min-height:54px;padding:0 20px 0 16px;border-radius:27px;border:0;background:var(--brand);color:var(--cream);font:800 16px Figtree,sans-serif;cursor:pointer;
 box-shadow:0 10px 28px rgba(60,20,5,.35);transition:transform .15s}
.gzai-fab:hover{transform:translateY(-2px)}.gzai-fab svg{width:24px;height:24px}
.gzai-fab .dot{width:9px;height:9px;border-radius:50%;background:#7bd88f;box-shadow:0 0 0 2px var(--brand)}
body.gzai-on .gzai-fab{display:none}
.gzai{position:fixed;z-index:2100;inset-inline-end:max(16px,env(safe-area-inset-right));bottom:calc(16px + env(safe-area-inset-bottom));width:min(400px,calc(100vw - 32px));
 height:min(640px,calc(100dvh - 100px));display:flex;flex-direction:column;background:var(--card);color:var(--ink);border:1.5px solid var(--line);border-radius:22px;
 box-shadow:0 18px 50px rgba(40,15,5,.35);overflow:hidden;opacity:0;transform:translateY(16px) scale(.98);pointer-events:none;transition:opacity .18s,transform .18s}
body.gzai-on .gzai{opacity:1;transform:none;pointer-events:auto}
@media(max-width:600px){.gzai{inset:auto 0 0 0;width:100%;height:calc(100dvh - 60px - env(safe-area-inset-top));border-radius:22px 22px 0 0;border-bottom:0}}
.gzai-h{display:flex;align-items:center;gap:10px;padding:12px 12px 12px 16px;background:var(--brand);color:var(--cream)}
.gzai-h .av{width:38px;height:38px;border-radius:50%;background:var(--cream);color:var(--brand);display:grid;place-items:center;flex:none}.gzai-h .av svg{width:22px;height:22px}
.gzai-h b{display:block;font:800 18px/1.1 Fraunces,serif}.gzai-h small{opacity:.85;font-size:13px}
.gzai-h .sp{flex:1}.gzai-h button{min-width:44px;min-height:44px;border:0;border-radius:22px;background:transparent;color:var(--cream);cursor:pointer;font:700 14px Figtree,sans-serif;padding:0 10px}
.gzai-h button:hover{background:rgba(255,255,255,.14)}
.gzai-m{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;overscroll-behavior:contain}
.gzai-b{width:fit-content;max-width:88%;padding:10px 14px;border-radius:18px;line-height:1.5;font-size:15.5px;white-space:pre-wrap;overflow-wrap:anywhere}
.gzai-b.gz-ai{align-self:flex-start;background:var(--bg);border:1px solid var(--line);border-end-start-radius:6px}
.gzai-b.gz-me{align-self:flex-end;background:var(--brand);color:var(--cream);border-end-end-radius:6px}
.gzai-b.err{border-color:#b3261e;color:#b3261e}
.gzai-pl{display:flex;flex-direction:column;gap:6px;align-self:flex-start;width:88%}
.gzai-pl button{display:flex;flex-direction:column;align-items:flex-start;gap:1px;text-align:start;padding:9px 12px;border-radius:14px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;font:inherit}
.gzai-pl button:hover{border-color:var(--brand2)}.gzai-pl b{font-size:15px}.gzai-pl span{font-size:12.5px;color:var(--mute)}
.gzai-ex{display:flex;flex-wrap:wrap;gap:6px}.gzai-ex button{min-height:36px;padding:0 12px;border-radius:18px;border:1.5px dashed var(--line);background:transparent;color:var(--ink);cursor:pointer;font:600 14px Figtree,sans-serif}
.gzai-typing{display:inline-flex;gap:4px}.gzai-typing i{width:7px;height:7px;border-radius:50%;background:var(--mute);animation:gzt 1s infinite}.gzai-typing i:nth-child(2){animation-delay:.15s}.gzai-typing i:nth-child(3){animation-delay:.3s}
@keyframes gzt{0%,80%,100%{opacity:.3}40%{opacity:1}}
.gzai-f{display:flex;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));border-top:1px solid var(--line);background:var(--card)}
.gzai-f textarea{flex:1;resize:none;font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1.5px solid var(--line);border-radius:20px;padding:10px 14px;min-height:46px;max-height:120px}
.gzai-f button{width:46px;height:46px;border-radius:50%;border:0;background:var(--brand);color:var(--cream);cursor:pointer;flex:none;display:grid;place-items:center}
.gzai-f button:disabled{opacity:.5}.gzai-f svg{width:22px;height:22px}
.gzai-n{font-size:11.5px;color:var(--mute);text-align:center;padding:0 12px 6px;background:var(--card)}
`;document.head.appendChild(css);

const ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 4.6L18.5 9l-4.6 1.9L12 15.5l-1.9-4.6L5.5 9l4.6-1.4z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/><path d="M5 16l.6 1.4L7 18l-1.4.6L5 20l-.6-1.4L3 18l1.4-.6z"/></svg>';
const SEND='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>';

const fab=document.createElement('button');fab.type='button';fab.className='gzai-fab';fab.id='gzaiFab';
const panel=document.createElement('div');panel.className='gzai';panel.id='gzai';panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','false');
document.body.append(fab,panel);
function frame(){
  fab.innerHTML=`${ICON}<span>${esc(T('btn'))}</span><span class="dot" aria-hidden="true"></span>`;fab.setAttribute('aria-label',T('btn'));
  panel.setAttribute('aria-label',T('title'));
  panel.innerHTML=`<div class="gzai-h"><div class="av">${ICON}</div><div><b>${esc(T('title'))}</b><small>${esc(T('sub'))}</small></div><span class="sp"></span>
    <button type="button" id="gzaiNew">${esc(T('clear'))}</button><button type="button" id="gzaiX" aria-label="${esc(T('close'))}">✕</button></div>
    <div class="gzai-m" id="gzaiM" aria-live="polite"></div>
    <form class="gzai-f" id="gzaiF"><textarea id="gzaiIn" rows="1" maxlength="600" placeholder="${esc(T('ph'))}" aria-label="${esc(T('ph'))}"></textarea><button type="submit" aria-label="${esc(T('send'))}">${SEND}</button></form>
    <div class="gzai-n">${esc(T('note'))}</div>`;
  draw();
}
const itemOf=id=>G.REG.get(id);
function placeBtns(ids){
  const its=(ids||[]).map(itemOf).filter(Boolean);if(!its.length)return '';
  return `<div class="gzai-pl">${its.map(i=>`<button type="button" data-open="${esc(i.id)}"><b>${esc(G.nameOf(i))}</b><span>${esc(G.kindOf(i))}${i.guide?` · ${esc(cityOf(i))}`:''}</span></button>`).join('')}</div>`;
}
function cityOf(i){const g=G.findG(i.guide);return g?G.gName(g):''}
function draw(){
  const m=$('#gzaiM');if(!m)return;
  let h=`<div class="gzai-b gz-ai">${esc(T('hi'))}</div>`;
  if(!msgs.length)h+=`<div class="gzai-ex">${T('ex').map(x=>`<button type="button" data-ex="${esc(x)}">${esc(x)}</button>`).join('')}</div>`;
  for(const x of msgs)h+=x.rol==='me'?`<div class="gzai-b gz-me">${esc(x.metin)}</div>`:`<div class="gzai-b gz-ai${x.err?' err':''}">${esc(x.metin)}</div>${placeBtns(x.yerler)}`;
  if(busy)h+=`<div class="gzai-b gz-ai" aria-label="${esc(T('wait'))}"><span class="gzai-typing"><i></i><i></i><i></i></span></div>`;
  m.innerHTML=h;m.scrollTop=m.scrollHeight;
  const b=$('#gzaiF button');if(b)b.disabled=busy;
}
function save(){store.set(SK,JSON.stringify(msgs.filter(x=>!x.err).slice(-30)));store.set(SK+'-ctx',JSON.stringify(ctx))}

/* hangi yerleri gönderelim: metinde geçen şehir/ülke > "yakınımda" > önceki bağlam > her rehberden bir öne çıkan */
async function findCtx(text){
  const f=' '+fold(text)+' ';
  if(/yakin|civar|etraf|cevre|near|around|nearby|here|burada/.test(f))return {tip:'konum'};
  try{await G.loadWorld()}catch{}
  const cands=[...G.GUIDES(),...G.WORLD()].map(g=>({g,n:[...new Set([G.gName(g),...[].concat(g.n||[])].map(fold).filter(x=>x&&x.length>2))]}));
  let best=null;
  for(const c of cands)for(const n of c.n){const re=new RegExp(`(^|[^a-z0-9])${n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}`);if(re.test(f)&&(!best||n.length>best.len))best={g:c.g,len:n.length}}
  if(best)return {tip:'g',id:best.g.id};
  return ctx;
}
async function placesFor(c){
  const pick=i=>({id:i.id,ad:G.nameOf(i),tur:G.kindOf(i),not:G.L2(i.note)||'',yer:cityOf(i),lat:i.lat,lon:i.lon});
  if(c?.tip==='g'){const g=G.findG(c.id);if(!g)return {yerler:[]};if(G.isW(g)&&!g.full){try{await G.loadCountry(g)}catch{}}
    const it=G.GP(g).filter(i=>i.cat!=='event').slice(0,100);return {sehir:G.gName(g),yerler:it.map(pick)}}
  if(c?.tip==='konum'){
    const me=G.S().me||await new Promise(r=>{if(!navigator.geolocation)return r(null);navigator.geolocation.getCurrentPosition(p=>r({lat:p.coords.latitude,lon:p.coords.longitude}),()=>r(null),{timeout:12000,maximumAge:300000})});
    if(!me)return {yerler:[]};
    const all=G.GUIDES().flatMap(g=>G.GP(g)).concat(G.WORLD().filter(g=>g.full).flatMap(g=>G.GP(g))).filter(i=>i.cat==='hist'||i.cat==='museum');
    const near=all.map(i=>({i,d:G.dist(me.lat,me.lon,i.lat,i.lon)/1000})).filter(o=>o.d<80).sort((a,b)=>a.d-b.d).slice(0,60);
    return {konum:true,yerler:near.map(o=>({...pick(o.i),km:o.d}))};
  }
  return {yerler:G.GUIDES().map(g=>G.GP(g)[0]).filter(Boolean).map(pick)};
}
async function send(text){
  text=text.trim();if(!text||busy)return;
  msgs.push({rol:'me',metin:text});busy=true;draw();
  try{
    const c=await findCtx(text);if(c)ctx=c;
    const p=await placesFor(ctx);
    const ac=new AbortController(),tm=setTimeout(()=>ac.abort(),45000);
    const r=await fetch(API+'/ai/sohbet',{method:'POST',headers:{'content-type':'application/json'},signal:ac.signal,body:JSON.stringify({
      dil:G.lang()==='tr'?'tr':'en',sehir:p.sehir||'',konum:!!p.konum,yerler:p.yerler,
      mesajlar:msgs.filter(x=>!x.err).slice(-12).map(x=>({rol:x.rol==='me'?'k':'ai',metin:x.metin}))})});
    clearTimeout(tm);
    const j=await r.json().catch(()=>({}));
    if(!r.ok||!j.cevap)throw new Error(j.hata||T('err'));
    msgs.push({rol:'ai',metin:j.cevap,yerler:j.yerler||[]});
  }catch(e){msgs.push({rol:'ai',metin:e.name==='AbortError'||!e.message||/fetch/i.test(e.message)?T('err'):e.message,err:true})}
  busy=false;save();draw();
}
function open(){document.body.classList.add('gzai-on');draw();setTimeout(()=>$('#gzaiIn')?.focus(),200)}
function close(){document.body.classList.remove('gzai-on');fab.focus()}
fab.addEventListener('click',open);
panel.addEventListener('click',e=>{
  if(e.target.closest('#gzaiX'))return close();
  if(e.target.closest('#gzaiNew')){msgs=[];ctx=null;save();draw();$('#gzaiIn')?.focus();return}
  const ex=e.target.closest('[data-ex]');if(ex)return send(ex.dataset.ex);
  const o=e.target.closest('[data-open]');if(o){G.openItem(o.dataset.open);if(matchMedia('(max-width:600px)').matches)close()}
});
panel.addEventListener('submit',e=>{e.preventDefault();const i=$('#gzaiIn');const v=i.value;i.value='';i.style.height='';send(v)});
panel.addEventListener('keydown',e=>{
  if(e.key==='Escape')return close();
  if(e.target.id==='gzaiIn'&&e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();panel.querySelector('form').requestSubmit()}
});
panel.addEventListener('input',e=>{if(e.target.id==='gzaiIn'){e.target.style.height='auto';e.target.style.height=Math.min(120,e.target.scrollHeight)+'px'}});
// yer kartı açıkken düğme kartın üstünde kalmasın
new MutationObserver(()=>{fab.style.visibility=document.querySelector('#sheet.open,.sheet.open')?'hidden':''}).observe($('#sheet'),{attributes:true,attributeFilter:['class']});
new MutationObserver(frame).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
// eski kayıtlardaki yerlerin kartları için rehberleri hazırla
G.GUIDES().forEach(g=>G.GP(g));
frame();
if(new URLSearchParams(location.search).has('ai'))open();
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
