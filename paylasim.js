/* Gezgin – ziyaretçi paylaşımları: yer kartında yıldız + yorum + en fazla 3 fotoğraf.
   Fotoğraflar tarayıcıda küçültülür (en uzun kenar 1280 px, JPEG) — bu sırada konum (EXIF) bilgisi de silinir.
   Sunucu (worker /paylasim) içeriği yapay zekâyla denetler; uygunsuzsa yayınlamaz. */
(function(){
const API='https://gezgin-api.gezginharita.workers.dev';
const TX={
tr:{h:'Gezginlerin paylaşımları',add:'📷 Puanla, yorum yaz, fotoğraf paylaş',none:'Henüz paylaşım yok. Buraya gittiysen ilk sen paylaş!',
 stars:'Puanın',name:'Adın ya da takma adın (isteğe bağlı)',text:'Deneyimini yaz (isteğe bağlı)',textPh:'Nasıldı? Ne zaman gitmeli, nelere dikkat etmeli?',
 photos:'Fotoğraflar (en fazla 3)',pick:'Fotoğraf seç',send:'Paylaş',cancel:'Vazgeç',sending:'Gönderiliyor ve kontrol ediliyor…',
 ok:'Teşekkürler! Paylaşımın yayında.',pending:'Teşekkürler! Paylaşımın kontrolden sonra yayınlanacak.',needStar:'Lütfen yıldız ver.',needSome:'Bir yorum yaz ya da fotoğraf ekle.',
 rules:'Paylaşımın herkese açık olur. Fotoğraflardaki konum bilgisi silinir. Yüzü görünen kişilerin iznini al; uygunsuz içerik otomatik olarak engellenir.',
 report:'Bildir',reported:'Bildirimin alındı, teşekkürler.',err:'Gönderilemedi, biraz sonra tekrar dene.',more:'Daha fazla göster',anon:'Gezgin',remove:'Kaldır',
 star:n=>`${n} yıldız`,photo:'Fotoğraf',kind:'Paylaşım türü',k_deneyim:'Deneyimim',k_ani:'Bir anım',k_efsane:'Yerel hikâye / efsane',b_ani:'💭 Kişisel anı',b_efsane:'📜 Yerel hikâye – doğrulanmamış',v:'✓ Ziyaret etti',vT:'Bu kişi orada damga basmış'},
en:{h:'Travellers’ posts',add:'📷 Rate, review, share photos',none:'No posts yet. Been here? Be the first to share!',
 stars:'Your rating',name:'Your name or nickname (optional)',text:'Your experience (optional)',textPh:'How was it? When to go, what to know?',
 photos:'Photos (up to 3)',pick:'Choose photos',send:'Share',cancel:'Cancel',sending:'Sending and checking…',
 ok:'Thanks! Your post is live.',pending:'Thanks! Your post will appear after review.',needStar:'Please choose a star rating.',needSome:'Write a review or add a photo.',
 rules:'Your post is public. Location data is removed from photos. Ask people in your photos for permission; inappropriate content is blocked automatically.',
 report:'Report',reported:'Thanks, we got your report.',err:'Couldn’t send, please try again shortly.',more:'Show more',anon:'Traveller',remove:'Remove',
 star:n=>`${n} stars`,photo:'Photo',kind:'Type of post',k_deneyim:'My experience',k_ani:'A memory',k_efsane:'Local story / legend',b_ani:'💭 Personal memory',b_efsane:'📜 Local story – unverified',v:'✓ Visited',vT:'This person stamped their passport here'}};

function start(){
const G=window.GZ;if(!G)return;
const T=(k,...a)=>{const v=(G.lang()==='tr'?TX.tr:TX.en)[k];return typeof v==='function'?v(...a):v};
const esc=G.esc,$=s=>document.querySelector(s),store=G.store;
const damgali=id=>{try{return !!(JSON.parse(store.get('gz-damga','{}'))||{})[id]}catch{return false}};

const css=document.createElement('style');css.textContent=`
.gzs{margin:18px 0 6px;border-top:1px solid var(--line);padding-top:14px}
.gzs h4{margin:0 0 10px}
.gzs .gzs-open{min-height:46px;padding:0 18px;border-radius:23px;border:1.5px solid var(--brand2);background:transparent;color:var(--ink);font:700 15px Figtree,sans-serif;cursor:pointer}
.gzs form{display:grid;gap:10px;background:var(--bg);border:1.5px solid var(--line);border-radius:18px;padding:14px;margin:4px 0 12px}
.gzs label{display:grid;gap:4px;font-size:13px;font-weight:700;color:var(--mute)}
.gzs input[type=text],.gzs textarea{font:inherit;font-size:16px;color:var(--ink);background:var(--card);border:1.5px solid var(--line);border-radius:12px;padding:10px 12px;min-height:44px;width:100%}
.gzs textarea{min-height:84px;resize:vertical}
.gzs .st{display:flex}.gzs .st button{width:42px;height:42px;border:0;background:none;font-size:30px;line-height:1;color:var(--line);cursor:pointer;padding:0}.gzs .st button.on{color:#e0a100}
.gzs .th{display:flex;gap:8px;flex-wrap:wrap}.gzs .th div{position:relative}.gzs .th img{width:84px;height:84px;object-fit:cover;border-radius:12px;display:block}
.gzs .th button{position:absolute;top:-6px;inset-inline-end:-6px;width:26px;height:26px;border-radius:50%;border:0;background:var(--ink);color:var(--bg);cursor:pointer;font-size:14px}
.gzs .pick{min-height:44px;padding:0 14px;border-radius:22px;border:1.5px dashed var(--line);background:transparent;color:var(--ink);font:600 14px Figtree,sans-serif;cursor:pointer;justify-self:start}
.gzs .row{display:flex;gap:8px;flex-wrap:wrap}.gzs .go{min-height:46px;padding:0 22px;border-radius:23px;border:0;background:var(--brand);color:var(--cream);font:800 15px Figtree,sans-serif;cursor:pointer}
.gzs .go:disabled{opacity:.6}.gzs .cn{min-height:46px;padding:0 16px;border-radius:23px;border:1.5px solid var(--line);background:transparent;color:var(--ink);cursor:pointer;font:600 15px Figtree,sans-serif}
.gzs .msg{font-weight:700;margin:0}.gzs .msg.err{color:#b3261e}.gzs .msg.ok{color:#2e7d32}
.gzs .rl{font-size:12px;color:var(--mute);margin:0}
.gzs ul{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:12px}
.gzs li{background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:12px 14px}
.gzs li .hd{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:14px}.gzs li .hd b{font-size:15px}.gzs li .hd .y{color:#e0a100;letter-spacing:1px}.gzs li .hd time{color:var(--mute);font-size:12.5px}
.gzs li p{margin:6px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
.gzs li .ph{display:flex;gap:6px;margin-top:8px;overflow-x:auto}.gzs li .ph button{border:0;padding:0;background:none;cursor:zoom-in;flex:none}
.gzs li .ph img{height:110px;width:auto;max-width:200px;object-fit:cover;border-radius:10px;display:block;background:var(--line)}
.gzs li .rp{margin-inline-start:auto;border:0;background:none;color:var(--mute);font-size:12.5px;cursor:pointer;text-decoration:underline;min-height:32px}
.gzs .vz{font-size:12.5px;font-weight:700;color:light-dark(#1f6b3a,#7fd49b);background:light-dark(#dff1e5,#173826);border-radius:10px;padding:1px 8px}
.gzlb{position:fixed;inset:0;z-index:3000;background:rgba(0,0,0,.88);display:grid;place-items:center;padding:16px;cursor:zoom-out}
.gzlb img{max-width:100%;max-height:100%;border-radius:8px}
`;document.head.appendChild(css);

const fmtD=s=>{try{return new Date(s*1000).toLocaleDateString(G.lang()==='tr'?'tr-TR':document.documentElement.lang||'en',{day:'numeric',month:'long',year:'numeric'})}catch{return ''}};
async function shrink(file){
  const url=URL.createObjectURL(file);
  try{const img=await new Promise((res,rej)=>{const i=new Image();i.onload=()=>res(i);i.onerror=rej;i.src=url});
    const k=Math.min(1,1280/Math.max(img.naturalWidth,img.naturalHeight)),w=Math.round(img.naturalWidth*k),h=Math.round(img.naturalHeight*k);
    const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(img,0,0,w,h);
    for(const q of [.82,.72,.6]){const d=c.toDataURL('image/jpeg',q);if(d.length*.75<650000)return d}
    return c.toDataURL('image/jpeg',.5)}
  finally{URL.revokeObjectURL(url)}
}

function listHTML(l){
  if(!l.length)return `<p class="rl" style="font-size:14px">${esc(T('none'))}</p>`;
  return `<ul>${l.map(p=>`<li><div class="hd"><b>${esc(p.ad||T('anon'))}</b><span class="y" aria-label="${esc(T('star',p.yildiz))}">${'★'.repeat(p.yildiz)}${'☆'.repeat(5-p.yildiz)}</span>${p.ziyaret?`<span class="vz" title="${esc(T('vT'))}">${esc(T('v'))}</span>`:''}<time>${esc(fmtD(p.zaman))}</time>${p.tur==='ani'||p.tur==='efsane'?`<span style="font-size:12.5px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:1px 8px">${esc(T('b_'+p.tur))}</span>`:''}
    <button type="button" class="rp" data-rp="${p.id}">${esc(T('report'))}</button></div>${p.metin?`<p>${esc(p.metin)}</p>`:''}
    ${p.fotolar.length?`<div class="ph">${p.fotolar.map(f=>`<button type="button" data-lb="${API}/foto/${f}"><img loading="lazy" alt="${esc(T('photo'))}" src="${API}/foto/${f}"></button>`).join('')}</div>`:''}</li>`).join('')}</ul>`;
}
async function inject(){
  const sh=$('#sheet'),cur=sh?.dataset.cur||'';if(!cur.startsWith('item:'))return;
  const id=cur.slice(5),i=G.REG.get(id);if(!i||i.cat==='event'||$('#sheetBody .gzs'))return;
  const act=$('#sheetBody .actions');if(!act)return;
  const box=document.createElement('section');box.className='gzs';box.dataset.yer=id;
  box.innerHTML=`<h4>${esc(T('h'))}</h4><button type="button" class="gzs-open">${esc(T('add'))}</button><div class="fm"></div><div class="ls"><div class="spin" style="margin:10px 0"></div></div>`;
  act.after(box);
  try{const r=await fetch(`${API}/paylasim?yer=${encodeURIComponent(id)}`);const j=await r.json();if(box.isConnected)box.querySelector('.ls').innerHTML=listHTML(j.liste||[])}
  catch{if(box.isConnected)box.querySelector('.ls').innerHTML=''}
}
new MutationObserver(()=>inject()).observe($('#sheetBody'),{childList:true});

let photos=[],stars=0;
function formHTML(){
  return `<form novalidate><div><span class="rl" style="font-weight:700;font-size:13px">${esc(T('stars'))}</span><div class="st" role="group" aria-label="${esc(T('stars'))}">${[1,2,3,4,5].map(n=>`<button type="button" data-s="${n}" aria-label="${esc(T('star',n))}" class="${n<=stars?'on':''}">★</button>`).join('')}</div></div>
    <label>${esc(T('kind'))}<select name="tur" style="font:inherit;font-size:16px;min-height:44px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);padding:0 10px"><option value="deneyim">${esc(T('k_deneyim'))}</option><option value="ani">${esc(T('k_ani'))}</option><option value="efsane">${esc(T('k_efsane'))}</option></select></label>
    <label>${esc(T('text'))}<textarea name="metin" maxlength="600" placeholder="${esc(T('textPh'))}"></textarea></label>
    <div><span class="rl" style="font-weight:700;font-size:13px">${esc(T('photos'))}</span><div class="th"></div></div>
    <button type="button" class="pick">📷 ${esc(T('pick'))}</button><input type="file" accept="image/*" multiple hidden>
    <label>${esc(T('name'))}<input type="text" name="ad" maxlength="40" autocomplete="nickname" value="${esc(store.get('gz-ad',''))}"></label>
    <p class="rl">${esc(T('rules'))}</p><p class="msg" role="status"></p>
    <div class="row"><button type="submit" class="go">${esc(T('send'))}</button><button type="button" class="cn">${esc(T('cancel'))}</button></div></form>`;
}
const drawThumbs=f=>{f.querySelector('.th').innerHTML=photos.map((p,k)=>`<div><img alt="" src="${p}"><button type="button" data-rm="${k}" aria-label="${esc(T('remove'))}">✕</button></div>`).join('');f.querySelector('.pick').hidden=photos.length>=3};
document.addEventListener('click',async e=>{
  const box=e.target.closest('.gzs');
  const lb=e.target.closest('[data-lb]');if(lb){const d=document.createElement('div');d.className='gzlb';d.innerHTML=`<img alt="" src="${esc(lb.dataset.lb)}">`;d.onclick=()=>d.remove();document.body.appendChild(d);return}
  if(!box)return;
  if(e.target.closest('.gzs-open')){photos=[];stars=0;box.querySelector('.fm').innerHTML=formHTML();e.target.closest('.gzs-open').hidden=true;box.querySelector('textarea').focus();return}
  if(e.target.closest('.cn')){box.querySelector('.fm').innerHTML='';box.querySelector('.gzs-open').hidden=false;return}
  const s=e.target.closest('[data-s]');if(s){stars=+s.dataset.s;box.querySelectorAll('[data-s]').forEach(b=>b.classList.toggle('on',+b.dataset.s<=stars));return}
  if(e.target.closest('.pick')){box.querySelector('input[type=file]').click();return}
  const rm=e.target.closest('[data-rm]');if(rm){photos.splice(+rm.dataset.rm,1);drawThumbs(box.querySelector('form'));return}
  const rp=e.target.closest('[data-rp]');if(rp){try{await fetch(`${API}/paylasim/${rp.dataset.rp}/sikayet`,{method:'POST'});rp.textContent=T('reported');rp.disabled=true}catch{}return}
});
document.addEventListener('change',async e=>{
  if(!e.target.matches('.gzs input[type=file]'))return;const f=e.target.closest('form');
  for(const file of [...e.target.files].slice(0,3-photos.length)){try{photos.push(await shrink(file))}catch{}}
  e.target.value='';drawThumbs(f);
});
document.addEventListener('submit',async e=>{
  const f=e.target.closest('.gzs form');if(!f)return;e.preventDefault();
  const box=f.closest('.gzs'),msg=f.querySelector('.msg'),go=f.querySelector('.go');
  const metin=f.metin.value.trim(),ad=f.ad.value.trim();msg.className='msg';
  if(!stars){msg.classList.add('err');msg.textContent=T('needStar');return}
  if(!metin&&!photos.length){msg.classList.add('err');msg.textContent=T('needSome');return}
  store.set('gz-ad',ad);go.disabled=true;msg.textContent=T('sending');
  const id=box.dataset.yer,i=G.REG.get(id);
  try{const r=await fetch(API+'/paylasim',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({yer:id,yerad:i?G.nameOf(i):'',ad,metin,yildiz:stars,fotolar:photos,tur:f.tur.value,ziyaret:damgali(id)})});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw new Error(j.hata||T('err'));
    box.querySelector('.fm').innerHTML=`<p class="msg ok">${esc(j.durum===1?T('ok'):T('pending'))}</p>`;
    const l=await fetch(`${API}/paylasim?yer=${encodeURIComponent(id)}`).then(r=>r.json()).catch(()=>null);if(l)box.querySelector('.ls').innerHTML=listHTML(l.liste||[]);
    // üstteki yıldız göstergesini yenile
    const gz=document.querySelector('#sheetBody .gzp [data-star="'+stars+'"]');if(gz)gz.closest('.gzp').querySelectorAll('[data-star]').forEach(b=>b.classList.toggle('on',+b.dataset.star<=stars));
  }catch(err){msg.className='msg err';msg.textContent=err.message||T('err');go.disabled=false}
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelector('.gzlb')?.remove()});
}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
