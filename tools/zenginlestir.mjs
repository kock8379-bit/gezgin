// Her il rehberine Vikidata'dan müze ve tarihi yer ekler.
// Çıktı: extra.js  →  window.EXTRA = { ilId: [[TR ad, EN ad, kat, enlem, boylam, not TR, not EN, Vikipedi], ...] }
// Elle seçilmiş yerler (data.js) korunur; aynı yer ikinci kez eklenmez.
// Kullanım (depo kökünden, internet gerekir): node tools/zenginlestir.mjs
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const UA = 'GezginRehber/1.0 (https://kock8379-bit.github.io/gezgin/)';
const MAX_MUZE = 30, MAX_TARIHI = 30;      // il başına en fazla

const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'data.js'), 'utf8'), ctx);
const GUIDES = ctx.window.GUIDES;

const norm = s => String(s || '').toLocaleLowerCase('tr').normalize('NFD').replace(/\p{M}/gu, '').replace(/\(.*?\)/g, '').replace(/\b(ili|province)\b/g, '').replace(/[^a-z0-9ı]/g, '');
function dist(a, b, c, d) {
  const R = 6371e3, r = Math.PI / 180, x = (c - a) * r, y = (d - b) * r;
  const h = Math.sin(x / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin(y / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function sparql(q) {
  for (let k = 0; k < 4; k++) {
    try {
      const r = await fetch('https://query.wikidata.org/sparql', {
        method: 'POST',
        headers: { 'User-Agent': UA, 'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ query: q })
      });
      if (r.status === 429) { await sleep(5000 * (k + 1)); continue; }
      if (!r.ok) { const t = (await r.text()).slice(0, 300); const e = new Error(`${r.status} ${t}`); e.timeout = /timeout|TimeoutException/i.test(t) || r.status === 500; throw e; }
      return (await r.json()).results.bindings;
    } catch (e) { if (k === 3 || e.timeout) throw e; await sleep(4000); }
  }
  return [];
}
const v = (b, k) => b[k]?.value;
const qid = u => u?.split('/').pop();
const pt = s => { const m = /Point\(([-\d.]+) ([-\d.]+)\)/.exec(s || ''); return m ? [+(+m[2]).toFixed(5), +(+m[1]).toFixed(5)] : null; };

// 1) Türkiye'nin 81 ili (Q48336 = Türkiye ili) → rehber eşlemesi
const iller = await sparql(`SELECT ?il ?tr ?c WHERE { ?il wdt:P31 wd:Q48336 ; wdt:P625 ?c . OPTIONAL { ?il rdfs:label ?tr FILTER(lang(?tr)="tr") } }`);
const IL = {};   // qid → {g, c}
for (const b of iller) {
  const n = norm(v(b, 'tr'));
  const g = GUIDES.find(x => norm(x.il) === n);
  if (g) IL[qid(v(b, 'il'))] = { g, c: pt(v(b, 'c')) };
}
console.log(`İl eşleşmesi: ${Object.keys(IL).length}/81`);
if (Object.keys(IL).length < 75) throw new Error('İl eşleşmesi beklenenden az, durduruldu.');
const IL_VALUES = Object.keys(IL).map(q => 'wd:' + q).join(' ');

// 2) Gruplar: [kategori, sınıf yolu, en az Vikipedi bağlantısı, ek koşul]
const GRUPLAR = [
  ['museum', 'wdt:P31/wdt:P279? wd:Q33506', 0, ''],                                   // müze
  ['hist', 'wdt:P31/wdt:P279? wd:Q839954', 1, ''],                                    // arkeolojik alan
  ['hist', 'wdt:P31/wdt:P279? wd:Q15661340', 1, ''],                                  // antik kent
  ['hist', 'wdt:P31/wdt:P279? wd:Q23413', 1, ''],                                     // kale
  ['hist', 'wdt:P31/wdt:P279? wd:Q57821', 1, ''],                                     // tahkimat, sur
  ['hist', 'wdt:P31/wdt:P279? wd:Q16560', 1, 'OPTIONAL { ?item wdt:P571 ?t } FILTER(!BOUND(?t) || YEAR(?t) < 1923)'],                                     // saray
  ['hist', 'wdt:P31/wdt:P279? wd:Q162875', 1, ''],                                    // türbe, anıt mezar
  ['hist', 'wdt:P31/wdt:P279? wd:Q132834', 1, ''],                                    // medrese
  ['hist', 'wdt:P31/wdt:P279? wd:Q4989906', 1, '?item wdt:P571 ?t FILTER(YEAR(?t) < 1923)'],                                   // anıt
  ['hist', 'wdt:P31/wdt:P279? wd:Q32815', 3, 'OPTIONAL { ?item wdt:P571 ?t } FILTER(!BOUND(?t) || YEAR(?t) < 1923)'], // cami
  ['hist', 'wdt:P31/wdt:P279? wd:Q16970', 2, 'OPTIONAL { ?item wdt:P571 ?t } FILTER(!BOUND(?t) || YEAR(?t) < 1923)'], // kilise
  ['hist', 'wdt:P31/wdt:P279? wd:Q12280', 2, '?item wdt:P571 ?t FILTER(YEAR(?t) < 1900)'],                           // köprü (1900 öncesi)
];

const sorgu = (yol, min, ek, ilYolu) => `
SELECT ?item ?tr ?en ?dtr ?den ?c ?sl ?il ?trw WHERE {
  ?item ${yol} ; wdt:P17 wd:Q43 ; wdt:P625 ?c ; wikibase:sitelinks ?sl .
  FILTER(?sl >= ${min})
  ${ilYolu ? `VALUES ?il { ${IL_VALUES} } ?item wdt:P131/wdt:P131?/wdt:P131? ?il .` : ''}
  FILTER NOT EXISTS { ?item wdt:P576 [] }
  FILTER NOT EXISTS { ?item wdt:P5817 wd:Q56556915 }
  ${ek}
  OPTIONAL { ?item rdfs:label ?tr FILTER(lang(?tr)="tr") }
  OPTIONAL { ?item rdfs:label ?en FILTER(lang(?en)="en") }
  OPTIONAL { ?item schema:description ?dtr FILTER(lang(?dtr)="tr") }
  OPTIONAL { ?item schema:description ?den FILTER(lang(?den)="en") }
  OPTIONAL { ?trw schema:about ?item ; schema:isPartOf <https://tr.wikipedia.org/> }
}`;

const bulunan = new Map();   // qid → kayıt
for (const [kat, yol, min, ek] of GRUPLAR) {
  let rows, ilYolu = true;
  try { rows = await sparql(sorgu(yol, min, ek, true)); }
  catch (e) { console.log(`  il yoluyla sorgu başarısız (${e.message.slice(0, 60)}), en yakın il merkezine göre atanacak`); ilYolu = false; rows = await sparql(sorgu(yol, min, ek, false)); }
  let n = 0;
  for (const b of rows) {
    const id = qid(v(b, 'item')), c = pt(v(b, 'c'));
    if (!c) continue;
    let il = ilYolu ? IL[qid(v(b, 'il'))] : null;
    if (!ilYolu) {   // en yakın il merkezi
      let best = null, bd = Infinity;
      for (const x of Object.values(IL)) { const d = dist(c[0], c[1], x.c[0], x.c[1]); if (d < bd) { bd = d; best = x; } }
      il = best;
    }
    if (!il) continue;
    const tr = v(b, 'tr'), en = v(b, 'en');
    if (!tr && !en) continue;
    if (/^Q\d+$/.test(tr || en)) continue;
    if (GUIDES.some(x => norm(x.il) === norm(tr || en))) continue;   // ilin kendisi (ör. "Sivas")
    const eski = bulunan.get(id);
    if (eski) { if (kat === 'museum') eski.kat = 'museum'; continue; }
    bulunan.set(id, { id, g: il.g, kat, c, tr: tr || en, en: en || tr, dtr: v(b, 'dtr') || '', den: v(b, 'den') || '', sl: +v(b, 'sl'),
      trw: v(b, 'trw') ? decodeURIComponent(v(b, 'trw').split('/wiki/')[1]).replace(/_/g, ' ') : '' });
    n++;
  }
  console.log(`${kat} ${yol.split(' ').pop()}: ${rows.length} satır, ${n} yeni`);
  await sleep(1500);
}

// 3) İl başına sırala, elle seçilmiş yerlerle çakışanları at, sınırla
const EXTRA = {};
let toplam = 0;
for (const g of GUIDES) {
  const elle = g.p.map(p => ({ n: norm(p[0]), e: norm(p[1]), lat: p[3], lon: p[4] }));
  const liste = [...bulunan.values()].filter(x => x.g === g)
    .filter(x => !elle.some(p => dist(p.lat, p.lon, x.c[0], x.c[1]) < 250 || p.n === norm(x.tr) || p.e === norm(x.en)))
    .sort((a, b) => b.sl - a.sl);
  const sec = [...liste.filter(x => x.kat === 'museum').slice(0, MAX_MUZE), ...liste.filter(x => x.kat === 'hist').slice(0, MAX_TARIHI)];
  // aynı adı taşıyan ikinci kaydı at
  const gorulen = new Set();
  const son = sec.filter(x => { const k = norm(x.tr); if (gorulen.has(k)) return false; gorulen.add(k); return true; });
  if (son.length) EXTRA[g.id] = son.map(x => [x.tr, x.en, x.kat, x.c[0], x.c[1], x.dtr, x.den, x.trw]);
  toplam += son.length;
}

const out = `/* Vikidata'dan otomatik üretilir (tools/zenginlestir.mjs). Elle düzenlemeyin.
   Son güncelleme: ${new Date().toISOString().slice(0, 10)} · ${toplam} yer
   Kaynak: Wikidata (CC0) */
window.EXTRA=${JSON.stringify(EXTRA).replace(/</g, '\\u003c').replace(/\],\[/g, '],\n[').replace(/\]\],"/g, ']],\n"')};
`;
fs.writeFileSync(path.join(ROOT, 'extra.js'), out);
const say = k => Object.values(EXTRA).flat().filter(x => x[2] === k).length;
console.log(`Toplam ${toplam} yer eklendi: ${say('museum')} müze, ${say('hist')} tarihi yer.`);
