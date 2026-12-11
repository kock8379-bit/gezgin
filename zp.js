/* Gezgin Zaman Penceresi – "Aynı noktadan çek": telefon kamerasının üstüne eski görsel yarı saydam biner,
   kullanıcı hizalayıp çeker, Gezgin logolu "o zaman / bugün" görseli oluşur.
   Gizlilik: kamera görüntüsü ve fotoğraf yalnızca cihazda işlenir, hiçbir sunucuya gönderilmez. */
(function(){
const TX={
tr:{btn:'📷 Aynı noktadan çek',hint:'Eski görseli binayla üst üste getir, sonra çek',op:'Eski görsel',shot:'Çek',close:'Kapat',
  again:'Tekrar çek',share:'Paylaş',save:'İndir',today:'Bugün',priv:'Fotoğrafın yalnızca telefonunda kalır, hiçbir yere gönderilmez.',
  nocam:'Kameraya erişilemedi. Tarayıcı izinlerini kontrol et.',then:'O zaman'},
en:{btn:'📷 Shoot from the same spot',hint:'Line up the old image with the building, then shoot',op:'Old image',shot:'Shoot',close:'Close',
  again:'Retake',share:'Share',save:'Download',today:'Today',priv:'Your photo stays on your phone and is never uploaded.',
  nocam:'Couldn’t access the camera. Check your browser permissions.',then:'Then'}};
function start(){
const G=window.GZ;if(!G||!navigator.mediaDevices?.getUserMedia)return;
const T=k=>(G.lang()==='tr'?TX.tr:TX.en)[k],esc=G.esc,$=s=>document.querySelector(s);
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
.zpw .p1{background:#e9b26b;color:#2a160c}.zpw .p2{background:#333;color:#fff}.zpw .pv{font-size:12.5px;opacity:.75;text-align:center}
`;document.head.appendChild(css);
const big=u=>u.replace(/\/(\d+)px-/,'/1280px-');
function add(box){
  if(box.querySelector('.zpb')||!box.querySelector('.cmp'))return;
  const b=document.createElement('button');b.type='button';b.className='zpb';b.textContent=T('btn');
  const cm=box.querySelector('.cmp'),after=cm.nextElementSibling?.classList.contains('cr')?cm.nextElementSibling:cm;after.after(b);
}
new MutationObserver(()=>document.querySelectorAll('.gzt').forEach(add)).observe(document.body,{childList:true,subtree:true});
async function open(box){
  const cur=box.querySelector('.cd.on'),yr=cur?.querySelector('b')?.textContent||T('then');
  const oldSrc=box.querySelector('.cmp .old')?.src;if(!oldSrc)return;
  const place=($('#sheetBody h2')?.textContent||'').trim();
  const w=document.createElement('div');w.className='zpw';w.innerHTML=`<div class="st"><video playsinline muted autoplay></video><img class="ov" alt="" crossorigin="anonymous">
    <div class="top"><b>${esc(T('hint'))}</b><button class="x" aria-label="${esc(T('close'))}">×</button></div><span class="yr">${esc(yr)}</span></div>
    <div class="bot"><label>${esc(T('op'))}<input type="range" min="0" max="100" value="50"></label><button class="sh" aria-label="${esc(T('shot'))}"></button><p class="pv">${esc(T('priv'))}</p></div>`;
  document.body.appendChild(w);document.body.style.overflow='hidden';
  const v=w.querySelector('video'),ov=w.querySelector('.ov'),st=w.querySelector('.st');
  ov.onerror=()=>{if(ov.src!==oldSrc)ov.src=oldSrc};ov.src=big(oldSrc);
  let stream=null;
  const close=()=>{stream?.getTracks().forEach(t=>t.stop());w.remove();document.body.style.overflow=''};
  w.querySelector('.x').onclick=close;
  w.querySelector('input').oninput=e=>st.style.setProperty('--o',e.target.value/100);
  try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1920},height:{ideal:1080}},audio:false});v.srcObject=stream}
  catch{w.querySelector('.bot').innerHTML=`<p>${esc(T('nocam'))}</p>`;return}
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
    stream?.getTracks().forEach(t=>t.stop());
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
document.addEventListener('click',e=>{const b=e.target.closest('.gzt .zpb');if(b)open(b.closest('.gzt'))});
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
