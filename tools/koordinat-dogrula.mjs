// Rehberlerdeki her yerin koordinatını Vikipedi'den kontrol eder.
// Vikipedi'de bulunan konum, data.js'teki konumdan 150 m'den fazla farklıysa düzeltir.
// Sonucu tools/koordinat-raporu.md dosyasına yazar.
// Kullanım (depo kökünden, internet gerekir): node tools/koordinat-dogrula.mjs
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DATA = path.join(ROOT, 'data.js');
const UA = 'GezginKoordinatKontrol/1.0 (https://kock8379-bit.github.io/gezgin/)';
const MIN_FARK = 150;      // m: bundan küçük farkları olduğu gibi bırak
const IL_YARICAP = 150e3;  // m: bulunan konum rehberin merkezine bundan uzaksa yanlış madde say
const MAX_FARK = 15e3;     // m: bundan büyük farkları otomatik düzeltme, elle kontrole bırak

const KILIT = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'koordinat-kilit.json'), 'utf8'));
const YANLIS = /baraj|\bdam\b|anlam ayrımı|disambiguation|ilçe|district|province|\(il\)|mahalle|neighbourhood|istasyon|station/i;
const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(DATA, 'utf8'), ctx);
const GUIDES = ctx.window.GUIDES;

const sleep = ms => new Promise(r => setTimeout(r, ms));
function dist(a, b, c, d) {
  const R = 6371e3, r = Math.PI / 180, x = (c - a) * r, y = (d - b) * r;
  const h = Math.sin(x / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin(y / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
const norm = s => String(s || '').toLocaleLowerCase('tr').normalize('NFD').replace(/\p{M}/gu, '').replace(/\(.*?\)/g, '').replace(/[^a-z0-9ı]/g, '');

async function ara(lang, q) {
  const u = `https://${lang}.wikipedia.org/w/api.php?` + new URLSearchParams({
    action: 'query', format: 'json', formatversion: '2', generator: 'search', gsrsearch: q, gsrlimit: '5',
    prop: 'coordinates', coprimary: 'primary', redirects: '1'
  });
  for (let k = 0; k < 3; k++) {
    try {
      const r = await fetch(u, { headers: { 'User-Agent': UA } });
      if (r.status === 429) { await sleep(2000 * (k + 1)); continue; }
      if (!r.ok) throw new Error(r.status);
      const j = await r.json();
      return (j.query?.pages || []).sort((a, b) => a.index - b.index);
    } catch (e) { if (k === 2) throw e; await sleep(1000); }
  }
  return [];
}

// Vikidata: ada göre öğe ara, P625 (koordinat) al
async function vikidata(ad, merkez) {
  const g = async u => { const r = await fetch(u, { headers: { 'User-Agent': UA } }); if (!r.ok) throw new Error(r.status); return r.json(); };
  for (const lang of ['tr', 'en']) {
    const s = await g('https://www.wikidata.org/w/api.php?' + new URLSearchParams({ action: 'wbsearchentities', search: ad, language: lang, uselang: lang, limit: '5', format: 'json' }));
    const ids = (s.search || []).filter(x => !YANLIS.test(x.label + ' ' + (x.description || ''))).map(x => x.id);
    if (!ids.length) continue;
    const e = await g('https://www.wikidata.org/w/api.php?' + new URLSearchParams({ action: 'wbgetentities', ids: ids.join('|'), props: 'claims|labels', languages: 'tr|en', format: 'json' }));
    const n = norm(ad);
    for (const id of ids) {
      const ent = e.entities?.[id]; const c = ent?.claims?.P625?.[0]?.mainsnak?.datavalue?.value;
      if (!c || dist(merkez[0], merkez[1], c.latitude, c.longitude) > IL_YARICAP) continue;
      const lb = norm(ent.labels?.[lang]?.value || ent.labels?.tr?.value || ent.labels?.en?.value);
      if (lb === n || lb.includes(n) || (n.includes(lb) && lb.length >= n.length * 0.7))
        return { title: 'wd:' + id, coordinates: [{ lat: c.latitude, lon: c.longitude }] };
    }
  }
  return null;
}

// En iyi adayı seç: koordinatı olan, rehberin bölgesinde kalan; adı benzeyen önce
function sec(pages, ad, merkez) {
  const aday = pages.filter(p => !YANLIS.test(p.title) && p.coordinates?.[0] && dist(merkez[0], merkez[1], p.coordinates[0].lat, p.coordinates[0].lon) < IL_YARICAP);
  const n = norm(ad);
  return aday.find(p => norm(p.title) === n) || aday.find(p => { const t = norm(p.title); return t.includes(n) || (n.includes(t) && t.length >= n.length * 0.7); }) || null;
}

const satirlar = [], bulunamayan = [], supheli = [];
let duzelen = 0, ayni = 0;
let src = fs.readFileSync(DATA, 'utf8');
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

for (const g of GUIDES) {
  for (const p of g.p) {
    const [tr, en, , lat, lon] = p;
    let hit = null, kaynak = '';
    if (KILIT[tr]) {
      const [kl, ko] = KILIT[tr];
      if (dist(lat, lon, kl, ko) < 5) { ayni++; continue; }
      hit = { title: 'elle doğrulandı', coordinates: [{ lat: kl, lon: ko }] }; kaynak = 'elle';
    }
    if (!hit) try {
      hit = sec(await ara('tr', `${tr} ${g.il || g.n[0]}`), tr, g.c) || sec(await ara('tr', tr), tr, g.c);
      if (hit) kaynak = 'tr:' + hit.title;
      else { hit = sec(await ara('en', en), en, g.c); if (hit) kaynak = 'en:' + hit.title; }
      if (!hit) { hit = await vikidata(tr, g.c) || await vikidata(en, g.c); if (hit) kaynak = hit.title; }
    } catch (e) { bulunamayan.push(`${g.n[0]} – ${tr} (hata: ${e.message})`); continue; }
    await sleep(120);
    if (!hit) { bulunamayan.push(`${g.n[0]} – ${tr}`); continue; }
    const yl = +hit.coordinates[0].lat.toFixed(4), yo = +hit.coordinates[0].lon.toFixed(4);
    const fark = dist(lat, lon, yl, yo);
    if (fark < MIN_FARK) { ayni++; continue; }
    if (fark > MAX_FARK && kaynak !== 'elle') { supheli.push(`${g.n[0]} – ${tr}: Vikipedi ${kaynak} → ${yl}, ${yo} (${Math.round(fark / 1000)} km uzak)`); continue; }
    // data.js içinde bu yerin satırındaki iki sayıyı değiştir (tek ya da çift tırnaklı)
    const re = new RegExp(`(\\[\\s*['"]${esc(tr)}['"]\\s*,\\s*['"][^'"]*['"]\\s*,\\s*['"](?:hist|museum)['"]\\s*,\\s*)(-?[\\d.]+)\\s*,\\s*(-?[\\d.]+)`);
    if (!re.test(src)) { bulunamayan.push(`${g.n[0]} – ${tr} (satır bulunamadı)`); continue; }
    src = src.replace(re, `$1${yl},${yo}`);
    duzelen++;
    satirlar.push(`| ${g.n[0]} | ${tr} | ${lat}, ${lon} | ${yl}, ${yo} | ${Math.round(fark)} m | ${kaynak} |`);
  }
}

fs.writeFileSync(DATA, src);
const rapor = `# Koordinat kontrol raporu

Son çalışma: ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC

- Kontrol edilen yer: ${GUIDES.reduce((a, g) => a + g.p.length, 0)}
- Zaten doğru (${MIN_FARK} m'den az fark): ${ayni}
- Düzeltilen: ${duzelen}
- Şüpheli, ${MAX_FARK / 1000} km'den fazla fark (elle kontrol edilmeli): ${supheli.length}
- Vikipedi'de bulunamayan (elle kontrol edilmeli): ${bulunamayan.length}

## Düzeltilenler

| Şehir | Yer | Eski | Yeni | Fark | Kaynak |
|---|---|---|---|---|---|
${satirlar.join('\n') || '| – | – | – | – | – | – |'}

## Şüpheliler

${supheli.map(x => '- ' + x).join('\n') || '- Yok'}

## Bulunamayanlar

${bulunamayan.map(x => '- ' + x).join('\n') || '- Yok'}
`;
fs.writeFileSync(path.join(ROOT, 'tools', 'koordinat-raporu.md'), rapor);
console.log(`Düzeltilen: ${duzelen}, doğru: ${ayni}, şüpheli: ${supheli.length}, bulunamayan: ${bulunamayan.length}`);
