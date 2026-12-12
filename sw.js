/* Gezgin service worker – uygulamanın internetsiz açılması için */
const V='gezgin-v65',SHELL_C=V+'-shell',LIB_C=V+'-lib',TILE_C='gezgin-tiles',DATA_C='gezgin-data',IMG_C='gezgin-img';
const SHELL=['./','./index.html','./data.js','./extra.js','./gizli.js','./muzekart.js','./i18n.js','./covers.js','./comments.js','./hours.js','./sekme.js','./app.js','./ozellik.js','./sohbet.js','./paylasim.js','./zaman.js','./zp.js','./eskiad.js','./rotalar.js','./manifest.json','./icon.svg','./icon-192.png','./icon-512.png'];
const LIBS=['https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css','https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/MarkerCluster.min.css','https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/leaflet.markercluster.min.js',
  'https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800&family=Figtree:wght@400;600;700&display=swap'];
const KEEP=[SHELL_C,LIB_C,TILE_C,DATA_C,IMG_C];
const LIMIT={[TILE_C]:1500,[DATA_C]:400,[IMG_C]:300};

self.addEventListener('install',e=>e.waitUntil((async()=>{
  const c=await caches.open(SHELL_C);await c.addAll(SHELL);
  // Kütüphaneler ve fontlar: biri alınamazsa kurulum yine de tamamlansın
  const l=await caches.open(LIB_C);
  await Promise.all(LIBS.map(u=>fetch(u,{mode:'cors'}).then(r=>r.ok&&l.put(u,r)).catch(()=>{})));
  await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>!KEEP.includes(x)).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));

async function trim(name){const max=LIMIT[name];if(!max)return;const c=await caches.open(name),k=await c.keys();
  for(let i=0;i<k.length-max;i++)await c.delete(k[i])}
// Opak (no-cors) yanıtlar tarayıcı kotasını çok şişirir; CORS ile tekrar isteyip normal yanıt saklıyoruz
const okToStore=r=>r&&r.ok;
const corsFetch=req=>fetch(req.url,{mode:'cors',credentials:'omit'}).catch(()=>fetch(req));
// Önce önbellek, yoksa ağ (değişmeyen dosyalar: Leaflet, font dosyaları, harita karoları, resimler)
async function cacheFirst(req,name){const hit=await caches.match(req.url);if(hit)return hit;
  const r=await corsFetch(req);if(okToStore(r)){const c=await caches.open(name);await c.put(req.url,r.clone());trim(name)}return r}
// Önce ağ, internet yoksa önbellek (uygulama dosyaları, Vikipedi özetleri, adres aramaları)
async function networkFirst(req,name,opt){try{const r=await fetch(req);if(r.ok){const c=await caches.open(name);c.put(req,r.clone()).then(()=>trim(name))}return r}
  catch(err){const hit=await caches.match(req,opt);if(hit)return hit;throw err}}
// Önbellekteki hemen dönsün, arkada tazelensin (font CSS'i)
async function staleWhileRevalidate(e,name){const u=e.request.url,hit=await caches.match(u);
  const net=corsFetch(e.request).then(async r=>{if(okToStore(r)){const c=await caches.open(name);await c.put(u,r.clone())}return r});
  if(hit){e.waitUntil(net.catch(()=>{}));return hit}return net}

self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;const u=new URL(req.url);
  if(u.origin===location.origin){
    if(req.mode==='navigate')return e.respondWith(networkFirst(req,SHELL_C,{ignoreSearch:true}).catch(()=>caches.match('./index.html')));
    return e.respondWith(networkFirst(req,SHELL_C,{ignoreSearch:true}));}
  const h=u.hostname;
  if(h==='cdnjs.cloudflare.com'||h==='fonts.gstatic.com')return e.respondWith(cacheFirst(req,LIB_C));
  if(h==='fonts.googleapis.com')return e.respondWith(staleWhileRevalidate(e,LIB_C));
  if(/(^|\.)tile\.openstreetmap\.org$|\.basemaps\.cartocdn\.com$/.test(h))return e.respondWith(cacheFirst(req,TILE_C));
  if(h==='upload.wikimedia.org')return e.respondWith(cacheFirst(req,IMG_C));
  if(/\.wikipedia\.org$/.test(h)||h==='www.wikidata.org'||h==='commons.wikimedia.org'||h==='nominatim.openstreetmap.org')return e.respondWith(networkFirst(req,DATA_C));
});
