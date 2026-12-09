# Gemini TTS bazen kaydın sonuna ~0.1-0.6 sn'lik yüksek sesli gürültü (cızırtı) ekler.
# Kullanım: python3 burst_check.py dosya.wav ... -> gürültü penceresi (yüksek enerji + düz spektrum) varsa zamanlarını yazar.
import sys, wave, numpy as np
def load(p):
    with wave.open(p) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a, sr
bad = 0
for p in sys.argv[1:]:
    a, sr = load(p); a = a / (np.abs(a).max() + 1e-9); W = int(0.04 * sr); hits = []
    for k in range(0, len(a) - W, W):
        w = a[k:k + W]; r = np.sqrt((w ** 2).mean())
        if r < 0.2: continue
        S = np.abs(np.fft.rfft(w * np.hanning(W))) + 1e-9
        flat = np.exp(np.log(S).mean()) / S.mean()
        if flat > 0.3: hits.append(round(k / sr, 2))
    print(("CIZIRTI " if hits else "temiz   ") + p.split("/")[-2] + "/" + p.split("/")[-1], hits[:6]); bad += bool(hits)
sys.exit(1 if bad else 0)
