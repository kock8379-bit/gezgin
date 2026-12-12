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
 {id:'planla',sel:'#planla',ad:TR?'Planla':'Plan',alt:TR?'Gezgin AI, hızlı plan ve gizli cennetler':'Gezgin AI, quick plans and hidden gems',bg:'linear-gradient(150deg,#4a3a78,#241c45)'},
 {id:'listem',sel:'#listem,body>footer',ad:ad('navList','Listem','My list'),alt:TR?'Kaydettiğin yerler ve gezgin pasaportun':'Your saved places and travel passport',bg:'linear-gradient(150deg,#b23a4e,#5e1424)'}];
const KART=TABS.slice(1),HEPSI=TABS.map(t=>t.sel).join(',');
const st=document.createElement('style');st.textContent=`
body.sk :is(${HEPSI}){display:none}
${TABS.map(t=>`body.sk[data-tab=${t.id}] :is(${t.sel}){display:block}`).join('\n')}
body.sk nav.top .nl.hide-s{display:none}
body.sk .hero .scene,body.sk .hero .feats,body.sk .hero .lead{display:none}
body.sk .hero .wrap{display:block;padding-top:18px;padding-bottom:16px}
body.sk .hero h1{font-size:clamp(25px,4vw,40px);line-height:1.12;margin:0 0 12px}
body.sk .hero .hbtns{margin:10px 0 0}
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
#anasayfa{padding:18px 0 calc(28px + env(safe-area-inset-bottom))}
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
 <div class="sk-kis"><a href="/rota/balat/">🚶 ${TR?'Balat yürüyüş rotası':'Balat walking route'}</a><button type="button" data-ea>📜 ${TR?'Eski adlar haritası':'Old names map'}</button></div></div>`;
const hero=document.querySelector('header.hero');(hero||document.querySelector('nav.top')).after(ana);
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
ana.addEventListener('click',e=>{const k=e.target.closest('[data-sk]');if(k){git(k.dataset.sk,{ust:1});return}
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
window.addEventListener('hashchange',()=>{const e=document.getElementById(location.hash.slice(1));const t=e&&tabOf(e);if(t){git(t,{ust:1});sIV.call(e,{block:'start'})}});
})();
