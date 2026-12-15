// Toplu (Batch) mod resim üretimi: %50 ucuz, sonuç gecikmeli gelebilir.
// TANIM = tools/resim/<x>.json (img.mjs ile aynı biçim). TOPLU_AD verilirse yeni iş açmaz, o işin sonucunu alır.
import fs from 'node:fs';
const KEY = process.env.GEMINI_API_KEY;
if (!KEY) { console.error('GEMINI_API_KEY yok'); process.exit(1) }
const API = 'https://generativelanguage.googleapis.com/v1beta';
const H = { 'x-goog-api-key': KEY, 'content-type': 'application/json' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const mime = p => p.endsWith('.png') ? 'image/png' : 'image/jpeg';
const BEKLE_DK = +(process.env.BEKLE_DK || 50);
fs.mkdirSync('resim', { recursive: true });

let name = process.env.TOPLU_AD;
if (!name) {
  const spec = JSON.parse(fs.readFileSync(process.env.TANIM, 'utf8'));
  const model = process.env.MODEL || spec.model || 'gemini-3.1-flash-image';
  const refParts = (spec.refs || []).map(p => ({ inlineData: { mimeType: mime(p), data: fs.readFileSync(p).toString('base64') } }));
  const requests = spec.items.map(it => ({
    request: { contents: [{ role: 'user', parts: [...refParts, { text: it.prompt }] }],
      generationConfig: { responseModalities: ['IMAGE'], imageConfig: { aspectRatio: spec.aspect || '9:16' } } },
    metadata: { key: it.name } }));
  const body = JSON.stringify({ batch: { display_name: 'resim-' + Date.now(), input_config: { requests: { requests } } } });
  console.log('Model:', model, '| istek:', requests.length, '| boyut MB:', (body.length / 1e6).toFixed(1));
  if (body.length > 19e6) { console.log('Çok büyük, normal moda geçiliyor'); process.exit(3) }
  const r = await fetch(`${API}/models/${model}:batchGenerateContent`, { method: 'POST', headers: H, body });
  const j = await r.json();
  if (!r.ok) { console.log('✗ toplu iş açılamadı', r.status, JSON.stringify(j).slice(0, 500)); process.exit(3) }
  name = j.name; console.log('TOPLU_AD:', name);
  fs.writeFileSync('resim/TOPLU_AD.txt', name);
}
let j, t0 = Date.now();
while (true) {
  j = await (await fetch(`${API}/${name}`, { headers: H })).json();
  const st = j.metadata?.state || j.state;
  if (/SUCCEEDED|FAILED|CANCELLED|EXPIRED/.test(st || '') || j.done) { console.log('Durum:', st); break }
  if (Date.now() - t0 > BEKLE_DK * 60000) { console.log('Henüz bitmedi (', st, '). Sonra TOPLU_AD ile alınacak:', name); process.exit(2) }
  await sleep(30000);
}
const list = j.response?.inlinedResponses?.inlinedResponses || j.metadata?.output?.inlinedResponses?.inlinedResponses || [];
let ok = 0;
for (const x of list) {
  const key = x.metadata?.key || ('resim' + ok);
  const p = (x.response?.candidates?.[0]?.content?.parts || []).find(q => q.inlineData?.data);
  if (p) { fs.writeFileSync(`resim/${key}.png`, Buffer.from(p.inlineData.data, 'base64')); ok++; console.log('✓', key) }
  else console.log('✗', key, JSON.stringify(x.error || x.response || {}).slice(0, 200));
}
console.log(`Bitti: ${ok}/${list.length}`);
if (!ok) process.exit(1);
