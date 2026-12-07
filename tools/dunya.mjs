// Dünya rehberleri: her ülke için en bilinen tarihi yerler ve müzeler (Vikidata).
// Seçim: UNESCO Dünya Mirası kültürel alanları + dünyaca bilinen (çok dilde Vikipedi maddesi olan)
//        müzeler, saraylar, kaleler, katedraller, tapınaklar, camiler, antik kentler, anıtlar.
// Sıralama: Vikipedi dil sayısı (ne kadar çok dilde maddesi varsa o kadar bilinir).
// Çıktı: world.js → window.WORLD=[{id,iso,cont,c,n:[TR,EN],p:[[TR,EN,kat,enlem,boylam,notTR,notEN,trwiki,enwiki,resim,dil sayısı]]}]
// Türkiye dahil edilmez (81 il rehberi ayrı). Kullanım: node tools/dunya.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const UA = 'GezginRehber/1.0 (https://gezginharita.com/)';
const MAX_YER = 500;       // ülke başına en fazla yer
const MIN_YER = 3;         // bundan az yeri olan ülke eklenmez
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function sparql(q, ad) {
  for (let k = 0; k < 5; k++) {
    try {
      const r = await fetch('https://query.wikidata.org/sparql', {
        method: 'POST',
        headers: { 'User-Agent': UA, 'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ query: q })
      });
      if (r.status === 429) { await sleep(8000 * (k + 1)); continue; }
      if (!r.ok) throw new Error(`${r.status} ${(await r.text()).slice(0, 200)}`);
      const d = (await r.json()).results.bindings;
      console.log(`  ${ad}: ${d.length} satır`);
      return d;
    } catch (e) { console.log(`  ${ad}: hata (${String(e.message).slice(0, 120)}), tekrar`); if (k === 4) throw e; await sleep(6000 * (k + 1)); }
  }
  return [];
}
const v = (b, k) => b[k]?.value;
const qid = u => u?.split('/').pop();
const pt = s => { const m = /Point\(([-\d.eE]+) ([-\d.eE]+)\)/.exec(s || ''); return m ? [+(+m[2]).toFixed(5), +(+m[1]).toFixed(5)] : null; };
const title = u => u ? decodeURIComponent(u.split('/wiki/')[1] || '').replace(/_/g, ' ') : '';
const file = u => u ? decodeURIComponent(u.split('/').pop()).replace(/_/g, ' ') : '';

// 1) Ülkeler: ISO kodu, kıta, merkez
const KITA = { Q46: 'eu', Q48: 'as', Q15: 'af', Q49: 'na', Q18: 'sa', Q538: 'oc', Q55643: 'oc', Q51: 'an' };
const ulkeler = await sparql(`SELECT ?u ?iso ?k ?c ?tr ?en WHERE {
  ?u wdt:P31 wd:Q3624078 ; wdt:P297 ?iso .
  FILTER NOT EXISTS { ?u wdt:P576 [] }
  OPTIONAL { ?u wdt:P30 ?k } OPTIONAL { ?u wdt:P625 ?c }
  OPTIONAL { ?u rdfs:label ?tr FILTER(lang(?tr)="tr") } OPTIONAL { ?u rdfs:label ?en FILTER(lang(?en)="en") } }`, 'ülkeler');
const U = {};
for (const b of ulkeler) {
  const q = qid(v(b, 'u')), iso = v(b, 'iso');
  if (!U[q]) U[q] = { q, iso, kitalar: new Set(), c: pt(v(b, 'c')), n: [v(b, 'tr') || v(b, 'en'), v(b, 'en')] };
  const k = KITA[qid(v(b, 'k'))]; if (k) U[q].kitalar.add(k);
}
// birden çok kıtadaki ülkeler için tek kıta seç
const TEK = { RU: 'eu', TR: 'as', EG: 'af', KZ: 'as', GE: 'as', AZ: 'as', AM: 'as', CY: 'eu', ID: 'as', PA: 'na', TT: 'na', US: 'na', FR: 'eu', ES: 'eu', PT: 'eu', GB: 'eu', NL: 'eu', DK: 'eu', NO: 'eu', CL: 'sa', EC: 'sa', AU: 'oc', NZ: 'oc', PG: 'oc', TL: 'as', YE: 'as' };
for (const u of Object.values(U)) u.cont = TEK[u.iso] || [...u.kitalar][0] || 'eu';
console.log(`Ülke: ${Object.keys(U).length}`);
const ULKE_VAL = Object.keys(U).filter(q => q !== 'Q43').map(q => 'wd:' + q).join(' ');

// 2) Yer grupları: [kategori, sınıf koşulu, en az dil sayısı]
const DOGA = 'wd:Q46169 wd:Q179049 wd:Q8502 wd:Q23397 wd:Q4022 wd:Q1286517 wd:Q23442 wd:Q35666 wd:Q473972 wd:Q2616791 wd:Q759421';
// [kategori, sınıflar (doğrudan "örneği" P31), en az dil sayısı, ad]
const GRUP = [
  ['hist', null, 5, 'unesco'],
  ['museum', 'Q33506 Q207694 Q588140 Q3329412 Q2668072 Q756102 Q2087181 Q1007870', 6, 'müzeler'],
  ['hist', 'Q16560 Q53536964 Q751876 Q23413 Q57831 Q1785071 Q57821', 7, 'saray ve kaleler'],
  ['hist', 'Q2977 Q56242215 Q163687 Q44613', 8, 'katedral ve manastırlar'],
  ['hist', 'Q16970', 14, 'kiliseler'],
  ['hist', 'Q32815 Q44539 Q842402 Q5393308 Q697295 Q1129743', 7, 'cami ve tapınaklar'],
  ['hist', 'Q839954 Q15661340 Q1081138 Q109607', 6, 'antik kent ve ören yerleri'],
  ['hist', 'Q162875 Q4989906 Q1497375', 12, 'anıt ve anıt mezarlar'],
  ['hist', 'Q12280', 30, 'tarihi köprüler'],
];
// Hafif sorgu: yalnızca öğe, ülke, koordinat, resim, dil sayısı (adlar sonra API'den)
const sorgu = (siniflar, min) => `SELECT ?item ?u ?c ?sl ?img WHERE {
  ${siniflar ? `VALUES ?cls { ${siniflar.split(' ').map(q => 'wd:' + q).join(' ')} } ?item wdt:P31 ?cls .` : '?item wdt:P1435 wd:Q9259 .'}
  ?item wikibase:sitelinks ?sl . FILTER(?sl >= ${min})
  ?item wdt:P17 ?u ; wdt:P625 ?c .
  OPTIONAL { ?item wdt:P18 ?img }
}`;
const DOGA_RE = /\b(national park|island|islands|archipelago|atoll|desert|coast|forest|mountain|mountains|lake|reef|biosphere|marine|volcan\w*|wildlife|nature reserve|valley|glacier|river|waterfall|falls|wetland|rainforest|cave system|natural)\b/i;
const KULTUR_RE = /\b(temple|church|cathedral|mosque|monaster\w*|monastic|archaeolog\w*|historic\w*|ancient|ruins?|castle|fort\w*|palace|tomb|city walls?|old town|cultural|rock art|petroglyph\w*|pyramid\w*|museum|monument|citadel|inca|incan|maya|mayan|aztec|settlement|shrine|statue|sculpture|bridge|aqueduct|mine|sacred|pilgrimage|geoglyphs?|burial|necropolis|amphitheatre|theatre|wall|tower|gate|century)\b/i;
const SEHIR_RE = /^(historic (city|town|centre|center|district|quarter)|old (town|city)|walled city|medieval (city|town)|colonial (city|town)|city|town|port city|ancient city and (port|capital))\b(?! walls)/i;
const DUZ_SEHIR_RE = /^(city|town|capital city|capital|commune|comune|municipality|village|port city|metropolis|largest city|special ward|prefecture|province|region|county|district)\b/i;
const ARKEO = new Set(['Q839954', 'Q15661340', 'Q109607', 'Q1081138', 'Q2065736', 'Q16560', 'Q23413', 'Q44539']);
const DOGA_SET = new Set(DOGA.split(' ').map(x => x.replace('wd:', '')));

const YER = new Map();   // qid → kayıt
for (const [kat, siniflar, min, ad] of GRUP) {
  const rows = await sparql(sorgu(siniflar, min), ad);
  for (const b of rows) {
    const q = qid(v(b, 'item')), c = pt(v(b, 'c')), u = qid(v(b, 'u'));
    if (!c || !U[u] || u === 'Q43') continue;
    const old = YER.get(q);
    if (old) { if (kat === 'museum') old.kat = 'museum'; if (ad === 'unesco') old.unesco = true; continue; }
    YER.set(q, { q, u, kat, c, sl: +v(b, 'sl'), unesco: ad === 'unesco', img: file(v(b, 'img')) });
  }
  await sleep(3000);
}
console.log(`Aday yer: ${YER.size}`);

// Adlar, açıklamalar, Vikipedi başlıkları ve tür (doğa alanlarını ayıklamak için): Wikidata API, 50'şer
async function api(ids) {
  const u = `https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&ids=${ids.join('|')}&props=labels|descriptions|sitelinks|claims&languages=tr|en&sitefilter=trwiki|enwiki`;
  for (let k = 0; k < 5; k++) {
    try { const r = await fetch(u, { headers: { 'User-Agent': UA } }); if (r.ok) return (await r.json()).entities || {}; await sleep(5000 * (k + 1)); }
    catch { await sleep(5000 * (k + 1)); }
  }
  return {};
}
const ids = [...YER.keys()];
for (let i = 0; i < ids.length; i += 50) {
  const ent = await api(ids.slice(i, i + 50));
  for (const [q, e] of Object.entries(ent)) {
    const y = YER.get(q); if (!y) continue;
    const P31 = (e.claims?.P31 || []).map(c => c.mainsnak?.datavalue?.value?.id);
    // "Sona erdi" (P576) yıkılmış yapı demek olabilir; ama antik kentler ve ören yerleri için doğal: onlar kalsın
    const arkeo = P31.some(x => ARKEO.has(x));
    if (((e.claims?.P576 || []).length && !arkeo) || P31.some(x => DOGA_SET.has(x))) { YER.delete(q); continue; }
    y.tr = e.labels?.tr?.value || e.labels?.en?.value; y.en = e.labels?.en?.value || y.tr;
    y.dtr = e.descriptions?.tr?.value || ''; y.den = e.descriptions?.en?.value || '';
    y.trw = e.sitelinks?.trwiki?.title || ''; y.enw = e.sitelinks?.enwiki?.title || '';
    if (!y.en) { YER.delete(q); continue; }
    // Doğa alanları (ada, milli park, çöl, sahil...) çıkar; kültürel bir iz taşıyanlar kalır
    const metin = `${y.en} ${y.den}`;
    if (DOGA_RE.test(metin) && !KULTUR_RE.test(metin)) { YER.delete(q); continue; }
    // Bütün bir şehir ya da bölge ise (Verona, Kyoto...) belirli yapıların arkasına düşsün
    // Düz şehir maddeleri ("city in Japan") gezilecek tek bir yer değil: çıkar (şehirler aramayla bulunur)
    if (DUZ_SEHIR_RE.test(y.den)) { YER.delete(q); continue; }
    // savaş mezarlıkları gibi küçük anma yerleri (Père Lachaise gibi çok bilinenler kalır)
    if (/\b(cemetery|war grave|necropole nationale|ossuary|memorial plaque|office|skyscraper|headquarters)\b/i.test(metin) && y.sl < 25) { YER.delete(q); continue; }
    // "tarihi merkez" gibi bütün bir bölge ise belirli yapıların arkasına düşsün
    if (SEHIR_RE.test(y.den)) y.sl = Math.round(y.sl * 0.35);
  }
  if (i % 5000 === 0) console.log(`  ayrıntı: ${Math.min(i + 50, ids.length)}/${ids.length}`);
  await sleep(250);
}
for (const [q, y] of YER) if (!y.en) YER.delete(q);
console.log(`Ayıklandıktan sonra: ${YER.size}`);

// 3) Ülkelere dağıt, bilinirliğe göre sırala, yakın kopyaları ayıkla
function dist(a, b) { const R = 6371e3, r = Math.PI / 180, x = (b[0] - a[0]) * r, y = (b[1] - a[1]) * r; const h = Math.sin(x / 2) ** 2 + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin(y / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); }
const RENK = { eu: '#2f4f7a', as: '#7a2e1d', af: '#9a5b14', na: '#2f6b5e', sa: '#5b3f7a', oc: '#1f6f8b', an: '#4a6070' };
const WORLD = [];
for (const u of Object.values(U)) {
  if (u.q === 'Q43') continue;
  // UNESCO alanlarına küçük bir öncelik ver
  const puan = y => y.sl + (y.unesco ? Math.min(15, y.sl) : 0);
  const list = [...YER.values()].filter(y => y.u === u.q).sort((a, b) => puan(b) - puan(a));
  const sec = [];
  for (const y of list) {
    if (sec.some(s => dist(s.c, y.c) < 150 && (s.en === y.en || s.enw && s.enw === y.enw))) continue;
    sec.push(y); if (sec.length >= MAX_YER) break;
  }
  if (sec.length < MIN_YER) continue;
  // merkez: yoksa yerlerin ortalaması
  const c = u.c || [sec.reduce((s, y) => s + y.c[0], 0) / sec.length, sec.reduce((s, y) => s + y.c[1], 0) / sec.length];
  WORLD.push({ id: 'w-' + u.iso.toLowerCase(), iso: u.iso, cont: u.cont, c: c.map(x => +x.toFixed(4)), col: RENK[u.cont] || '#2f4f7a', n: u.n,
    p: sec.map(y => [y.tr, y.en, y.kat, y.c[0], y.c[1], y.dtr, y.den, y.trw, y.enw, y.img, y.sl, y.q]) });
}
// Sıra: önce en çok turist çeken ülkeler (dünya turizm sıralamalarına göre elle), sonra bilinirlik
const TOP = 'FR IT ES US GB GR JP EG DE CN MX PT TH NL AT CZ HR IN PE MA BR AE JO IR VN KH ID AR RU HU PL IL BE IE CH MA LK NP KR MY SG ZA TN UZ AZ GE AM'.split(' ');
const ust = w => { const k = TOP.indexOf(w.iso); return k < 0 ? 999 : k; };
const unv = w => w.p.slice(0, 10).reduce((s, p) => s + p[10], 0);
WORLD.sort((a, b) => ust(a) - ust(b) || unv(b) - unv(a));
const yerSay = WORLD.reduce((s, w) => s + w.p.length, 0);
if (WORLD.length < 100 || yerSay < 5000) throw new Error(`Beklenenden az veri (${WORLD.length} ülke, ${yerSay} yer), durduruldu.`);
// Çıktı: world.js (ülke listesi + her ülkenin ilk 3 yeri) ve world/<iso>.js (ülkenin tüm yerleri; ülke açılınca yüklenir)
const OUTDIR = path.join(ROOT, 'world');
fs.rmSync(OUTDIR, { recursive: true, force: true }); fs.mkdirSync(OUTDIR, { recursive: true });
const tarih = new Date().toISOString().slice(0, 10);
for (const w of WORLD) {
  fs.writeFileSync(path.join(OUTDIR, w.iso.toLowerCase() + '.js'),
    `/* ${w.n[1]} · ${w.p.length} yer · Vikidata (CC0) · ${tarih} */\nwindow.WP=window.WP||{};WP[${JSON.stringify(w.id)}]=[\n${w.p.map(p => JSON.stringify(p)).join(',\n')}\n];\n`);
}
const ozet = WORLD.map(w => ({ ...w, cnt: w.p.length, mus: w.p.filter(p => p[2] === 'museum').length, p: w.p.slice(0, 3) }));
const out = `/* Dünya rehberleri: Vikidata'dan otomatik üretilir (tools/dunya.mjs). Elle düzenlemeyin.
   Son güncelleme: ${tarih} · ${WORLD.length} ülke · ${yerSay} yer
   Her ülkenin tüm yerleri world/<iso>.js dosyasında. Kaynak: Wikidata (CC0) */
window.WORLD=[\n${ozet.map(w => JSON.stringify(w)).join(',\n')}\n];\n`;
fs.writeFileSync(path.join(ROOT, 'world.js'), out);
const boyut = fs.readdirSync(OUTDIR).reduce((s, f) => s + fs.statSync(path.join(OUTDIR, f)).size, 0);
console.log(`world.js: ${WORLD.length} ülke, ${yerSay} yer, özet ${(out.length / 1024).toFixed(0)} KB, ülke dosyaları ${(boyut / 1024).toFixed(0)} KB`);
console.log('İlk 20:', WORLD.slice(0, 20).map(w => `${w.n[0]}(${w.p.length})`).join(', '));
