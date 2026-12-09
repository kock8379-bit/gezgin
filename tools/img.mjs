// YouTube hikâye kareleri için resim üretir (Gemini görüntü modelleri).
// Girdi: tools/resim/<ad>.json = { "aspect": "9:16", "refs": ["tools/resim/ref/x.png"], "items": [{ "name": "k01", "prompt": "..." }] }
// Çıktı: resim/<name>.png. Anahtar yalnızca GEMINI_API_KEY ortam değişkeninden okunur, hiçbir yere yazılmaz.
import fs from 'node:fs';
const KEY = process.env.GEMINI_API_KEY;
if (!KEY) { console.error('GEMINI_API_KEY yok'); process.exit(1) }
const API = 'https://generativelanguage.googleapis.com/v1beta';
const H = { 'x-goog-api-key': KEY, 'content-type': 'application/json' };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function models() {
  const r = await fetch(`${API}/models?pageSize=300`, { headers: H });
  if (!r.ok) throw new Error(`model listesi: ${r.status}`);
  const ms = (await r.json()).models || [];
  const img = ms.filter(m => /image/i.test(m.name) && (m.supportedGenerationMethods || []).includes('generateContent')).map(m => m.name.replace('models/', ''));
  const ver = n => parseFloat((n.match(/gemini-([\d.]+)/) || [])[1] || 0);
  const pen = n => (/preview/.test(n) ? 1 : 0) + (/pro/.test(n) ? 2 : 0);
  img.sort((a, b) => ver(b) - ver(a) || pen(a) - pen(b));
  console.log('Resim modelleri:', img.join(', '));
  return img;
}
const mime = p => p.endsWith('.png') ? 'image/png' : 'image/jpeg';

async function gen(model, prompt, refs, aspect) {
  const parts = refs.map(p => ({ inlineData: { mimeType: mime(p), data: fs.readFileSync(p).toString('base64') } }));
  parts.push({ text: prompt });
  const bodies = [
    { contents: [{ role: 'user', parts }], generationConfig: { responseModalities: ['IMAGE'], imageConfig: { aspectRatio: aspect } } },
    { contents: [{ role: 'user', parts }], generationConfig: { responseModalities: ['TEXT', 'IMAGE'], imageConfig: { aspectRatio: aspect } } },
    { contents: [{ role: 'user', parts }], generationConfig: { responseModalities: ['TEXT', 'IMAGE'] } }
  ];
  let last = '';
  for (const body of bodies) {
    for (let t = 0; t < 4; t++) {
      let r;
      try { r = await fetch(`${API}/models/${model}:generateContent`, { method: 'POST', headers: H, body: JSON.stringify(body), signal: AbortSignal.timeout(240000) }) }
      catch (e) { last = 'bağlantı: ' + e.message; continue }
      if (r.status === 429 || r.status >= 500) { last = `${r.status}`; console.log(`  ${r.status}, bekleniyor…`); await sleep(15000 * (t + 1)); continue }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) { last = `${r.status} ${JSON.stringify(j).slice(0, 300)}`; console.log('  reddedildi:', last.slice(0, 200)); break }
      const p = (j.candidates?.[0]?.content?.parts || []).find(x => x.inlineData?.data);
      if (p) return Buffer.from(p.inlineData.data, 'base64');
      last = 'resim dönmedi: ' + JSON.stringify(j).slice(0, 300); console.log('  ' + last.slice(0, 200)); break;
    }
  }
  throw new Error(last);
}

const list = await models();
if (process.env.KONTROL) process.exit(0);
const spec = JSON.parse(fs.readFileSync(process.env.TANIM, 'utf8'));
const model = process.env.MODEL || spec.model || list[0];
console.log('Model:', model);
fs.mkdirSync('resim', { recursive: true });
let ok = 0;
for (const it of spec.items) {
  try {
    const buf = await gen(model, it.prompt, spec.refs || [], spec.aspect || '9:16');
    fs.writeFileSync(`resim/${it.name}.png`, buf); ok++; console.log('✓', it.name);
  } catch (e) { console.log('✗', it.name, e.message.slice(0, 200)) }
}
console.log(`Bitti: ${ok}/${spec.items.length}`);
if (!ok) process.exit(1);
