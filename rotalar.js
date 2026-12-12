/* Yürüyüş rotaları: "Rotalar" düğmesi + haritada yakındaki rota önerisi */
(function(){
const ROTALAR=[
  {id:'balat',url:'/rota/balat/',foto:'/rota/balat/4.jpg',lat:41.0305,lon:28.9480,
   tr:{ad:'Herkesin kaçırdığı Balat',alt:'4 durak · 1,1 km · ~1 saat · ücretsiz'},
   en:{ad:'The Balat most people miss',alt:'4 stops · 1.1 km · ~1 hour · free'}}
];
const TX={tr:{btn:'🚶 Rotalar',baslik:'Yürüyüş rotaları',yakin:'Buradan geçen bir yürüyüş rotası var',ac:'Rotayı aç',kapat:'Kapat',yakinda:'Yeni rotalar yakında'},
          en:{btn:'🚶 Routes',baslik:'Walking routes',yakin:'A walking route passes through here',ac:'Open route',kapat:'Close',yakinda:'More routes coming soon'}};
let Z,map,T,L2,panel,kart,gosterildi={};
function css(){const s=document.createElement('style');s.textContent=`
.rtBtn{position:absolute;z-index:500;top:58px;right:12px;min-height:38px;padding:0 14px;border-radius:19px;border:0;font-weight:700;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);background:var(--card);color:var(--ink)}
.rtPan[hidden],.rtKart[hidden]{display:none}
.rtBtn[aria-expanded=true]{background:#1f5f4a;color:#eefbf4}
.rtPan{position:absolute;z-index:600;top:104px;right:12px;width:min(300px,calc(100% - 24px));background:var(--card);color:var(--ink);border-radius:14px;box-shadow:0 8px 28px rgba(0,0,0,.3);padding:12px;font:14px/1.4 system-ui,sans-serif}
.rtPan h4{margin:0 0 8px;font:700 16px system-ui,sans-serif}
.rtIt{display:flex;gap:10px;align-items:center;text-decoration:none;color:inherit;padding:6px;border-radius:10px}
.rtIt:hover{background:rgba(127,127,127,.12)}
.rtIt img{width:64px;height:64px;object-fit:cover;border-radius:8px;flex:none}
.rtIt b{display:block;font-size:15px}.rtIt small{opacity:.75}
.rtPan p{margin:8px 2px 0;font-size:12px;opacity:.7}
.rtKart{position:absolute;z-index:600;left:50%;bottom:16px;transform:translateX(-50%);width:min(360px,calc(100% - 24px));display:flex;gap:10px;align-items:center;background:var(--card);color:var(--ink);border-radius:14px;box-shadow:0 8px 28px rgba(0,0,0,.3);padding:10px;font:14px/1.35 system-ui,sans-serif}
.rtKart img{width:56px;height:56px;object-fit:cover;border-radius:8px;flex:none}
.rtKart div{flex:1;min-width:0}.rtKart small{display:block;opacity:.75;font-size:12px}
.rtKart a{display:inline-block;margin-top:4px;padding:5px 12px;border-radius:14px;background:#1f5f4a;color:#fff;text-decoration:none;font-weight:700;font-size:13px}
.rtKart button{border:0;background:none;color:inherit;font-size:20px;cursor:pointer;opacity:.6;align-self:flex-start;padding:0 4px}`;document.head.appendChild(s)}
function link(r){return r.url}
function panelAc(ac){const b=document.querySelector('.rtBtn');b.setAttribute('aria-expanded',ac);panel.hidden=!ac}
function mesafe(a,b,c,d){const r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return Math.sqrt(x*x+y*y)*6371e3}
function kontrol(){if(map.getZoom()<13)return kartKapat();const c=map.getCenter();
  const r=ROTALAR.find(r=>!gosterildi[r.id]&&mesafe(c.lat,c.lng,r.lat,r.lon)<1500);
  if(!r)return;gosterildi[r.id]=1;const t=r[L2];
  kart.innerHTML=`<img src="${r.foto}" alt=""><div><small>${T.yakin}</small><b>${t.ad}</b><small>${t.alt}</small><a href="${link(r)}">${T.ac} →</a></div><button type="button" aria-label="${T.kapat}">×</button>`;
  kart.hidden=false;kart.querySelector('button').onclick=kartKapat}
function kartKapat(){if(kart)kart.hidden=true}
function start(){Z=window.GZ;map=Z?.map;if(!map)return;L2=Z.lang()==='tr'?'tr':'en';T=TX[L2];css();
  const w=document.querySelector('.mapwrap');if(!w)return;
  const b=document.createElement('button');b.type='button';b.className='rtBtn';b.setAttribute('aria-expanded','false');b.textContent=T.btn;
  panel=document.createElement('div');panel.className='rtPan';panel.hidden=true;
  panel.innerHTML=`<h4>${T.baslik}</h4>`+ROTALAR.map(r=>`<a class="rtIt" href="${link(r)}"><img src="${r.foto}" alt="" loading="lazy"><span><b>${r[L2].ad}</b><small>${r[L2].alt}</small></span></a>`).join('')+`<p>${T.yakinda}</p>`;
  kart=document.createElement('div');kart.className='rtKart';kart.hidden=true;
  b.onclick=()=>panelAc(panel.hidden);
  w.append(b,panel,kart);
  ['mousedown','touchstart'].forEach(e=>map.getContainer().addEventListener(e,()=>panelAc(false),{passive:true}));
  map.on('moveend',kontrol)}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
