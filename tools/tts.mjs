// Gezgin tanıtım videoları için seslendirme üretir (Gemini TTS).
// Girdi: tools/ses/<dosya>.txt — her bölüm "# <ad>" satırıyla başlar, altında okunacak metin.
// Çıktı: ses/<ad>.wav (24 kHz, mono, 16 bit). Anahtar yalnızca GEMINI_API_KEY ortam değişkeninden okunur.
import fs from 'node:fs';
const KEY = process.env.GEMINI_API_KEY, FILE = process.env.METIN, VOICE = process.env.SES || 'Kore';
if (!KEY) { console.error('GEMINI_API_KEY yok'); process.exit(1) }
const STYLE = {
  tr: 'Sakin, sıcak bir belgesel anlatıcısı gibi, Türkçe, acele etmeden oku:',
  en: 'Read this as a calm, warm documentary narrator, in unhurried, clear English:'
};
// İsteğe bağlı üslup: STIL (Türkçe) ve STIL_EN (İngilizce) ortam değişkenleri varsayılanın yerine geçer
if (process.env.STIL) STYLE.tr = process.env.STIL;
if (process.env.STIL_EN) STYLE.en = process.env.STIL_EN;
const API = 'https://generativelanguage.googleapis.com/v1beta';
const H = { 'x-goog-api-key': KEY, 'content-type': 'application/json' };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function models() {
  if (process.env.MODEL) return [process.env.MODEL];
  const r = await fetch(`${API}/models?pageSize=200`, { headers: H });
  if (!r.ok) throw new Error(`model listesi alınamadı: ${r.status} ${(await r.text()).slice(0, 300)}`);
  const all = ((await r.json()).models || []).map(m => m.name.replace('models/', '')).filter(n => /tts/i.test(n));
  // tam sürüm > önizleme, flash > lite > pro; en yeni sürüm önce
  const ver = n => parseFloat((n.match(/gemini-([\d.]+)/) || [])[1] || 0);
  const pen = n => (/preview/.test(n) ? 1 : 0) + (/lite/.test(n) ? 2 : 0) + (/pro/.test(n) ? 3 : 0);
  all.sort((a, b) => ver(b) - ver(a) || pen(a) - pen(b));
  console.log('TTS modelleri:', all.join(', '));
  return all;
}

function wav(pcm, rate = 24000) {
  const h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVE', 8); h.write('fmt ', 12);
  h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(rate, 24);
  h.writeUInt32LE(rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
  return Buffer.concat([h, pcm]);
}

// Yeni TTS modelleri bazen ham PCM yerine hazır WAV döndürüyor (başta 44 baytlık başlık = "tık" sesi)
// ve sona ~0,16 sn'lik cızırtı ekliyor. Başlığı atıp yalnız veri bölümünü al, sondaki cızırtıyı kes.
function temizPcm(b) {
  if (b.length > 44 && b.toString('ascii', 0, 4) === 'RIFF') {
    let o = 12;
    while (o + 8 <= b.length) {
      const id = b.toString('ascii', o, o + 4), n = b.readUInt32LE(o + 4);
      if (id === 'data') { b = b.subarray(o + 8, Math.min(b.length, o + 8 + n)); break }
      o += 8 + n + (n & 1);
    }
  }
  // sondan geriye: son 0,6 sn içinde, en az 10 ms sessizlikten sonra gelen ve 0,3 sn'den kısa yüksek sesli parça varsa kes
  const s = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~1)));
  const h = 240, nf = Math.floor(s.length / h), rms = [];
  for (let k = 0; k < nf; k++) { let t = 0; for (let i = k * h; i < (k + 1) * h; i++) t += (s[i] / 32768) ** 2; rms.push(Math.sqrt(t / h)) }
  let e = nf - 1; while (e > 0 && rms[e] < 0.01) e--;
  let k = e; while (k > 0 && rms[k] >= 0.012 && e - k < 30) k--;
  if (e - k < 30 && e - k > 3 && Math.max(...rms.slice(k + 1, e + 1)) > 0.35) {
    const cut = (k + 1) * h; console.log(`  sondaki cızırtı kesildi (${((s.length - cut) / 24000).toFixed(2)} sn)`);
    return Buffer.from(s.slice(0, cut).buffer);
  }
  return Buffer.from(s.buffer);
}

async function say(model, text, lang) {
  // Yeni modeller üslubu speech_metadata ile alır (metne yazılırsa okunur); eskiler için yedek biçimler.
  const st = STYLE[lang].replace(/:$/, '');
  const bodies = [
    { contents: [{ role: 'user', parts: [{ text, speech_metadata: { style: st } }] }],
      generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { voice: VOICE } } } },
    { contents: [{ role: 'user', parts: [{ text, speech_metadata: { style: st } }] }],
      generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: VOICE } } } } },
    { systemInstruction: { parts: [{ text: st + '. Read only the user text aloud, word for word.' }] }, contents: [{ parts: [{ text }] }],
      generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: VOICE } } } } }
  ];
  let last = '';
  for (const body of bodies) {
    for (let t = 0; t < 4; t++) {
      let r;
      try { r = await fetch(`${API}/models/${model}:generateContent`, { method: 'POST', headers: H, body: JSON.stringify(body), signal: AbortSignal.timeout(240000) }) }
      catch (e) { last = 'zaman aşımı/bağlantı: ' + e.message; console.log('  ' + last); continue }
      if (r.status === 429 || r.status >= 500) {
        const body = await r.text().catch(() => ''); last = `${r.status} ${body.slice(0, 200)}`;
        // günlük kota bittiyse beklemek boşuna: hemen dur (gece görevi kalan yerleri ertesi geceye bırakır)
        if (r.status === 429 && /per.?day|PerDay|daily/i.test(body)) { console.log(`  ${model}: GÜNLÜK KOTA DOLDU, sıradaki modele geçiliyor`); const e = new Error('günlük kota'); e.kota = true; throw e }
        console.log(`  ${r.status}, bekleniyor… ${body.slice(0, 160).replace(/\s+/g, ' ')}`); await sleep(20000 * (t + 1)); continue }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) { last = `${r.status} ${JSON.stringify(j).slice(0, 300)}`; console.log('  biçim reddedildi:', last.slice(0, 160)); break }
      const p = (j.candidates?.[0]?.content?.parts || []).find(x => x.inlineData?.data);
      if (p) return temizPcm(Buffer.from(p.inlineData.data, 'base64'));
      last = 'ses dönmedi: ' + JSON.stringify(j).slice(0, 300); break;
    }
  }
  throw new Error(last);
}

// Dosyanın başındaki "!stil: …" satırı Türkçe üslubu bu dosya için değiştirir (ör. maskot Kadir'in çocuk sesi)
let _metin = fs.readFileSync(FILE, 'utf8');
const _stil = _metin.match(/^!stil:\s*(.+)$/m);
if (_stil) { STYLE.tr = _stil[1].trim(); _metin = _metin.replace(/^!stil:.*$/m, ''); console.log('Üslup:', STYLE.tr) }
const parts = _metin.split(/^# +/m).map(s => s.trim()).filter(Boolean)
  .map(s => { const [ad, ...rest] = s.split('\n'); return { ad: ad.trim(), text: rest.join('\n').trim() } });
fs.mkdirSync('ses', { recursive: true });
const list = await models();
if (!list.length) throw new Error('Bu anahtarla TTS modeli bulunamadı');
let ok = 0, bad = [];
const dolu = new Set();
console.log(`${parts.length} bölüm seslendirilecek`);
for (const { ad, text } of parts) {
  // önbellek: aynı metin daha önce seslendirildiyse tekrar istek atma (günlük kotayı korur)
  const key = `${VOICE}|${STYLE[/-en$/.test(ad) ? 'en' : 'tr']}|${text}`;
  try { if (fs.readFileSync(`ses/${ad}.key`, 'utf8') === key && fs.existsSync(`ses/${ad}.wav`)) { console.log(`= ${ad} (önbellekten)`); ok++; continue } } catch {}
  const lang = /-en$/.test(ad) ? 'en' : 'tr';
  let done = false;
  for (const m of list.filter(x => !dolu.has(x))) {
    try { const pcm = await say(m, text, lang); fs.writeFileSync(`ses/${ad}.wav`, wav(pcm)); fs.writeFileSync(`ses/${ad}.key`, key); console.log(`✓ ${ad} (${m}, ${(pcm.length / 48000).toFixed(1)} sn)`); done = true; ok++; break }
    catch (e) { console.log(`  ${ad} / ${m}: ${e.message}`); if (e.kota) { dolu.add(m) } }
  }
  if (!done) { bad.push(ad); if (dolu.size >= list.length) { console.log('Tüm modellerin günlük kotası doldu'); process.exit(3) } }
  await sleep(4000);
}
console.log(`Bitti: ${ok} ses üretildi${bad.length ? `, üretilemeyen: ${bad.join(', ')}` : ''}`);
if (!ok) process.exit(1);
