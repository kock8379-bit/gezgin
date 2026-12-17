/* Gezgin – kartlı ana sayfa: Keşfet · Rehberler · Planla · Listem.
   Bölümler aynı sayfada kalır; açık olmayan bölümler gizlenir.
   app.js'teki scrollIntoView çağrıları ve #bağlantılar doğru bölümü açar; telefonun geri tuşu ana sayfaya döner. */
(function(){
const L=window.GZ_LANG||'tr',TR=L==='tr',I=(window.I18N&&I18N[L])||{};
const ad=(k,tr,en)=>typeof I[k]==='string'?I[k]:(TR?tr:en);
const IC={
 harita:'<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/>',
 rehber:'<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M8 7h7M8 11h5"/>',
 planla:'<path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
 listem:'<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>'};
const TABS=[
 {id:'ana',sel:'header.hero,#anasayfa'},
 {id:'harita',sel:'#kesfet',ad:ad('navExplore','Keşfet','Explore'),alt:TR?'Haritada yakınındaki tarihi yerler, müzeler ve konserler':'Historic places, museums and concerts near you',bg:'linear-gradient(150deg,#2f6b5e,#173c35)'},
 {id:'rehber',sel:'#vitrin,#dunya,#kategoriler,#rehberler',ad:ad('navGuides','Rehberler','Guides'),alt:TR?'81 il ve dünya ülkeleri, kısa hikâyeleriyle':'81 Turkish provinces and countries worldwide',bg:'linear-gradient(150deg,#c46a43,#7a2e1d)'},
 {id:'planla',sel:'#planla',ad:TR?'Planla':'Plan',alt:TR?'1–4 günlük plan, Gezgin AI ve gizli cennetler':'1–4 day plans, Gezgin AI and hidden gems',bg:'linear-gradient(150deg,#4a3a78,#241c45)'},
 {id:'listem',sel:'#listem,body>footer',ad:ad('navList','Listem','My list'),alt:TR?'Kaydettiğin yerler ve gezgin pasaportun':'Your saved places and travel passport',bg:'linear-gradient(150deg,#b23a4e,#5e1424)'}];
const OZ=[
 {id:'zaman',e:'⏳',ad:['Gezgin Zaman','Gezgin Time'],alt:['Yerlerin 100 yıl önceki fotoğrafları, dün–bugün ve aynı noktadan çek','Old photos of places, then vs now'],bg:'linear-gradient(150deg,#8a5a2b,#4a2e14)'},
 {id:'ad',e:'🏷️',ad:['Adın hikâyesi',''],alt:['Memleketinin adı nereden geliyor? Şehirlerin eski adları da burada',''],bg:'linear-gradient(150deg,#2f5d7a,#173447)',tr:1},
 {id:'tarih',e:'📅',ad:['Tarihte bugün',''],alt:['Bugün tarihte ne oldu, kimler doğdu?',''],bg:'linear-gradient(150deg,#7a2e1d,#3e150c)',tr:1},
 {id:'rota',e:'🚶',ad:['Yürüyüş rotaları','Walking routes'],alt:['Haritası ve yol tarifi hazır tarihi yürüyüşler','Ready-made historic walks with maps'],bg:'linear-gradient(150deg,#2f6b5e,#173c35)'},
 {id:'gizli',e:'💎',ad:['Gizli cennetler','Hidden gems'],alt:['Kalabalıktan uzak, az bilinen yerler','Lesser-known places away from crowds'],bg:'linear-gradient(150deg,#1f6f8b,#0e3a4a)'},
 {id:'ai',e:'✨',ad:['Gezgin AI','Gezgin AI'],alt:['Sana özel gezi planını hazırlasın','Plans your trip for you'],bg:'linear-gradient(150deg,#4a3a78,#241c45)'},
 {id:'pas',e:'🛂',ad:['Gezgin pasaportu','Travel passport'],alt:['Gezdiğin yerleri topla, damga kazan','Collect the places you visit'],bg:'linear-gradient(150deg,#a8432f,#5a1f14)'}];
const KART=TABS.slice(1),HEPSI=TABS.map(t=>t.sel).join(',');
const st=document.createElement('style');st.textContent=`
body.sk :is(${HEPSI}){display:none}
${TABS.map(t=>`body.sk[data-tab=${t.id}] :is(${t.sel}){display:block}`).join('\n')}
body.sk nav.top .nl.hide-s{display:none}
body.sk .hero .scene,body.sk .hero .feats,body.sk .hero .lead{display:none}
body.sk .hero .wrap{display:block;padding-top:18px;padding-bottom:16px}
body.sk .hero h1{font-size:clamp(25px,4vw,40px);line-height:1.12;margin:0 0 12px}
body.sk .hero .hbtns{margin:10px 0 0}
body.sk .hero .hbtns a.pill{display:none}
body.sk #kesfet{padding-top:6px}
body.sk #kesfet>.wrap>.sec-h{display:none}
body.sk :is(#vitrin,#planla,#listem){padding-top:12px}
@media(max-width:860px){body.sk #map{height:58vh}}
@media(max-width:600px){
 body.sk .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 body.sk .gcard{min-height:128px;padding:12px}body.sk .gcard.hasimg{min-height:150px}
 body.sk .gcard h3{font-size:19px}body.sk .gcard p{font-size:12px}body.sk .gcard .cnt{font-size:11px;top:8px;left:8px;padding:1px 8px}
 body.sk .gcard .gcred{display:none}
 body.sk .ctile{aspect-ratio:16/10}
 body.sk .vcard{flex-basis:62vw}}
.pl-cards.sk-kisa>:nth-child(n+7){display:none}
.sk-more{display:block;margin:12px auto 0}
#anasayfa{padding:18px 0 calc(96px + env(safe-area-inset-bottom))}
.sk-s{margin-top:26px}
.sk-sh{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 10px}
.sk-sh h3{margin:0;font:800 23px/1.15 Fraunces,serif}
.sk-sh button{border:0;background:none;color:var(--brand2);font:700 14px Figtree,"Figtree Fallback",system-ui,sans-serif;cursor:pointer;white-space:nowrap;padding:6px 0}
.sk-tr{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 8px;scrollbar-width:none;margin:0 calc(-1*max(4vw,16px));padding-inline:max(4vw,16px);scroll-padding-inline:max(4vw,16px)}
.sk-tr::-webkit-scrollbar{display:none}
.sk-tr>*{scroll-snap-align:start}
#anasayfa .sk-tr .vcard{flex:0 0 min(42vw,200px);aspect-ratio:3/4;border-radius:16px;min-height:0}
.sk-tr .vcard .vc-txt{left:12px;right:12px;bottom:12px}.sk-tr .vcard .vc-txt b{font-size:18px}.sk-tr .vcard .vc-txt em,.sk-tr .vcard .vc-cred{display:none}
#anasayfa .sk-tr .ctile{flex:0 0 min(40vw,200px);aspect-ratio:4/3;border-radius:16px}
.sk-r{flex:0 0 min(62vw,280px);min-height:150px;border-radius:16px;padding:14px;display:flex;flex-direction:column;justify-content:flex-end;gap:3px;color:#fff;text-decoration:none;position:relative;overflow:hidden;background:linear-gradient(150deg,#2f6b5e,#173c35)}
.sk-r img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.sk-r::after{content:'';position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.75),rgba(0,0,0,.05) 70%)}
.sk-a{flex:0 0 min(64vw,280px);border-radius:16px;padding:14px 16px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none;display:flex;flex-direction:column;gap:4px}
.sk-a b{font:800 20px/1.15 Fraunces,serif}.sk-a b:before{content:'🏷️ ';font-size:16px}.sk-a small{font-size:13.5px;line-height:1.4;color:var(--mute);display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.sk-r>span{position:relative;z-index:1}.sk-r .k{font:800 11px Figtree,system-ui,sans-serif;letter-spacing:2px;opacity:.85}
.sk-r b{position:relative;z-index:1;font:800 19px/1.15 Fraunces,serif}.sk-r small{position:relative;z-index:1;font-size:12.5px;opacity:.9}
.sk-kartlar{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
@media(min-width:900px){.sk-kartlar{grid-template-columns:repeat(4,minmax(0,1fr))}}
.sk-k{position:relative;overflow:hidden;border:0;border-radius:20px;padding:16px 14px 14px;min-height:168px;display:flex;flex-direction:column;justify-content:flex-end;gap:4px;text-align:left;color:#fff;cursor:pointer;font:inherit;box-shadow:0 10px 26px rgba(40,15,5,.22);transition:transform .2s ease}
.sk-k:active{transform:scale(.97)}.sk-k:hover{transform:translateY(-3px)}
.sk-k:focus-visible{outline:3px solid var(--brand2);outline-offset:3px}
.sk-k svg.bg{position:absolute;right:-18px;top:-14px;width:118px;height:118px;fill:none;stroke:#fff;stroke-width:1.3;opacity:.2;stroke-linejoin:round;stroke-linecap:round}
.sk-k .i{width:42px;height:42px;border-radius:13px;background:rgba(255,255,255,.18);display:grid;place-items:center;margin-bottom:auto}
.sk-k .i svg{width:24px;height:24px;fill:none;stroke:#fff;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.sk-k b{font:800 22px/1.1 Fraunces,serif}
.sk-k small{font-size:13px;line-height:1.3;opacity:.88}
.sk-k .n{position:absolute;top:14px;right:14px;min-width:24px;height:24px;padding:0 7px;border-radius:12px;background:#fff;color:#7a2e1d;font-style:normal;font-weight:800;font-size:13px;line-height:24px;text-align:center}
.sk-k .n[data-z]{display:none}
.sk-dg{display:flex;align-items:center;gap:14px;margin-top:12px;padding:16px;border-radius:20px;background:linear-gradient(120deg,#5b3a8a,#2a1745);color:#fff;text-decoration:none;box-shadow:0 10px 26px rgba(40,15,5,.22)}
.sk-dg>span:first-child{font-size:38px;line-height:1}.sk-dg b{display:block;font:800 21px/1.15 Fraunces,serif}.sk-dg small{display:block;font-size:13px;opacity:.85;margin-top:3px}.sk-dg i{margin-left:auto;font-style:normal;font-size:24px;color:#f2b84b}
.sk-oh{margin:24px 0 10px;font:800 23px/1.15 Fraunces,serif}
.sk-oz{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
@media(min-width:900px){.sk-oz{grid-template-columns:repeat(4,minmax(0,1fr))}}
.sk-o{position:relative;border:0;border-radius:18px;padding:14px;min-height:128px;display:flex;flex-direction:column;justify-content:flex-end;gap:3px;text-align:left;color:#fff;cursor:pointer;font:inherit;box-shadow:0 8px 20px rgba(40,15,5,.18);overflow:hidden;transition:transform .2s}
.sk-o:active{transform:scale(.97)}.sk-o:hover{transform:translateY(-2px)}
.sk-o .e{position:absolute;top:10px;right:12px;font-size:34px;line-height:1;filter:drop-shadow(0 2px 4px rgba(0,0,0,.3))}
.sk-o b{font:800 18px/1.15 Fraunces,serif;padding-right:30px}.sk-o small{font-size:12.5px;line-height:1.35;opacity:.88}
.sk-kis{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.sk-kis a,.sk-kis button{display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:0 15px;border-radius:21px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:600 14px/1 Figtree,"Figtree Fallback",system-ui,sans-serif;text-decoration:none;cursor:pointer}
.sk-geri{display:none;position:sticky;top:calc(58px + env(safe-area-inset-top));z-index:1050;background:var(--bg);border-bottom:1px solid var(--line)}
body.sk:not([data-tab=ana]) .sk-geri{display:block}
.sk-geri .wrap{display:flex;align-items:center;gap:10px;min-height:50px}
.sk-geri button{display:inline-flex;align-items:center;gap:4px;min-height:38px;padding:0 12px 0 8px;border-radius:19px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:700 14px Figtree,"Figtree Fallback",system-ui,sans-serif;cursor:pointer}
.sk-geri b{font:800 19px Fraunces,serif;color:var(--ink)}`;
document.head.appendChild(st);
const B=document.body;B.classList.add('sk');
const svg=(d,c)=>`<svg class="${c||''}" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
/* ana sayfa kartları */
const ana=document.createElement('section');ana.id='anasayfa';
ana.innerHTML=`<div class="wrap"><div class="sk-kartlar">${KART.map(t=>`<button type="button" class="sk-k" data-sk="${t.id}" style="background:${t.bg}">${svg(IC[t.id],'bg')}<span class="i">${svg(IC[t.id])}</span><b>${t.ad}</b><small>${t.alt}</small>${t.id==='listem'?'<i class="n" data-z></i>':''}</button>`).join('')}</div>
 ${TR?`<a class="sk-dg" href="/dilek/" style="background:linear-gradient(150deg,#16324f,#0b1a2b)"><span>🌟</span><span><b>2027 Dilek Haritası</b><small>Dileğini şehrinin üstüne as · hangi şehir önde?</small></span><i>→</i></a>`:''}
 <a class="sk-dg" href="/?plan=istanbul-3" style="background:linear-gradient(150deg,#2f6b5e,#173c35)"><span>🗓️</span><span><b>${TR?'Gezini planla: 1–4 gün':'Plan your trip: 1–4 days'}</b><small>${TR?'Şehrini seç, gün gün saatli plan ve yürüyüş rotaları hazır':'Pick a city, get a day-by-day plan with walking routes'}</small></span><i>→</i></a>
 ${TR?`<a class="sk-dg" href="/dogdugun-gun/"><span>🎂</span><span><b>Doğduğun gün ne oldu?</b><small>O gece gökyüzü, Ay ve dünyada olanlar · kartını paylaş</small></span><i>→</i></a>`:''}<h3 class="sk-oh">${TR?'Özellikler':'Features'}</h3><div class="sk-oz">${OZ.filter(o=>TR||!o.tr).map(o=>`<button type="button" class="sk-o" data-oz="${o.id}" style="background:${o.bg}"><span class="e">${o.e}</span><b>${TR?o.ad[0]:o.ad[1]}</b><small>${TR?o.alt[0]:o.alt[1]}</small></button>`).join('')}</div>
 ${[['inci',TR?'Türkiye’nin incileri':'Gems of Türkiye','rehber','#vitrin'],['rota',TR?'Yürüyüş rotaları':'Walking routes','url','/rota/'],...(TR?[['ad','Memleketinin adı nereden geliyor?','url','/ad/']]:[]),['kat',TR?'Ne görmek istersin?':'What do you want to see?','rehber','#kategoriler'],['dunya',TR?'Dünyanın harikaları':'Wonders of the world','rehber','#dunya']]
   .map(([k,b,h,y])=>`<section class="sk-s" data-s="${k}" hidden><div class="sk-sh"><h3>${b}</h3><button type="button" data-tum="${y}">${TR?'Tümü':'See all'} →</button></div><div class="sk-tr"></div></section>`).join('')}</div>`;
const hero=document.querySelector('header.hero');(hero||document.querySelector('nav.top')).after(ana);
/* ana sayfa şeritleri: mevcut bölümlerden kopya (tıklamalar app.js'te belge düzeyinde) */
function serit(k,kaynak,adet){const s_=ana.querySelector(`[data-s="${k}"]`),src=document.getElementById(kaynak);if(!s_||!src)return;
  const doldur=()=>{const c=[...src.children].slice(0,adet);if(!c.length)return;const tr=s_.querySelector('.sk-tr');tr.replaceChildren(...c.map(x=>x.cloneNode(true)));s_.hidden=false};
  doldur();new MutationObserver(doldur).observe(src,{childList:true,subtree:true})}
setTimeout(()=>{serit('inci','vtrack',10);serit('kat','ctiles',8);serit('dunya','wtrack',10)},0);
fetch('/rota/rotalar.json',{cache:'no-cache'}).then(r=>r.ok?r.json():[]).then(L=>{if(!Array.isArray(L)||!L.length)return;const s_=ana.querySelector('[data-s="rota"]');
  const es=x=>String(x??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const renk=['#2f6b5e,#173c35','#7a2e1d,#3e160d','#4a3a78,#241c45','#b23a4e,#5e1424','#8a6a1f,#463510'];
  s_.querySelector('.sk-tr').innerHTML=L.slice().reverse().slice(0,10).map((r,i)=>`<a class="sk-r" href="${es(r.url)}" style="background:linear-gradient(150deg,${renk[i%renk.length]})">${r.foto?`<img src="${es(r.foto)}" alt="" loading="lazy">`:''}<span class="k">🚶 ${es(r.sehir).toLocaleUpperCase('tr')}</span><b>${es(r.ad)}</b><small>${es(r.alt)}</small></a>`).join('');s_.hidden=false}).catch(()=>{});
if(TR)fetch('/ad/liste.json',{cache:'no-cache'}).then(r=>r.ok?r.json():[]).then(L=>{const s_=ana.querySelector('[data-s="ad"]');if(!s_||!Array.isArray(L)||!L.length)return;
  const es=x=>String(x??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  s_.querySelector('.sk-tr').innerHTML=L.slice(0,12).map(r=>`<a class="sk-a" href="/ad/${es(r.id)}/"><b>${es(r.ad)}</b><small>${es(r.kisa)}</small></a>`).join('');s_.hidden=false}).catch(()=>{});
ana.addEventListener('click',e=>{const b=e.target.closest('[data-tum]');if(!b)return;const y=b.dataset.tum;
  if(y.startsWith('/'))location.href=y;else{const el=document.querySelector(y);if(el){git(tabOf(el),{});sIV.call(el,{block:'start'})}}});
/* bölüm sayfalarında geri çubuğu */
const geri=document.createElement('div');geri.className='sk-geri';
geri.innerHTML=`<div class="wrap"><button type="button">‹ ${TR?'Ana sayfa':'Home'}</button><b></b></div>`;
document.querySelector('nav.top').after(geri);
let cur=null;
const tabOf=el=>{for(const t of TABS)if(el.closest&&el.closest(t.sel))return t.id;return null};
function git(id,o){o=o||{};if(!TABS.some(t=>t.id===id))id='ana';
  if(id!==cur){const ilk=cur===null;cur=id;B.dataset.tab=id;
    const t=TABS.find(x=>x.id===id);geri.querySelector('b').textContent=t.ad||'';
    try{sessionStorage.setItem('gz-sekme',id)}catch(e){}
    try{if(ilk||o.pop)history.replaceState(Object.assign({},history.state,{sk:id}),'');else history.pushState({sk:id},'')}catch(e){}
    if(id==='harita')setTimeout(()=>{try{window.GZ&&GZ.map.invalidateSize()}catch(e){}},30)}
  if(o.ust)window.scrollTo(0,0)}
window.addEventListener('popstate',e=>git(e.state&&e.state.sk||'ana',{pop:1,ust:1}));
geri.querySelector('button').onclick=()=>git('ana',{ust:1});
function ozAc(id){
  if(id==='ad'){location.href='/ad/';return}
  if(id==='rota'){location.href='/rota/';return}
  if(id==='tarih'){const d=new Date(),A=['ocak','subat','mart','nisan','mayis','haziran','temmuz','agustos','eylul','ekim','kasim','aralik'];location.href='/tarihte-bugun/'+d.getDate()+'-'+A[d.getMonth()]+'/';return}
  if(id==='eski'){git('harita',{ust:1});setTimeout(()=>{const b=document.querySelector('.eaBtn');if(b&&b.getAttribute('aria-pressed')!=='true')b.click()},80);return}
  if(id==='ai'){const f=document.querySelector('.gzai-fab');if(f)f.click();return}
  if(id==='gizli'){git('planla',{ust:1});const t0=Date.now(),iv=setInterval(()=>{const b=document.querySelector('[data-pltab="gizli"]');if(b){clearInterval(iv);b.click();sIV.call(document.getElementById('planla'),{block:'start'})}else if(Date.now()-t0>5000)clearInterval(iv)},150);return}
  if(id==='pas'){git('listem',{ust:1});const t0=Date.now(),iv=setInterval(()=>{const p=document.getElementById('gzPass');if(p){clearInterval(iv);sIV.call(p,{block:'start'})}else if(Date.now()-t0>5000)clearInterval(iv)},150);return}
  if(id==='zaman'){const Z=window.GZ;if(!Z)return;const g=Z.GUIDES().find(x=>x.id==='istanbul');const it=g&&Z.GP(g).find(i=>i.name[0]==='Ayasofya');if(!it)return;Z.openItem(it.id);
    const t0=Date.now(),iv=setInterval(()=>{const z=document.querySelector('#sheet .gzt');if(z){clearInterval(iv);const git_=()=>z.scrollIntoView({behavior:'smooth',block:'start'});git_();setTimeout(git_,900);setTimeout(git_,2000)}else if(Date.now()-t0>8000)clearInterval(iv)},250)}}
ana.addEventListener('click',e=>{const o=e.target.closest('[data-oz]');if(o){ozAc(o.dataset.oz);return}
  const k=e.target.closest('[data-sk]');if(k){git(k.dataset.sk,{ust:1});return}
  if(e.target.closest('[data-ea]')){git('harita',{ust:1});setTimeout(()=>{const b=document.querySelector('.eaBtn');if(b&&b.getAttribute('aria-pressed')!=='true')b.click()},80)}});
/* başka kodların kaydırmaları doğru bölümü açsın */
const sIV=Element.prototype.scrollIntoView;
Element.prototype.scrollIntoView=function(){const t=tabOf(this);if(t&&t!==cur)git(t);return sIV.apply(this,arguments)};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;
  const h=a.getAttribute('href').slice(1),el=h&&document.getElementById(h);if(!el)return;const t=tabOf(el);if(!t)return;
  e.preventDefault();const bolum=TABS.find(x=>x.id===t).sel.split(',').some(q=>el.matches(q));git(t,{ust:bolum});if(!bolum)sIV.call(el,{block:'start'})},true);
/* liste rozeti */
const fc=document.getElementById('favCount'),n=ana.querySelector('.n');
const rozet=()=>{if(!fc||!n)return;const v=fc.textContent.trim();n.textContent=v;if(v&&v!=='0')n.removeAttribute('data-z');else n.setAttribute('data-z','')};
if(fc){rozet();new MutationObserver(rozet).observe(fc,{childList:true,characterData:true,subtree:true})}
/* Planla'daki uzun kart listeleri: ilk 6 + Tümünü gör */
const T2=TR?{m:n=>`Tümünü gör (${n} yer daha)`,a:'Daha az göster'}:{m:n=>`Show all (${n} more)`,a:'Show less'};
function kisalt(kok){kok.querySelectorAll('.pl-cards').forEach(c=>{if(c.dataset.sk)return;const k=c.children.length;if(k<=8)return;
  c.dataset.sk='1';c.classList.add('sk-kisa');const b=document.createElement('button');b.type='button';b.className='btn sec sk-more';b.textContent=T2.m(k-6);
  b.onclick=()=>{const ac=c.classList.toggle('sk-kisa');b.textContent=ac?T2.m(k-6):T2.a;if(ac)sIV.call(c,{block:'start'})};c.after(b)})}
let po=null;const izle=()=>{const p=document.getElementById('planla');if(!p||po)return;kisalt(p);po=new MutationObserver(()=>kisalt(p));po.observe(p,{childList:true,subtree:true})};
izle();if(!po){const t0=setInterval(()=>{izle();if(po)clearInterval(t0)},400);setTimeout(()=>clearInterval(t0),20000)}
/* açılış */
let ilk=null;const h0=location.hash.slice(1),e0=h0&&document.getElementById(h0);if(e0)ilk=tabOf(e0);
if(!ilk)try{ilk=sessionStorage.getItem('gz-sekme')}catch(e){}
git(ilk||'ana');
try{if(new URLSearchParams(location.search).has('plan'))git('planla',{ust:1})}catch(e){}
try{if(new URLSearchParams(location.search).has('eski')){history.replaceState(null,'',location.pathname+location.hash);git('harita',{ust:1});const t1=Date.now(),iv1=setInterval(()=>{const b=document.querySelector('.eaBtn');if(b){clearInterval(iv1);if(b.getAttribute('aria-pressed')!=='true')b.click()}else if(Date.now()-t1>8000)clearInterval(iv1)},150)}}catch(e){}
window.addEventListener('hashchange',()=>{const e=document.getElementById(location.hash.slice(1));const t=e&&tabOf(e);if(t){git(t,{ust:1});sIV.call(e,{block:'start'})}});
})();
