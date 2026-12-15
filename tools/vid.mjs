// Veo ile resimden video: TANIM = tools/resim/<x>.json  {"model"?, "aspect","sure","items":[{"name","image","prompt"}]}
import fs from 'node:fs';
const KEY = process.env.GEMINI_API_KEY;
if (!KEY) { console.error('GEMINI_API_KEY yok'); process.exit(1) }
const API = 'https://generativelanguage.googleapis.com/v1beta';
const H = { 'x-goog-api-key': KEY, 'content-type': 'application/json' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
let all = [], tok = '';
do { const j0 = await (await fetch(`${API}/models?pageSize=1000${tok ? '&pageToken=' + tok : ''}`, { headers: H })).json(); all.push(...(j0.models || [])); tok = j0.nextPageToken || ''; } while (tok);
console.log('Tüm modeller:', all.map(m => m.name.replace('models/', '') + '[' + (m.supportedGenerationMethods || []).join('/') + ']').join(', '));
const ms = all.filter(m => /veo|video/i.test(m.name)).map(m => m.name.replace('models/', ''));
console.log('Veo modelleri:', ms.join(', '));
const spec = JSON.parse(fs.readFileSync(process.env.TANIM, 'utf8'));
const model = process.env.MODEL || spec.model || ms.find(n => /3\.1.*lite/.test(n)) || ms.find(n => /lite/.test(n)) || ms.find(n => /fast/.test(n)) || ms[0];
console.log('Model:', model);
fs.mkdirSync('video', { recursive: true });
for (const it of spec.items) {
  try {
    const img = fs.readFileSync(it.image).toString('base64');
    const body = { instances: [{ prompt: it.prompt, image: { bytesBase64Encoded: img, mimeType: it.image.endsWith('.png') ? 'image/png' : 'image/jpeg' } }],
      parameters: { aspectRatio: spec.aspect || '9:16', durationSeconds: spec.sure || 6, ...(spec.resolution ? { resolution: spec.resolution } : {}) } };
    let r = await fetch(`${API}/models/${model}:predictLongRunning`, { method: 'POST', headers: H, body: JSON.stringify(body) });
    let j = await r.json();
    if (!r.ok) throw new Error(`${r.status} ${JSON.stringify(j).slice(0, 400)}`);
    const op = j.name; console.log('işlem:', op);
    for (let t = 0; t < 90; t++) {
      await sleep(10000);
      j = await (await fetch(`${API}/${op}`, { headers: H })).json();
      if (j.done) break;
    }
    if (!j.done) throw new Error('zaman aşımı');
    if (j.error) throw new Error(JSON.stringify(j.error).slice(0, 400));
    const s = j.response?.generateVideoResponse?.generatedSamples?.[0]?.video?.uri;
    if (!s) throw new Error('video dönmedi: ' + JSON.stringify(j).slice(0, 400));
    const v = await fetch(s, { headers: { 'x-goog-api-key': KEY }, redirect: 'follow' });
    fs.writeFileSync(`video/${it.name}.mp4`, Buffer.from(await v.arrayBuffer()));
    console.log('✓', it.name);
  } catch (e) { console.log('✗', it.name, e.message) }
}
