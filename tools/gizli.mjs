// Gizli cennetler: Ekşi Sözlük'teki "pek bilinmeyen antik kentler", "türkiye'de gezilmesi gereken 1001 yer" gibi başlıklardan
// toplanan aday adları Vikiveri ve Vikipedi ile doğrular. Yalnızca şunları geçenler eklenir:
//   • Vikiveri'de koordinatı (P625) olan, ülkesi Türkiye (P17=Q43) olan bir öğe
//   • Türkçe ya da İngilizce Vikipedi maddesi var
//   • konumu, adayın verildiği ilin içinde (il rehberinin merkezine en fazla 260 km) ve
//     Vikiveri'deki idari bölge zincirinde o il geçiyor
//   • sitede zaten yok (aynı ad 2 km içinde)
// Çıktı: gizli.js (window.GIZLI) ve tools/gizli-rapor.md
// Kullanım: node tools/gizli.mjs
import fs from 'node:fs';
import vm from 'node:vm';

const UA = { 'user-agent': 'GezginHarita/1.0 (https://gezginharita.com; hidden-gems check)' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function J(u) { for (let t = 0; t < 4; t++) { const r = await fetch(u, { headers: UA }); if (r.ok) return r.json(); if (r.status === 429 || r.status >= 500) { await sleep(3000 * (t + 1)); continue } throw new Error(r.status + ' ' + u) } throw new Error('tekrar ' + u) }

// [aday adı, il, tür ipucu]  — kaynak: Ekşi Sözlük başlıkları (yazarların önerileri), doğrulama Vikiveri/Vikipedi
const ADAY = [
  ['Pinara', 'Muğla'], ['Oinoanda', 'Muğla'], ['Iasos', 'Muğla'],
  ['Kyzikos', 'Balıkesir'], ['Parion', 'Çanakkale'],
  ['Bathonea', 'İstanbul'],
  ['Limyra', 'Antalya'], ['Rhodiapolis', 'Antalya'], ['Kargı Han', 'Antalya'], ['Kırkgöz Han', 'Antalya'], ['Evdir Han', 'Antalya'],
  ['Alahan Manastırı', 'Mersin'], ['Uzuncaburç', 'Mersin'], ['Kanlıdivane', 'Mersin'], ['Yumuktepe', 'Mersin'], ['Anemurium', 'Mersin'],
  ['Olba', 'Mersin'], ['Ayatekla', 'Mersin'], ['Kelenderis', 'Mersin'], ['Korykos', 'Mersin'], ['Soli Pompeiopolis', 'Mersin'],
  ['Kastabala', 'Osmaniye'],
  ['Perperene', 'İzmir'], ['Kyme', 'İzmir'], ['Metropolis antik kenti', 'İzmir'], ['Hypaipa', 'İzmir'], ['Klaros', 'İzmir'], ['Klazomenai', 'İzmir'],
  ['Mastaura', 'Aydın'], ['Harpasa', 'Aydın'], ['Nysa antik kenti', 'Aydın'], ['Menderes Magnesiası', 'Aydın'], ['Eski Doğanbey', 'Aydın'],
  ['Aizanoi', 'Kütahya'], ['Laodikeia', 'Denizli'],
  ['Hadrianapolis', 'Karabük'],
  ['Anavarza', 'Adana'], ['Yılankale', 'Adana'], ['Varda Köprüsü', 'Adana'], ['Feke Kalesi', 'Adana'],
  ['Arsameia', 'Adıyaman'], ['Cendere Köprüsü', 'Adıyaman'],
  ['Şeytan Kalesi', 'Ardahan'],
  ['Eski Gümüşler Manastırı', 'Niğde'],
  ['Yılanlı Kilise', 'Aksaray'],
  ['Kral Kaya Mezarları', 'Amasya'],
  ['Sardes', 'Manisa'],
  ['Kayaköy', 'Muğla'],
  ['Gümüşler Manastırı', 'Niğde'], ['Metropolis', 'İzmir'], ['Kanytelis', 'Mersin'], ['Nysa', 'Aydın'], ['Magnesia ad Maeandrum', 'Aydın'],
  ['Doğanbey', 'Aydın'], ['Gerger Kalesi', 'Adıyaman'], ['Harşena Kalesi', 'Amasya'], ['Ortahisar Kalesi', 'Nevşehir'], ['Öküzlü', 'Mersin'],
  ['Pompeiopolis', 'Mersin'],
];

const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync('data.js', 'utf8'), ctx);
vm.runInNewContext(fs.readFileSync('extra.js', 'utf8'), ctx);
const GUIDES = ctx.window.GUIDES, EXTRA = ctx.window.EXTRA || {};
const fold = s => String(s || '').toLocaleLowerCase('tr').replace(/ı/g, 'i').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
const km = (a, b, c, d) => { const r = x => x * Math.PI / 180, R = 6371; return 2 * R * Math.asin(Math.sqrt(Math.sin(r(c - a) / 2) ** 2 + Math.cos(r(a)) * Math.cos(r(c)) * Math.sin(r(d - b) / 2) ** 2)) };
const ilAlias = { 'Muğla': ['Muğla'], 'İzmir': ['İzmir'], 'Denizli': ['Denizli'], 'Nevşehir': ['Nevşehir'], 'Karabük': ['Karabük'] };
const guideOf = il => GUIDES.find(g => fold(g.il) === fold(il)) || GUIDES.find(g => fold(g.n[0]) === fold(il));
const mevcut = [];
for (const g of GUIDES) for (const p of g.p.concat(EXTRA[g.id] || [])) mevcut.push({ g: g.id, ad: p[0], n: [fold(p[0]), fold(p[1])], lat: p[3], lon: p[4] });
const isaret = [];

async function entities(ids, props = 'claims|sitelinks|labels|descriptions') {
  const d = await J(`https://www.wikidata.org/w/api.php?action=wbgetentities&ids=${ids.join('|')}&props=${props}&languages=tr|en&format=json`);
  return d.entities || {};
}
const claim = (e, p) => (e.claims?.[p] || []).map(s => s.mainsnak?.datavalue?.value).filter(Boolean);
async function ilZinciri(e) { // P131 zincirini 5 adım yukarı çıkar, etiketleri döndür
  const out = []; let cur = e;
  for (let i = 0; i < 6; i++) {
    const up = claim(cur, 'P131').map(v => v.id)[0]; if (!up) break;
    const x = (await entities([up], 'claims|labels'))[up]; if (!x) break;
    out.push(x.labels?.tr?.value || x.labels?.en?.value || ''); cur = x;
  }
  return out;
}
async function ozet(lang, title) {
  try { const d = await J(`https://${lang}.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title.replace(/ /g, '_'))}`);
    let s = (d.extract || '').replace(/\s+/g, ' ').trim(); const m = /^(.{40,220}?[.!?])(\s|$)/.exec(s); s = m ? m[1] : s.slice(0, 200);
    return s } catch { return '' }
}

const kabul = [], red = [];
for (const [ad, il] of ADAY) {
  const g = guideOf(il);
  try {
    if (!g) throw new Error(`"${il}" rehberi yok`);
    const s = await J(`https://www.wikidata.org/w/api.php?action=wbsearchentities&search=${encodeURIComponent(ad)}&language=tr&uselang=tr&limit=7&format=json`);
    const ids = (s.search || []).map(x => x.id);
    if (!ids.length) throw new Error('Vikiveri’de bulunamadı');
    const E = await entities(ids);
    let sec = null, neden = 'uygun öğe yok';
    for (const id of ids) {
      const e = E[id]; if (!e) continue;
      const co = claim(e, 'P625')[0]; if (!co) { neden = 'koordinat yok'; continue }
      if (!claim(e, 'P17').some(v => v.id === 'Q43')) { neden = 'Türkiye’de değil'; continue }
      const wtr = e.sitelinks?.trwiki?.title, wen = e.sitelinks?.enwiki?.title;
      if (!wtr && !wen) { neden = 'Vikipedi maddesi yok'; continue }
      const d = km(g.c[0], g.c[1], co.latitude, co.longitude);
      if (d > 260) { neden = `ilden uzak (${Math.round(d)} km)`; continue }
      const zincir = await ilZinciri(e);
      if (!zincir.some(z => fold(z).includes(fold(il)))) { neden = `idari bölge eşleşmedi (${zincir.slice(0, 3).join(' > ')})`; continue }
      sec = { id, e, co, wtr, wen, zincir }; break;
    }
    if (!sec) throw new Error(neden);
    const { e, co } = sec;
    const trA = e.labels?.tr?.value || ad, enA = e.labels?.en?.value || trA;
    const var_ = mevcut.find(m => (m.n.includes(fold(trA)) || m.n.includes(fold(enA))) && km(m.lat, m.lon, co.latitude, co.longitude) < 2);
    if (var_) { if (!isaret.some(x => x[0] === var_.g && x[1] === var_.ad)) isaret.push([var_.g, var_.ad]); throw new Error(`sitede zaten var (${var_.ad}) – gizli cennet olarak işaretlendi`) }
    const p31 = claim(e, 'P31').map(v => v.id);
    const cat = p31.includes('Q33506') || p31.includes('Q207694') ? 'museum' : 'hist';
    const ntr = (sec.wtr ? await ozet('tr', sec.wtr) : '') || e.descriptions?.tr?.value || '';
    const nen = (sec.wen ? await ozet('en', sec.wen) : '') || e.descriptions?.en?.value || '';
    const ilce = sec.zincir[0] && fold(sec.zincir[0]) !== fold(il) ? `${sec.zincir[0]}, ${il}` : il;
    kabul.push({ g: g.id, row: [trA, enA, cat, +co.latitude.toFixed(5), +co.longitude.toFixed(5), ntr, nen, sec.wtr || '', sec.wen || '', '', '', sec.id], ilce, sl: Object.keys(e.sitelinks || {}).length });
    console.log(`✓ ${ad} → ${trA} (${sec.id}, ${ilce})`);
  } catch (err) { red.push([ad, il, err.message]); console.log(`✗ ${ad} (${il}): ${err.message}`) }
  await sleep(300);
}

const by = {};
for (const k of kabul) (by[k.g] ||= []).push(k.row);
fs.writeFileSync('gizli.js', `/* Gezgin – Gizli cennetler: Ekşi Sözlük yazarlarının önerdiği az bilinen yerler; Vikiveri ve Vikipedi ile doğrulandı (tools/gizli.mjs).
   Biçim extra.js ile aynı: [ad, İngilizce ad, tür, enlem, boylam, not, İngilizce not, trwiki, enwiki, -, -, Vikiveri] */
window.GIZLI=${JSON.stringify(by)};
/* sitede zaten olan ama aynı başlıklarda önerilen yerler: [rehber, ad] */
window.GIZLI_ISARET=${JSON.stringify(isaret)};
`);
fs.writeFileSync('tools/gizli-rapor.md', `# Gizli cennetler doğrulama raporu (${new Date().toISOString().slice(0, 10)})\n\n` +
  `## Eklenenler (${kabul.length})\n${kabul.map(k => `- ${k.row[0]} — ${k.ilce} — https://www.wikidata.org/wiki/${k.row[11]}`).join('\n')}\n\n` +
  `## Eklenmeyenler (${red.length})\n${red.map(r => `- ${r[0]} (${r[1]}): ${r[2]}`).join('\n')}\n`);
console.log(`\nEklenen: ${kabul.length}, işaretlenen: ${isaret.length}, eklenmeyen: ${red.length - isaret.length}`);
