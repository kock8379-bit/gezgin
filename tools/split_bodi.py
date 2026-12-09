"""Uzun bir TTS kaydını satırlara (sahnelere) böler — Whisper kelime zamanlarıyla metne hizalayarak.
Kullanım: python3 split_bodi.py ses.wav metin.txt cikti_klasoru onek [ilk_satir_no] [dil]
metin.txt: her satır bir sahne (boş satırlar yok sayılır). Çıktı: <onek>_<NN>.wav + <onek>_hizalama_<NN>.json
Kesim noktası: satırın son kelimesinin bitişi ile sonraki satırın ilk kelimesinin başı arasındaki
en sessiz 10 ms'lik pencere. Eşleşme oranı düşük satırlar '!!' ile işaretlenir."""
import subprocess, sys, os, json, re, difflib
import numpy as np

SR = 24000
_model = None

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)

def norm(w):
    w = w.lower().replace('â', 'a').replace('î', 'i').replace('û', 'u').replace('i̇', 'i')
    return re.sub(r"[^\wçğıöşü]", '', w)

def transcribe(wav, lang):
    global _model
    from faster_whisper import WhisperModel
    if _model is None: _model = WhisperModel(os.environ.get('WHISPER', 'small'), device='cpu', compute_type='int8')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    audio16 = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = _model.transcribe(audio16, language=lang, word_timestamps=True, beam_size=1, vad_filter=False)
    return [(w.start, w.end, w.word) for s in segs for w in s.words]

def quietest(a, s, e):
    """s..e (sn) arasındaki en sessiz noktanın zamanı"""
    i0, i1 = int(s * SR), int(e * SR)
    if i1 - i0 < 480: return (s + e) / 2
    w = 240; seg = a[i0:i1]; n = len(seg) // w
    en = (seg[:n * w].reshape(n, w) ** 2).mean(1)
    # eşit sessizlikte ortaya yakın olanı seç
    k = np.argmin(en + np.abs(np.arange(n) - n / 2) * 1e-3)
    return s + (k + 0.5) * w / SR

def split(wav, txt, outdir, prefix, start_no=1, lang='tr'):
    lines = [l.strip() for l in open(txt, encoding='utf8') if l.strip()]
    a = load(wav); dur = len(a) / SR
    words = transcribe(wav, lang)
    tw = [norm(w[2]) for w in words]
    sw, owner = [], []
    for li, l in enumerate(lines):
        for w in l.split():
            if norm(w): sw.append(norm(w)); owner.append(li)
    sm = difflib.SequenceMatcher(None, sw, tw, autojunk=False)
    m = {}
    for b in sm.get_matching_blocks():
        for k in range(b.size): m[b.a + k] = b.b + k
    # her satır için eşleşen ilk/son transkript kelimesi
    first, last, hit = {}, {}, {}
    for si, li in enumerate(owner):
        hit.setdefault(li, [0, 0]); hit[li][1] += 1
        if si in m:
            hit[li][0] += 1; ti = m[si]
            first.setdefault(li, ti); last[li] = ti
    cuts = []
    for li in range(len(lines) - 1):
        e = words[last[li]][1] if li in last else None
        s = words[first[li + 1]][0] if li + 1 in first else None
        if e is None or s is None:
            cuts.append(None); continue
        if s < e: s, e = e, s
        cuts.append(quietest(a, e, s))
    os.makedirs(outdir, exist_ok=True)
    t0 = max(0, words[0][0] - 0.15) if words else 0
    bounds = [t0] + cuts + [min(dur, words[-1][1] + 0.4)]
    rep = []
    for i, l in enumerate(lines):
        s, e = bounds[i], bounds[i + 1]
        r = {'no': start_no + i, 'metin': l[:60], 'eslesme': round(hit[i][0] / max(1, hit[i][1]), 2)}
        if s is None or e is None:
            r.update(bas=None, sure=None, uyari=True); rep.append(r); continue
        seg = a[int(s * SR):int(e * SR)]
        fn = f'{outdir}/{prefix}_{start_no + i:02d}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', fn],
                       input=seg.astype(np.int16).tobytes(), check=True)
        r.update(bas=round(s, 2), sure=round(e - s, 2), uyari=r['eslesme'] < 0.6)
        rep.append(r)
    return rep

if __name__ == '__main__':
    wav, txt, outdir, prefix = sys.argv[1:5]
    st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    lang = sys.argv[6] if len(sys.argv) > 6 else 'tr'
    rep = split(wav, txt, outdir, prefix, st, lang)
    for r in rep:
        print(f"{r['no']:02d} {r['bas']}s {r['sure']}s eşleşme={r['eslesme']} {'!!' if r['uyari'] else ''} {r['metin']}")
    json.dump(rep, open(f'{outdir}/{prefix}_hizalama_{st:02d}.json', 'w'), ensure_ascii=False, indent=1)
