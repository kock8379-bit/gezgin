// YouTube videoları: her gece kotanın izin verdiği kadar yer için YouTube'da arar, sonuçları yt/<rehber>.json'a yazar.
// Site videoları buradan okur; kullanıcılar YouTube kotası harcamaz.
// Ücretsiz kota günde 10.000 birim; bir arama 100 birim → gecede ~95 yer. Önce en bilinen yerler işlenir.
// Gerekli: YOUTUBE_API_KEY ortam değişkeni (GitHub'da Secrets). Kullanım: node tools/youtube.mjs
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const KEY = process.env.YOUTUBE_API_KEY;
const MAX = +(process.env.YT_MAX || 95);          // bu çalıştırmada en fazla arama
const TEKRAR_GUN = 180;                            // video bulunamayan yer bu kadar gün sonra yeniden aranır
if (!KEY) { console.log('YOUTUBE_API_KEY yok; atlanıyor.'); process.exit(0); }

// ---- veriler
const ctx = { window: {} };
for (const f of ['data.js', 'extra.js', 'world.js']) if (fs.existsSync(path.join(ROOT, f))) vm.runInNewContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), ctx);
const W = ctx.window;
for (const g of W.GUIDES) { g.nCur = g.p.length; if (W.EXTRA?.[g.id]) g.p.push(...W.EXTRA[g.id]); }
const WP = {};
for (const w of W.WORLD || []) {
  const f = path.join(ROOT, 'world', w.iso.toLowerCase() + '.js');
  if (!fs.existsSync(f)) continue;
  const c = { window: {} }; c.window = c; vm.runInNewContext(fs.readFileSync(f, 'utf8'), c);
  WP[w.id] = c.WP?.[w.id] || [];
}

// ---- öncelik sırası: [rehber, anahtar, arama, adlar, bağlam]
const S = [];
const ekle = (gid, key, q, adlar, bag) => S.push({ gid, key, q, adlar: adlar.filter(Boolean), bag: bag.filter(Boolean) });
const tr = W.GUIDES.map(g => ({ g, kur: g.p.slice(0, g.nCur), ek: g.p.slice(g.nCur) }));
const dunya = (W.WORLD || []).map(w => ({ w, p: WP[w.id] || [] }));
const trYer = (g, p) => ekle(g.id, p[0], `${p[0]} ${g.il || g.n[0]}`, [p[0], p[1], p[7]], [g.il, g.n[0], g.n[1], 'Türkiye', 'Turkey', 'İstanbul']);
const wYer = (w, p) => ekle(w.id, p[11], `${p[1]} ${w.n[1]}`, [p[0], p[1], p[8]], [w.n[0], w.n[1]]);
// 1) Türkiye'nin elle seçilmiş yerleri ve her ülkenin ilk 3 yeri (vitrinler)
for (const { g, kur } of tr) kur.forEach(p => trYer(g, p));
for (const { w, p } of dunya) p.slice(0, 3).forEach(x => wYer(w, x));
// 2) her ülkenin ilk 20 yeri
for (const { w, p } of dunya) p.slice(3, 20).forEach(x => wYer(w, x));
// 3) Türkiye'nin Vikidata'dan eklenen yerleri
for (const { g, ek } of tr) ek.forEach(p => trYer(g, p));
// 4) dünyanın geri kalanı
for (const { w, p } of dunya) p.slice(20).forEach(x => wYer(w, x));

// ---- kayıtlı sonuçlar
const DIR = path.join(ROOT, 'yt');
fs.mkdirSync(DIR, { recursive: true });
const shard = {};
const oku = gid => shard[gid] ??= (() => { try { return JSON.parse(fs.readFileSync(path.join(DIR, gid + '.json'), 'utf8')); } catch { return {}; } })();
const bugun = new Date().toISOString().slice(0, 10);
const gun = d => (Date.now() - Date.parse(d)) / 864e5;
const yapilacak = S.filter(x => { const e = oku(x.gid)[x.key]; return !e || (!e.v.length && gun(e.d) > TEKRAR_GUN); });
console.log(`Toplam yer: ${S.length}, videosu aranmamış: ${yapilacak.length}, bu gece en fazla: ${MAX}`);

// ---- YouTube
const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/ı/g, 'i').replace(/[^\p{L}\p{N}]/gu, '');
const ent = s => String(s || '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const sure = iso => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(iso || ''); return m ? (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0) : 0; };
async function yt(yol, p) {
  const u = `https://www.googleapis.com/youtube/v3/${yol}?` + new URLSearchParams({ ...p, key: KEY });
  const r = await fetch(u); const d = await r.json();
  if (!r.ok) { const e = new Error(d.error?.message || r.status); e.kota = /quota/i.test(JSON.stringify(d.error || '')); throw e; }
  return d;
}
let aranan = 0, bulunan = 0;
for (const x of yapilacak) {
  if (aranan >= MAX) break;
  try {
    aranan++;
    const s = await yt('search', { part: 'snippet', q: x.q, type: 'video', videoEmbeddable: 'true', safeSearch: 'strict', maxResults: '10' });
    const adlar = x.adlar.map(norm).filter(n => n.length >= 4), bag = x.bag.map(norm).filter(n => n.length >= 4);
    // başlığında ya da açıklamasında yerin adı geçenler
    let aday = (s.items || []).map(it => ({ id: it.id.videoId, t: ent(it.snippet.title), c: ent(it.snippet.channelTitle), ac: ent(it.snippet.description) }))
      .filter(v => v.id && adlar.some(n => norm(v.t).includes(n) || norm(v.ac).includes(n)));
    // başlığında yerin adı geçenler öne
    aday.sort((a, b) => adlar.some(n => norm(b.t).includes(n)) - adlar.some(n => norm(a.t).includes(n)));
    let v = [];
    if (aday.length) {
      // süre ve gömülebilirlik (1 birim): 45 sn – 40 dk, gömülebilir, herkese açık
      const d = await yt('videos', { part: 'contentDetails,status', id: aday.map(a => a.id).join(',') });
      const ok = new Map((d.items || []).filter(i => i.status?.embeddable && i.status?.privacyStatus === 'public' && !i.contentDetails?.contentRating?.ytRating)
        .map(i => [i.id, sure(i.contentDetails?.duration)]));
      v = aday.filter(a => ok.has(a.id) && ok.get(a.id) >= 45 && ok.get(a.id) <= 2400).slice(0, 3).map(a => [a.id, a.t.slice(0, 120), a.c.slice(0, 60), ok.get(a.id)]);
    }
    oku(x.gid)[x.key] = { v, d: bugun };
    if (v.length) bulunan++;
  } catch (e) {
    if (e.kota) { console.log('Günlük kota doldu, duruluyor.'); aranan--; break; }
    if (/API key|API_KEY|forbidden|has not been used|disabled/i.test(e.message)) { console.log('YouTube anahtarı geçersiz ya da YouTube Data API açık değil: ' + String(e.message).slice(0, 160)); process.exitCode = 1; break; }
    console.log(`  ${x.q}: hata ${String(e.message).slice(0, 100)}`);
  }
}
for (const [gid, o] of Object.entries(shard)) if (Object.keys(o).length) fs.writeFileSync(path.join(DIR, gid + '.json'), JSON.stringify(o));
const top = S.filter(x => oku(x.gid)[x.key]).length;
console.log(`Bu gece aranan: ${aranan}, video bulunan: ${bulunan}. Toplam işlenen yer: ${top}/${S.length}`);
