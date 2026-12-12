/* Gezgin – alt menülü düzen: Harita · Rehberler · Planla · Listem.
   Bölümler aynı sayfada kalır; seçilmeyen sekmenin bölümleri gizlenir.
   app.js'teki scrollIntoView çağrıları ve #bağlantılar doğru sekmeyi açar. */
(function(){
const L=window.GZ_LANG||'tr',I=(window.I18N&&I18N[L])||{};
const ad=(k,tr,en)=>typeof I[k]==='string'?I[k]:(L==='tr'?tr:en);
const TABS=[
  {id:'harita',sel:'header.hero,#kesfet',ad:ad('navExplore','Harita','Map'),
   ic:'<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/>'},
  {id:'rehber',sel:'#vitrin,#dunya,#kategoriler,#rehberler',ad:ad('navGuides','Rehberler','Guides'),
   ic:'<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M8 7h7"/>'},
  {id:'planla',sel:'#planla',ad:L==='tr'?'Planla':'Plan',
   ic:'<path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>'},
  {id:'listem',sel:'#listem,body>footer',ad:ad('navList','Listem','My list'),
   ic:'<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>'}];
const HEPSI=TABS.map(t=>t.sel).join(',');
const s=document.createElement('style');s.textContent=`
body.sk :is(${HEPSI}){display:none}
${TABS.map(t=>`body.sk[data-tab=${t.id}] :is(${t.sel}){display:block}`).join('\n')}
body.sk{padding-bottom:calc(68px + env(safe-area-inset-bottom))}
body.sk nav.top .nl.hide-s{display:none}
body.sk .hero .scene,body.sk .hero .feats,body.sk .hero .lead,body.sk .hero .hbtns,body.sk .hero .acw{display:none}
body.sk .hero .wrap{display:block;padding-top:14px;padding-bottom:12px}
body.sk .hero h1{font-size:clamp(21px,3vw,30px);margin:0;line-height:1.15}
body.sk #kesfet{padding-top:10px}
body.sk #kesfet>.wrap>.sec-h{display:none}
body.sk :is(#vitrin,#planla,#listem){padding-top:18px}
@media(max-width:860px){body.sk #map{height:56vh}}
@media(max-width:600px){
 body.sk #guides.grid,body.sk .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 body.sk .gcard{min-height:128px;padding:12px}body.sk .gcard.hasimg{min-height:150px}
 body.sk .gcard h3{font-size:19px}body.sk .gcard p{font-size:12px}body.sk .gcard .cnt{font-size:11px;top:8px;left:8px;padding:1px 8px}
 body.sk .gcard .gcred{display:none}
 body.sk .ctile{aspect-ratio:16/10}
 body.sk .vcard{flex-basis:62vw}}
.pl-cards.sk-kisa>:nth-child(n+7){display:none}
.sk-more{display:block;margin:12px auto 0}
.gzai-fab{bottom:calc(80px + env(safe-area-inset-bottom))!important}
.sk-bar{position:fixed;left:0;right:0;bottom:0;z-index:1500;display:grid;grid-template-columns:repeat(4,1fr);background:var(--card);border-top:1px solid var(--line);padding:4px max(6px,env(safe-area-inset-left)) calc(4px + env(safe-area-inset-bottom));box-shadow:0 -6px 20px rgba(40,15,5,.12)}
@media(min-width:700px){.sk-bar{left:50%;right:auto;transform:translateX(-50%);width:520px;bottom:12px;border:1px solid var(--line);border-radius:22px;padding:4px 6px}}
.sk-bar button{display:flex;flex-direction:column;align-items:center;gap:2px;min-height:54px;border:0;background:none;color:var(--mute);font:600 12px/1.1 Figtree,"Figtree Fallback",system-ui,sans-serif;cursor:pointer;border-radius:14px;position:relative}
.sk-bar svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linejoin:round;stroke-linecap:round}
.sk-bar button[aria-selected=true]{color:var(--brand2)}
.sk-bar button[aria-selected=true] svg{fill:color-mix(in srgb,currentColor 18%,transparent)}
.sk-bar .sk-n{position:absolute;top:4px;left:calc(50% + 6px);min-width:17px;height:17px;padding:0 4px;border-radius:9px;background:var(--brand);color:var(--cream);font-size:11px;line-height:17px}
.sk-bar .sk-n:empty,.sk-bar .sk-n[data-z]{display:none}`;
document.head.appendChild(s);
const B=document.body;B.classList.add('sk');
const bar=document.createElement('nav');bar.className='sk-bar';bar.setAttribute('role','tablist');
bar.innerHTML=TABS.map(t=>`<button type="button" role="tab" data-sk="${t.id}" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true">${t.ic}</svg><span>${t.ad}</span>${t.id==='listem'?'<i class="sk-n" data-z></i>':''}</button>`).join('');
B.appendChild(bar);
let cur=null;
const tabOf=el=>{for(const t of TABS)if(el.closest&&el.closest(t.sel))return t.id;return null};
function git(id,ustte){if(!TABS.some(t=>t.id===id))id='harita';
  if(id!==cur){cur=id;B.dataset.tab=id;bar.querySelectorAll('[data-sk]').forEach(b=>b.setAttribute('aria-selected',b.dataset.sk===id));
    try{sessionStorage.setItem('gz-sekme',id)}catch(e){}
    if(id==='harita')setTimeout(()=>{try{window.GZ&&GZ.map.invalidateSize()}catch(e){}},30)}
  if(ustte)window.scrollTo(0,0)}
bar.addEventListener('click',e=>{const b=e.target.closest('[data-sk]');if(!b)return;
  if(b.dataset.sk===cur){window.scrollTo({top:0,behavior:'smooth'});return}git(b.dataset.sk,true)});
/* başka kodların kaydırmaları doğru sekmeyi açsın */
const sIV=Element.prototype.scrollIntoView;
Element.prototype.scrollIntoView=function(){const t=tabOf(this);if(t&&t!==cur)git(t);return sIV.apply(this,arguments)};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;
  const h=a.getAttribute('href').slice(1),el=h&&document.getElementById(h);if(!el)return;const t=tabOf(el);if(!t)return;
  e.preventDefault();const bolum=TABS.find(x=>x.id===t).sel.split(',').some(q=>el.matches(q));git(t,bolum);if(!bolum)sIV.call(el,{block:'start'})},true);
/* liste rozeti */
const fc=document.getElementById('favCount'),n=bar.querySelector('.sk-n');
const rozet=()=>{if(!fc||!n)return;const v=fc.textContent.trim();n.textContent=v;if(v&&v!=='0')n.removeAttribute('data-z');else n.setAttribute('data-z','')};
if(fc){rozet();new MutationObserver(rozet).observe(fc,{childList:true,characterData:true,subtree:true})}
/* Planla'daki uzun kart listeleri: ilk 6 + Tümünü gör */
const T2=L==='tr'?{m:n=>`Tümünü gör (${n} yer daha)`,a:'Daha az göster'}:{m:n=>`Show all (${n} more)`,a:'Show less'};
function kisalt(kok){kok.querySelectorAll('.pl-cards').forEach(c=>{if(c.dataset.sk)return;const k=c.children.length;if(k<=8)return;
  c.dataset.sk='1';c.classList.add('sk-kisa');const b=document.createElement('button');b.type='button';b.className='btn sec sk-more';b.textContent=T2.m(k-6);
  b.onclick=()=>{const ac=c.classList.toggle('sk-kisa');b.textContent=ac?T2.m(k-6):T2.a;if(ac)sIV.call(c,{block:'start'})};c.after(b)})}
let po=null;const izle=()=>{const p=document.getElementById('planla');if(!p||po)return;kisalt(p);po=new MutationObserver(()=>kisalt(p));po.observe(p,{childList:true,subtree:true})};
izle();if(!po){const t0=setInterval(()=>{izle();if(po)clearInterval(t0)},400);setTimeout(()=>clearInterval(t0),20000)}
/* açılış sekmesi */
let ilk=null;const h0=location.hash.slice(1),e0=h0&&document.getElementById(h0);if(e0)ilk=tabOf(e0);
if(!ilk)try{ilk=sessionStorage.getItem('gz-sekme')}catch(e){}
git(ilk||'harita');
window.addEventListener('hashchange',()=>{const e=document.getElementById(location.hash.slice(1));const t=e&&tabOf(e);if(t){git(t,true);sIV.call(e,{block:'start'})}});
})();
