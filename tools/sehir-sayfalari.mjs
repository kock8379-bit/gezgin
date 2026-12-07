// Şehir rehberi sayfalarını ve site haritasını data.js'ten üretir.
// Kullanım: node tools/sehir-sayfalari.mjs   (depo kökünden)
// Rehber verisi değişince yeniden çalıştırıp çıkan dosyaları commit edin.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = 'https://kock8379-bit.github.io/gezgin/';
const today = new Date().toISOString().slice(0, 10);

const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'data.js'), 'utf8'), ctx);
const GUIDES = ctx.window.GUIDES;
// Vikidata'dan gelen ek yerler (tools/zenginlestir.mjs)
const EXTRA_JS = path.join(ROOT, 'extra.js');
if (fs.existsSync(EXTRA_JS)) {
  vm.runInNewContext(fs.readFileSync(EXTRA_JS, 'utf8'), ctx);
  for (const g of GUIDES) { const x = ctx.window.EXTRA?.[g.id]; if (x) g.p.push(...x); }
}

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const json = o => JSON.stringify(o).replace(/</g, '\\u003c');
const kind = c => (c === 'museum' ? 'Müze' : 'Tarihi yer');
const listTR = a => (a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' ve ' + a.at(-1));
const gmaps = (lat, lon) => `https://www.google.com/maps/search/?api=1&query=${lat},${lon}`;

function page(g) {
  const name = g.n[0];
  const url = `${BASE}${g.id}/`;
  const places = g.p.map(p => ({ name: p[0], en: p[1], cat: p[2], lat: p[3], lon: p[4], note: p[5] || '' }));
  const nMus = places.filter(p => p.cat === 'museum').length;
  const title = `${name} Tarihi Yerler ve Müzeler: Gezilecek ${places.length} Yer | Anadolu Rehberi`;
  const top = places.slice(0, 3).map(p => p.name);
  let desc = `${name} tarihi yerler rehberi: ${listTR(top)}${places.length > 3 ? ` dahil ${places.length} yer` : ''}. Kısa hikâyeleri, konumları ve haritada gezi rotası.`;
  if (desc.length > 160) desc = `${name} tarihi yerler ve müzeler rehberi: gezilecek ${places.length} yerin kısa hikâyesi, konumu ve haritada gezi rotası.`;
  const others = GUIDES.filter(x => x.id !== g.id);

  const ld = [
    {
      '@context': 'https://schema.org', '@type': 'TouristDestination', name, url, description: desc, inLanguage: 'tr',
      geo: { '@type': 'GeoCoordinates', latitude: g.c[0], longitude: g.c[1] },
      includesAttraction: places.map(p => ({
        '@type': p.cat === 'museum' ? 'Museum' : 'TouristAttraction', name: p.name, alternateName: p.en, description: p.note,
        geo: { '@type': 'GeoCoordinates', latitude: p.lat, longitude: p.lon }, hasMap: gmaps(p.lat, p.lon)
      }))
    },
    {
      '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Anadolu Rehberi', item: BASE },
        { '@type': 'ListItem', position: 2, name: `${name} tarihi yerler`, item: url }
      ]
    }
  ];

  return `<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1d">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Anadolu Rehberi">
<meta property="og:title" content="${esc(`${name} tarihi yerler ve müzeler`)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${BASE}icon-512.png">
<meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary">
<link rel="icon" href="../icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../icon-192.png">
<link rel="manifest" href="../manifest.json">
<script type="application/ld+json">${json(ld)}</script>
<style>
:root{color-scheme:light dark;--bg:light-dark(#f6efe4,#17120e);--card:light-dark(#fffaf2,#241b15);--ink:light-dark(#2a1a12,#f3e9dc);--mute:light-dark(#6b5b4e,#b3a291);--brand:#7a2e1d;--link:light-dark(#9a3a1f,#f3a77f);--line:light-dark(#e6d9c6,#3a2d24);--cream:#fbeee0;--night:#1d2a44}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
h1,h2{font-family:Georgia,"Times New Roman",serif;line-height:1.15;margin:0}
a{color:var(--link)}
.wrap{max-width:860px;margin:0 auto;padding:0 max(4vw,16px)}
nav{background:var(--brand);color:var(--cream)}
nav .wrap{display:flex;align-items:center;gap:12px;min-height:56px}
nav a{color:var(--cream);text-decoration:none;font-weight:700}
nav .logo{font:800 22px Georgia,serif;margin-right:auto}
header{background:${g.col};color:#fff;padding:40px 0 32px}
header .crumb{font-size:14px;opacity:.9;margin:0 0 10px}
header .crumb a{color:#fff}
header h1{font-size:clamp(30px,6vw,46px)}
header p.lead{margin:12px 0 0;font-size:18px;max-width:60ch}
.cta{display:inline-block;margin-top:18px;background:#fff;color:#2a1a12;padding:12px 20px;border-radius:24px;font-weight:700;text-decoration:none}
main{padding:28px 0 40px}
ol.places{list-style:none;margin:0;padding:0;display:grid;gap:14px;counter-reset:p}
ol.places li{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px 14px 62px;position:relative}
ol.places li::before{counter-increment:p;content:counter(p);position:absolute;left:16px;top:16px;width:32px;height:32px;border-radius:50%;background:var(--brand);color:var(--cream);display:grid;place-items:center;font-weight:700}
ol.places h2{font-size:22px}
.kind{color:var(--mute);font-size:14px;margin:2px 0 6px}
ol.places p{margin:0 0 8px}
.links{font-size:15px;display:flex;gap:16px;flex-wrap:wrap}
section.more{margin-top:36px}
section.more h2{font-size:24px;margin-bottom:12px}
.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0;padding:0}
.chips a{display:inline-block;padding:8px 14px;border:1.5px solid var(--line);border-radius:20px;text-decoration:none;color:var(--ink);font-weight:600}
.ghero{margin:0 0 22px}.ghero img{display:block;width:100%;aspect-ratio:16/9;max-height:360px;object-fit:cover;border-radius:16px;background:var(--line)}
.ghero figcaption{font-size:13px;color:var(--mute);padding:6px 4px 0;line-height:1.4}.ghero figcaption a{color:inherit}
section.yorum{margin-top:36px}section.yorum h4{font:700 24px Georgia,"Times New Roman",serif;margin:0 0 12px}
.gz-c-btn{min-height:44px;padding:0 18px;border-radius:22px;font:inherit;font-weight:700;background:var(--card);color:var(--ink);border:1.5px solid var(--line);cursor:pointer}
.gz-c-note{color:var(--mute);font-size:14px;margin:6px 0 0}.gz-c-box{margin-top:10px}
footer{background:var(--night);color:var(--cream);padding:24px 0;font-size:14px}
footer a{color:#f3c38f}
</style>
</head>
<body>
<nav><div class="wrap"><a class="logo" href="../">Anadolu Rehberi</a><a href="../#rehberler">Rehberler</a></div></nav>
<header><div class="wrap">
  <p class="crumb"><a href="../">Anadolu Rehberi</a> › ${esc(name)}</p>
  <h1>${esc(name)} tarihi yerler ve müzeler</h1>
  <p class="lead">${esc(g.r[0])}: ${esc(name)} için seçilmiş ${places.length} “mutlaka gör” noktası${nMus ? `, ${nMus} müze dahil` : ''}. Her yerin kısa hikâyesi ve konumu aşağıda.</p>
  <a class="cta" href="../?g=${g.id}">Haritada aç ve gezi listene ekle</a>
</div></header>
<main><div class="wrap">
  <div id="cover"></div>
  <ol class="places">
${places.map(p => `    <li><h2>${esc(p.name)}</h2><div class="kind">${kind(p.cat)}${p.en !== p.name ? ` · ${esc(p.en)}` : ''}</div><p>${esc(p.note)}</p><div class="links"><a href="${gmaps(p.lat, p.lon)}" target="_blank" rel="noopener">Google Haritalar’da gör</a><a href="https://tr.wikipedia.org/w/index.php?search=${encodeURIComponent(p.name)}" target="_blank" rel="noopener">Vikipedi</a></div></li>`).join('\n')}
  </ol>
  <section class="yorum" id="yorumlar"></section>
  <section class="more">
    <h2>Diğer şehir rehberleri</h2>
    <ul class="chips">${others.map(o => `<li><a href="../${o.id}/">${esc(o.n[0])}</a></li>`).join('')}</ul>
  </section>
</div></main>
<footer><div class="wrap"><p><b>Anadolu Rehberi</b> · Ziyaret saatlerini gitmeden önce doğrulayın. Konumlar: OpenStreetMap ve Vikipedi.</p></div></footer>
<script src="../covers.js"></script>
<script src="../comments.js"></script>
<script>(()=>{const b=document.getElementById('yorumlar'),h=Comments.html(Comments.cityTerm(${json(g.id)},${json(name)}),'tr');if(h)b.outerHTML=h.replace('class="gz-comments"','class="gz-comments yorum" id="yorumlar"');else b.remove()})();
Covers.load().then(()=>{document.getElementById('cover').innerHTML=Covers.heroHTML(${json(g.id)},'tr')});</script>
</body>
</html>
`;
}

for (const g of GUIDES) {
  fs.mkdirSync(path.join(ROOT, g.id), { recursive: true });
  fs.writeFileSync(path.join(ROOT, g.id, 'index.html'), page(g));
}

const urls = [
  `  <url><loc>${BASE}</loc><lastmod>${today}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>`,
  ...GUIDES.map(g => `  <url><loc>${BASE}${g.id}/</loc><lastmod>${today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>`)
];
fs.writeFileSync(path.join(ROOT, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join('\n')}
</urlset>
`);

// Ana sayfadaki taranabilir şehir bağlantıları (işaretler arasını yeniler)
const idx = path.join(ROOT, 'index.html');
const html = fs.readFileSync(idx, 'utf8');
const links = GUIDES.map(g => `<a href="${g.id}/">${esc(g.n[0])}</a>`).join(' · ');
const out = html.replace(/(<!-- sehir-linkleri -->)[\s\S]*?(<!-- \/sehir-linkleri -->)/, `$1${links}$2`);
if (out === html && !html.includes(links)) console.warn('Uyarı: index.html içinde <!-- sehir-linkleri --> işaretleri bulunamadı.');
fs.writeFileSync(idx, out);

console.log(`${GUIDES.length} şehir sayfası ve sitemap.xml üretildi.`);
