// Video kaynakları: bir yerin Wikimedia Commons'taki en iyi fotoğraflarını yazar ve lisans bilgisiyle indirir.
// Gezgin'in kendi tanıtım videoları (Shorts) bu fotoğraflardan hazırlanır; jeneriğe fotoğrafçılar yazılır.
// Kullanım: node tools/video-kaynak.mjs <kısa-ad> "<Commons kategorisi>"   ör. ayasofya "Hagia Sophia"
// Çıktı: video/kaynak/<kısa-ad>/NN.jpg ve meta.json
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [slug, kat] = process.argv.slice(2);
if (!/^[a-z0-9-]+$/.test(slug || '') || !kat) { console.error('Kullanım: node tools/video-kaynak.mjs <kisa-ad> "<Commons kategorisi>"'); process.exit(1); }
const UA = 'GezginRehber/1.0 (https://gezginharita.com/; promo videos)';
const MAX = 24, GEN = 2160;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const temiz = h => String(h || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

async function api(p) {
  const u = 'https://commons.wikimedia.org/w/api.php?' + new URLSearchParams({ format: 'json', ...p });
  for (let k = 0; k < 4; k++) {
    const r = await fetch(u, { headers: { 'User-Agent': UA } });
    if (r.ok) return r.json();
    await sleep(4000 * (k + 1));
  }
  throw new Error('Commons yanıt vermedi');
}
const BILGI = { prop: 'imageinfo', iiprop: 'url|size|extmetadata|mime', iiurlwidth: String(GEN), iiextmetadatafilter: 'Artist|LicenseShortName|LicenseUrl|ObjectName|ImageDescription|NonFree' };

// Önce kalite seçilmiş fotoğraflar, sonra kategorinin tamamında büyük fotoğraflar
const adaylar = new Map();
// "ara:<ad>" verilirse kategori yerine Commons'ta adla arar (kategorisi bilinmeyen yerler için; seçimi sonra Gemini süzer)
const ARA = kat.startsWith('ara:') ? kat.slice(4).trim() : '';
const SORGU = ARA ? [`"${ARA}" filetype:bitmap assessment:quality`, `"${ARA}" filetype:bitmap`, `${ARA} filetype:bitmap`]
  : [`incategory:"Quality_images_of_${kat.replace(/ /g, '_')}"`, `incategory:"Featured_pictures_of_${kat.replace(/ /g, '_')}"`,
     `incategory:"${kat.replace(/ /g, '_')}" filetype:bitmap`,
     // alt kategoriler en sona: geniş kategorilerde (ör. "Troy") mitoloji tabloları gibi alakasız görseller gelebiliyor
     `deepcat:"${kat}" filetype:bitmap assessment:quality`, `deepcat:"${kat}" filetype:bitmap`];
for (const q of SORGU) {
  if (adaylar.size >= MAX * 2) break;
  try {
    const d = await api({ action: 'query', generator: 'search', gsrnamespace: '6', gsrlimit: '50', gsrsearch: q, ...BILGI });
    for (const p of Object.values(d.query?.pages || {})) {
      const i = p.imageinfo?.[0], m = i?.extmetadata || {};
      if (!i || !/jpeg/.test(i.mime) || i.width < 1600 || i.height < 1000) continue;
      if (String(m.NonFree?.value).toLowerCase() === 'true' || !m.LicenseShortName?.value) continue;
      if (!adaylar.has(p.title)) adaylar.set(p.title, { baslik: p.title, w: i.width, h: i.height, url: i.thumburl || i.url, sayfa: i.descriptionurl,
        yazar: temiz(m.Artist?.value).slice(0, 80), lisans: temiz(m.LicenseShortName?.value), lisansUrl: m.LicenseUrl?.value || '',
        ad: temiz(m.ObjectName?.value), aciklama: temiz(m.ImageDescription?.value).slice(0, 200), kaynak: q });
    }
    console.log(`${q}: toplam aday ${adaylar.size}`);
  } catch (e) { console.log(`${q}: ${e.message}`); }
  await sleep(1500);
}
const DIR = process.env.KAYNAK_DIR ? path.join(process.env.KAYNAK_DIR, slug) : path.join(ROOT, 'video', 'kaynak', slug);
fs.rmSync(DIR, { recursive: true, force: true }); fs.mkdirSync(DIR, { recursive: true });
const liste = [...adaylar.values()].slice(0, MAX), meta = [];
for (const [k, a] of liste.entries()) {
  const ad = String(k + 1).padStart(2, '0') + '.jpg';
  try {
    const r = await fetch(a.url, { headers: { 'User-Agent': UA } });
    if (!r.ok) throw new Error(r.status);
    fs.writeFileSync(path.join(DIR, ad), Buffer.from(await r.arrayBuffer()));
    meta.push({ dosya: ad, ...a });
  } catch (e) { console.log(`${a.baslik}: indirilemedi (${e.message})`); }
  await sleep(700);
}
fs.writeFileSync(path.join(DIR, 'meta.json'), JSON.stringify(meta, null, 1));
console.log(`${slug}: ${meta.length} fotoğraf indirildi → video/kaynak/${slug}`);
if (!meta.length) process.exit(1);
