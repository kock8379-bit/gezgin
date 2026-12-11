/* Gezgin Zaman Penceresi – "Aynı noktadan çek": telefon kamerasının üstüne eski görsel yarı saydam biner,
   kullanıcı hizalayıp çeker, Gezgin logolu "o zaman / bugün" görseli oluşur.
   Gizlilik: kamera görüntüsü ve fotoğraf yalnızca cihazda işlenir, hiçbir sunucuya gönderilmez. */
(function(){
const TX={
tr:{btn:'📷 Aynı noktadan çek',hint:'Eski görseli binayla üst üste getir, sonra çek',op:'Eski görsel',shot:'Çek',close:'Kapat',
  again:'Tekrar çek',share:'Paylaş',save:'İndir',today:'Bugün',priv:'Fotoğrafın yalnızca telefonunda kalır, hiçbir yere gönderilmez.',
  nocam:'Kameraya erişilemedi. Tarayıcı izinlerini kontrol et.',then:'O zaman',
  spot:'Önce çekim noktasına git',spotSub:y=>`${y} fotoğrafı bu noktadan çekilmiş. Oraya git, binaya dön ve eski fotoğrafı hizala.`,
  me:'Sen',ph:'Çekim noktası',bld:'Yapı',far:(d,w)=>`Çekim noktasına ${d} · ${w} yönünde`,here:'Buradasın! Şimdi binaya dön ve kamerayı aç.',
  noloc:'Konumunu göremiyoruz; haritadaki 📷 noktasını kendin bul.',locw:'Konumun aranıyor…',route:'Yol tarifi',cam:'Kamerayı aç',
  locp:'Konumun yalnızca bu ekranda, telefonunda kullanılır; hiçbir yere kaydedilmez.',appr:'Nokta yaklaşıktır; son ayarı eski fotoğrafı üst üste getirerek yap.',
  look:'Binaya bak',ok:'Doğru yöne bakıyorsun',
  dirs:['kuzey','kuzeydoğu','doğu','güneydoğu','güney','güneybatı','batı','kuzeybatı']},
en:{btn:'📷 Shoot from the same spot',hint:'Line up the old image with the building, then shoot',op:'Old image',shot:'Shoot',close:'Close',
  again:'Retake',share:'Share',save:'Download',today:'Today',priv:'Your photo stays on your phone and is never uploaded.',
  nocam:'Couldn’t access the camera. Check your browser permissions.',then:'Then',
  spot:'First, go to the photo spot',spotSub:y=>`The ${y} photo was taken from this spot. Go there, face the building and line up the old photo.`,
  me:'You',ph:'Photo spot',bld:'Building',far:(d,w)=>`${d} to the photo spot · head ${w}`,here:'You’re here! Now face the building and open the camera.',
  noloc:'We can’t see your location; find the 📷 spot on the map yourself.',locw:'Finding your location…',route:'Directions',cam:'Open camera',
  locp:'Your location is used only on this screen, on your phone, and is never saved.',appr:'The spot is approximate; fine-tune by lining up the old photo.',
  look:'Face the building',ok:'You’re facing the right way',
  dirs:['north','northeast','east','southeast','south','southwest','west','northwest']}};
function start(){
const G=window.GZ;if(!G||!navigator.mediaDevices?.getUserMedia)return;
const T=(k,...a)=>{const v=(G.lang()==='tr'?TX.tr:TX.en)[k];return typeof v==='function'?v(...a):v},esc=G.esc,$=s=>document.querySelector(s);
const css=document.createElement('style');css.textContent=`
.gzt .zpb{display:block;width:100%;margin:8px 0 2px;padding:12px;border:0;border-radius:14px;background:var(--brand);color:var(--cream);font:700 16px Figtree,system-ui,sans-serif;cursor:pointer}
.zpw{position:fixed;inset:0;z-index:9999;background:#000;color:#fff;display:flex;flex-direction:column;font-family:Figtree,system-ui,sans-serif}
.zpw .st{position:relative;flex:1;overflow:hidden}
.zpw video,.zpw .ov{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.zpw .ov{opacity:var(--o,.5);filter:sepia(.3) contrast(1.05);pointer-events:none}
.zpw .top{position:absolute;left:0;right:0;top:0;padding:14px 16px;display:flex;align-items:center;gap:10px;background:linear-gradient(rgba(0,0,0,.6),transparent)}
.zpw .top b{flex:1;font-size:15px;text-shadow:0 1px 3px #000}
.zpw .x{width:40px;height:40px;border-radius:50%;border:0;background:rgba(0,0,0,.5);color:#fff;font-size:22px}
.zpw .yr{position:absolute;left:14px;top:70px;background:var(--brand,#7a2e1d);padding:3px 12px;border-radius:10px;font-weight:800}
.zpw .bot{padding:14px 18px calc(18px + env(safe-area-inset-bottom));background:#000;display:grid;gap:12px}
.zpw label{display:flex;align-items:center;gap:12px;font-size:14px}.zpw input[type=range]{flex:1;accent-color:#e9b26b}
.zpw .sh{justify-self:center;width:74px;height:74px;border-radius:50%;border:5px solid #fff;background:#e9b26b}
.zpw .res{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:16px;overflow:auto}
.zpw .res img{max-width:100%;max-height:70vh;border-radius:14px}
.zpw .row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}.zpw .row button{padding:12px 18px;border-radius:12px;border:0;font:700 15px Figtree,system-ui,sans-serif}
.zpw .nk{flex:1;display:flex;flex-direction:column;overflow:auto;background:#fffaf2;color:#2a160c}
.zpw .nk .hd{padding:14px 16px 6px;display:flex;gap:10px;align-items:flex-start}.zpw .nk h3{margin:0;font:800 21px Fraunces,Georgia,serif;flex:1}
.zpw .nk .x{background:#eee;color:#222}.zpw .nk p{margin:0 16px 8px;font-size:14.5px;line-height:1.4}
.zpw .nk .mp{height:46vh;min-height:240px;margin:4px 16px 10px;border-radius:14px;overflow:hidden;background:#ddd}
.zpw .nk .th{display:flex;gap:10px;align-items:center;margin:0 16px 8px}.zpw .nk .th img{width:96px;height:72px;object-fit:cover;border-radius:10px;filter:sepia(.3)}
.zpw .nk .ds{margin:0 16px 10px;padding:12px 14px;border-radius:12px;background:#f3e6d3;font-weight:700;font-size:15.5px}.zpw .nk .ds.ok{background:#d8efd9;color:#1d5e20}
.zpw .nk .row{margin:2px 16px 8px}.zpw .nk .pv{color:#6b5a4c;opacity:1;margin:0 16px 14px}
.zpw .pin{font-size:26px;line-height:1;filter:drop-shadow(0 1px 2px rgba(0,0,0,.5))}.zpw .meDot{width:16px;height:16px;border-radius:50%;background:#1a73e8;border:3px solid #fff;box-shadow:0 0 0 2px rgba(26,115,232,.3)}
.zpw .hud{position:absolute;right:12px;top:66px;display:flex;flex-direction:column;align-items:flex-end;gap:6px}
.zpw .hud span{background:rgba(0,0,0,.6);padding:4px 10px;border-radius:10px;font-weight:700;font-size:14px}.zpw .hud .ar{display:inline-block;transition:transform .15s}
.zpw .p1{background:#e9b26b;color:#2a160c}.zpw .p2{background:#333;color:#fff}.zpw .pv{font-size:12.5px;opacity:.75;text-align:center}
`;document.head.appendChild(css);
const big=u=>u.replace(/\/(\d+)px-/,'/1280px-');
const R=Math.PI/180,mt=(a,b,c,d)=>{const x=(d-b)*R*Math.cos((a+c)/2*R),y=(c-a)*R;return Math.sqrt(x*x+y*y)*6371e3};
const brg=(a,b,c,d)=>{const y=Math.sin((d-b)*R)*Math.cos(c*R),x=Math.cos(a*R)*Math.sin(c*R)-Math.sin(a*R)*Math.cos(c*R)*Math.cos((d-b)*R);return (Math.atan2(y,x)/R+360)%360};
const dirW=b=>T('dirs')[Math.round(b/45)%8],fmtD=m=>m<1000?`${Math.round(m/5)*5} m`:`${(m/1000).toFixed(1)} km`;
let NK=null;const nokta=()=>NK||(NK=fetch('zp-noktalar.json').then(r=>r.ok?r.json():{}).catch(()=>({})));
/* Bu kutu için çekim noktası: (1) seçili eski fotoğrafın Commons'taki gerçek çekim konumu (yapının kendisi değilse),
   (2) yoksa elle işaretlenmiş nokta. İkisi de yoksa buton görünmez. */
async function aday(box){
  const v=box._v,i=box._i;if(!v||!i)return null;
  const k=+(box.querySelector('.cd.on')?.dataset.k??-1),x=v.imgs?.[k];
  if(x?.cam){const d=mt(x.cam[0],x.cam[1],i.lat,i.lon);if(d>40&&d<3000)return {src:big(x.src),src2:x.src,yil:x.dt,lat:x.cam[0],lon:x.cam[1],bl:[i.lat,i.lon]}}
  const L=(await nokta())[v.q];if(!L?.length)return null;
  const n=L.find(e=>x&&e.f===x.f)||L[0];
  return {src:n.src,src2:n.src2||n.src,yil:n.yil,lat:n.lat,lon:n.lon,bl:n.bl||[i.lat,i.lon],not:G.lang()==='tr'?n.not?.[0]:n.not?.[1],appr:n.appr};
}
async function add(box){
  if(!box._v||!box.querySelector('.cmp'))return;
  const a=await aday(box);let b=box.querySelector('.zpb');box._zp=a;
  if(!a){b?.remove();return}
  if(!b){b=document.createElement('button');b.type='button';b.className='zpb';
    const cm=box.querySelector('.cmp'),after=cm.nextElementSibling?.classList.contains('cr')?cm.nextElementSibling:cm;after.after(b)}
  b.textContent=`${T('btn')} · ${a.yil}`;
}
document.addEventListener('gzt-hazir',e=>add(e.target));
document.addEventListener('click',e=>{const c=e.target.closest('.gzt .cd[data-k]');if(c)setTimeout(()=>add(c.closest('.gzt')),0)});
let comp=null;
function heading(cb){ // pusula: iOS webkitCompassHeading, Android deviceorientationabsolute
  const f=e=>{const h=e.webkitCompassHeading!=null?e.webkitCompassHeading:(e.absolute&&e.alpha!=null?(360-e.alpha)%360:null);if(h!=null)cb(h)};
  const ev='ondeviceorientationabsolute' in window?'deviceorientationabsolute':'deviceorientation';
  window.addEventListener(ev,f);return ()=>window.removeEventListener(ev,f);
}
function spot(box){
  const a=box._zp;if(!a)return;
  const place=($('#sheetBody h2')?.textContent||'').trim();
  const w=document.createElement('div');w.className='zpw';
  w.innerHTML=`<div class="nk"><div class="hd"><h3>${esc(T('spot'))}</h3><button class="x" aria-label="${esc(T('close'))}">×</button></div>
    <p>${esc(T('spotSub',a.yil))}</p>${a.not?`<p><b>${esc(a.not)}</b></p>`:''}
    <div class="th"><img alt="" src="${esc(a.src2)}"><span style="font-size:13.5px;color:#6b5a4c">${esc(place)} · ${esc(a.yil)}</span></div>
    <div class="mp"></div><div class="ds">${esc(T('locw'))}</div>
    <div class="row"><a href="https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=${a.lat},${a.lon}" target="_blank" rel="noopener"><button class="p2">${esc(T('route'))}</button></a><button class="p1 go">${esc(T('cam'))}</button></div>
    <p class="pv">${esc(T('appr'))} ${esc(T('locp'))}</p></div>`;
  document.body.appendChild(w);document.body.style.overflow='hidden';
  let wid=null,map=null,me=null,meIn=false;
  const fit=()=>{if(!map)return;map.invalidateSize();const b=[[a.lat,a.lon],a.bl];if(me&&meIn)b.push(me.getLatLng());map.fitBounds(b,{padding:[40,40],maxZoom:18,animate:false})};
  const stop=()=>{if(wid!=null)navigator.geolocation.clearWatch(wid);map?.remove()};
  w.querySelector('.x').onclick=()=>{stop();w.remove();document.body.style.overflow=''};
  const ds=w.querySelector('.ds');
  if(window.L){
    map=L.map(w.querySelector('.mp'),{zoomControl:false,attributionControl:true}).setView([a.lat,a.lon],17);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(map);
    const ic=h=>L.divIcon({className:'',html:h,iconSize:[30,30],iconAnchor:[15,15]});
    L.polyline([[a.lat,a.lon],a.bl],{color:'#7a2e1d',weight:3,dashArray:'6 6'}).addTo(map);
    L.marker(a.bl,{icon:ic('<div class="pin">🏛️</div>')}).addTo(map).bindTooltip(T('bld'));
    L.marker([a.lat,a.lon],{icon:ic('<div class="pin">📷</div>')}).addTo(map).bindTooltip(T('ph'),{permanent:true,direction:'top',offset:[0,-12]});
    map.fitBounds([[a.lat,a.lon],a.bl],{padding:[40,40],maxZoom:18,animate:false});setTimeout(fit,80);
  }
  if('geolocation' in navigator){
    let first=true;
    wid=navigator.geolocation.watchPosition(p=>{
      const la=p.coords.latitude,lo=p.coords.longitude,d=mt(la,lo,a.lat,a.lon);
      if(map){if(!me)me=L.marker([la,lo],{icon:L.divIcon({className:'',html:'<div class="meDot"></div>',iconSize:[22,22],iconAnchor:[11,11]})}).addTo(map).bindTooltip(T('me'));else me.setLatLng([la,lo]);
        if(first&&d<3000){first=false;meIn=true;fit()}}
      const ok=d<=Math.max(20,Math.min(45,p.coords.accuracy||0));
      ds.classList.toggle('ok',ok);ds.textContent=ok?T('here'):T('far',fmtD(d),dirW(brg(la,lo,a.lat,a.lon)));
    },()=>{ds.textContent=T('noloc')},{enableHighAccuracy:true,maximumAge:3000,timeout:20000});
  }else ds.textContent=T('noloc');
  w.querySelector('.go').onclick=async()=>{
    try{if(typeof DeviceOrientationEvent!=='undefined'&&DeviceOrientationEvent.requestPermission)await DeviceOrientationEvent.requestPermission()}catch{}
    stop();w.remove();open(box);
  };
}
async function open(box){
  const a=box._zp;if(!a)return;
  const yr=a.yil||T('then'),oldSrc=a.src2;
  const place=($('#sheetBody h2')?.textContent||'').trim();
  const w=document.createElement('div');w.className='zpw';w.innerHTML=`<div class="st"><video playsinline muted autoplay></video><img class="ov" alt="" crossorigin="anonymous">
    <div class="top"><b>${esc(T('hint'))}</b><button class="x" aria-label="${esc(T('close'))}">×</button></div><span class="yr">${esc(yr)}</span><div class="hud"><span class="hd1" hidden></span><span class="hd2" hidden></span></div></div>
    <div class="bot"><label>${esc(T('op'))}<input type="range" min="0" max="100" value="50"></label><button class="sh" aria-label="${esc(T('shot'))}"></button><p class="pv">${esc(T('priv'))}</p></div>`;
  document.body.appendChild(w);document.body.style.overflow='hidden';
  const v=w.querySelector('video'),ov=w.querySelector('.ov'),st=w.querySelector('.st');
  ov.onerror=()=>{if(ov.src!==oldSrc)ov.src=oldSrc};ov.src=a.src;
  let stream=null,wid=null,offC=null;
  const h1=w.querySelector('.hd1'),h2=w.querySelector('.hd2'),tb=brg(a.lat,a.lon,a.bl[0],a.bl[1]);
  if('geolocation' in navigator)wid=navigator.geolocation.watchPosition(p=>{h1.hidden=false;{const m=mt(p.coords.latitude,p.coords.longitude,a.lat,a.lon);h1.textContent='📷 '+(m<10?'✓':fmtD(m))}},()=>{},{enableHighAccuracy:true,maximumAge:3000});
  offC=heading(hd=>{let df=((tb-hd+540)%360)-180;h2.hidden=false;
    h2.innerHTML=Math.abs(df)<15?`✓ ${esc(T('ok'))}`:`${esc(T('look'))} <b class="ar" style="transform:rotate(${Math.round(df)}deg)">↑</b>`});
  const sens=()=>{if(wid!=null)navigator.geolocation.clearWatch(wid);wid=null;offC?.();offC=null};
  const close=()=>{sens();stream?.getTracks().forEach(t=>t.stop());w.remove();document.body.style.overflow=''};
  w.querySelector('.x').onclick=close;
  w.querySelector('input').oninput=e=>st.style.setProperty('--o',e.target.value/100);
  try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1920},height:{ideal:1080}},audio:false});v.srcObject=stream}
  catch{sens();w.querySelector(".bot").innerHTML=`<p>${esc(T('nocam'))}</p>`;return}
  w.querySelector('.sh').onclick=async()=>{
    const vw=v.videoWidth,vh=v.videoHeight;if(!vw)return;
    const sw=st.clientWidth,sh=st.clientHeight,sc=Math.max(sw/vw,sh/vh),cw=sw/sc,ch=sh/sc,cx=(vw-cw)/2,cy=(vh-ch)/2; // ekranda görünen kısım
    const W=1080,H=1350,FB=110,PH=H-FB,PW=W/2,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
    g.fillStyle='#1d140f';g.fillRect(0,0,W,H);
    // ekranda görünen kadrajı (sx,sy,sw,sh) yarım panele (x0) "cover" olarak çiz
    const panel=(img,sx,sy,sw0,sh0,x0)=>{const r=Math.max(PW/sw0,PH/sh0),dw=PW/r,dh=PH/r;g.drawImage(img,sx+(sw0-dw)/2,sy+(sh0-dh)/2,dw,dh,x0,0,PW,PH)};
    const ow=ov.naturalWidth,oh=ov.naturalHeight,osc=Math.max(sw/ow,sh/oh),ocw=sw/osc,och=sh/osc;
    try{g.filter='sepia(.3)';panel(ov,(ow-ocw)/2,(oh-och)/2,ocw,och,0);g.filter='none'}catch{}
    panel(v,cx,cy,cw,ch,PW);
    g.fillStyle='#fff';g.fillRect(PW-2,0,4,PH);
    const tag=(t,x)=>{g.font='800 38px Figtree,system-ui,sans-serif';const tw=g.measureText(t).width+34;g.fillStyle='rgba(122,46,29,.92)';g.beginPath();g.roundRect(x,26,tw,58,14);g.fill();g.fillStyle='#fff';g.fillText(t,x+17,26+42)};
    tag(yr,24);tag(`${T('today')} · ${new Date().getFullYear()}`,PW+24);
    g.fillStyle='#7a2e1d';g.fillRect(0,PH,W,FB);g.fillStyle='#f6ead7';
    g.font='800 44px Fraunces,Georgia,serif';g.fillText(place.slice(0,26)||'Gezgin',36,H-42);
    g.font='700 30px Figtree,system-ui,sans-serif';g.textAlign='right';g.fillText('gezginharita.com',W-36,H-44);g.textAlign='left';
    let blob;try{blob=await new Promise(r=>c.toBlob(r,'image/jpeg',.92))}catch{blob=null}
    const url=blob?URL.createObjectURL(blob):c.toDataURL('image/jpeg',.92);
    sens();stream?.getTracks().forEach(t=>t.stop());
    const fn=`gezgin-${(place||'zaman').toLowerCase().replace(/[^a-z0-9ğüşıöç]+/gi,'-')}.jpg`;
    w.innerHTML=`<div class="top" style="position:relative"><b></b><button class="x" aria-label="${esc(T('close'))}">×</button></div>
      <div class="res"><img alt="" src="${url}"><div class="row">${navigator.canShare&&blob?`<button class="p1 shr">${esc(T('share'))}</button>`:''}
      <a download="${esc(fn)}" href="${url}"><button class="${navigator.canShare&&blob?'p2':'p1'}">${esc(T('save'))}</button></a><button class="p2 ag">${esc(T('again'))}</button></div><p class="pv">${esc(T('priv'))}</p></div>`;
    w.querySelector('.x').onclick=()=>{w.remove();document.body.style.overflow=''};
    w.querySelector('.ag').onclick=()=>{w.remove();document.body.style.overflow='';open(box)};
    const sb=w.querySelector('.shr');if(sb)sb.onclick=async()=>{const f=new File([blob],fn,{type:'image/jpeg'});
      try{if(navigator.canShare({files:[f]}))await navigator.share({files:[f],title:place,text:'gezginharita.com'})}catch{}};
    try{window.GZ.tikla?.('zaman-penceresi')}catch{}
  };
}
document.addEventListener('click',e=>{const b=e.target.closest('.gzt .zpb');if(b)spot(b.closest('.gzt'))});
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
