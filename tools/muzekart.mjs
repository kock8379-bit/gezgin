// Gezgin – Müzekart / giriş bilgisi üretici.
// Girdi: tools/muzekart-liste.tsv (Bakanlık tarifesi) + tools/muzekart-esle.tsv (elle kontrol edilmiş eşleşmeler)
// Çıktı: muzekart.js  →  window.MUZEKART = {y:{"rehber|Türkçe ad":[durum, avro]}, ...}
// Çalıştırma: node tools/muzekart.mjs
import fs from 'node:fs';
import vm from 'node:vm';

const kok = new URL('..', import.meta.url).pathname;
const oku = f => fs.readFileSync(kok + f, 'utf8');
const satir = f => oku(f).split('\n').filter(l => l.trim() && !l.startsWith('#')).map(l => l.split('|'));

// Gezgin'in yerlerini yükle (data.js + extra.js + gizli.js)
const ctx = { window: {} }; vm.createContext(ctx);
for (const f of ['data.js', 'extra.js', 'gizli.js']) if (fs.existsSync(kok + f)) vm.runInContext(oku(f), ctx);
const G = ctx.window.GUIDES, EX = ctx.window.EXTRA || {}, GZ = ctx.window.GIZLI || {};
const var_ = new Set();
for (const g of G) for (const p of [...g.p, ...(EX[g.id] || []), ...(GZ[g.id] || [])]) var_.add(g.id + '|' + p[0]);

const liste = new Map();
for (const [il, ad, d, e] of satir('tools/muzekart-liste.tsv')) {
  if (liste.has(ad)) throw new Error('Listede iki kez: ' + ad);
  liste.set(ad, [d.trim(), e && e.trim() ? +e : null, il]);
}

const y = {}; const hata = [];
for (const [gid, gad, lad] of satir('tools/muzekart-esle.tsv')) {
  const k = gid + '|' + gad;
  if (!var_.has(k)) { hata.push('Gezgin\'de yok: ' + k); continue; }
  const l = liste.get(lad); if (!l) { hata.push('Listede yok: ' + lad); continue; }
  if (y[k]) { hata.push('İki kez eşlendi: ' + k); continue; }
  y[k] = [l[0], l[1]];
}
if (hata.length) { console.error(hata.join('\n')); process.exit(1); }

const n = Object.keys(y).length, nK = Object.values(y).filter(v => v[0] === 'K').length;
fs.writeFileSync(kok + 'muzekart.js',
`/* tools/muzekart.mjs ile üretilir. Elle düzenlemeyin.
   Kaynak: Kültür ve Turizm Bakanlığı müze ve ören yeri tarifesi (1 Nisan 2027'den geçerli ücretler), okundu 9 Aralık 2026.
   Durum: K = MüzeKart ile girilir, U = T.C. vatandaşlarına ücretsiz, başka metin = aynen. Sayı = yabancı ziyaretçi ücreti (€).
   ${n} yer, ${nK} tanesi Müzekart ile. */
window.MUZEKART={kaynak:'Kültür ve Turizm Bakanlığı · 2027 tarifesi',y:${JSON.stringify(y)}};
`);
console.log(`muzekart.js yazıldı: ${n} yer (${nK} Müzekart, ${Object.values(y).filter(v => v[0] === 'U').length} ücretsiz)`);
