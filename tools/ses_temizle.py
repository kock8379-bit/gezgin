"""Gemini TTS seslerinin sonundaki kısa 'tık' sesini keser.
Konuşma bittikten sonra kısa bir sessizlik ve ardından en fazla 0,4 sn'lik ani bir ses varsa onu atar, sona kısa bir sönme ekler.
Kullanım: python3 ses_temizle.py girdi.(wav|mp4) cikti.wav  → kesilen süreyi yazar"""
import subprocess, sys
import numpy as np

def temizle(src, dst, sr=24000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)
    w = sr // 100; n = len(a) // w
    db = 20 * np.log10(np.sqrt(((a[:n * w].reshape(n, w) / 32768) ** 2).mean(1)) + 1e-9)
    sessiz = db < -45
    # sondan geriye: ilk "uzun" sessizliği (>=120 ms) bul; ondan sonra kalan ses <=0.4 sn ise bu bir tık sesidir
    e = n
    while e > 0 and sessiz[e - 1]: e -= 1  # sondaki boşluğu atla
    kes, i = 0.0, e
    while i > 0:
        if sessiz[i - 1]:
            j = i
            while j > 0 and sessiz[j - 1]: j -= 1
            if i - j >= 12:
                kalan = (e - i) / 100
                if 0 < kalan <= 0.4 and j > 0:
                    cut = (j + 8) * w; kes = (len(a) - cut) / sr; a = a[:cut].copy()
                break
            i = j
        else: i -= 1
        if (e - i) > 60: break
    # baştaki tık: konuşmadan önce en fazla 0,12 sn'lik kısa bir ses ve ardından kısa bir boşluk varsa atılır
    b0 = 0
    while b0 < n and sessiz[b0]: b0 += 1
    b1 = b0
    while b1 < n and not sessiz[b1]: b1 += 1
    b2 = b1
    while b2 < n and sessiz[b2]: b2 += 1
    if b0 < n and b1 - b0 <= 12 and b2 - b1 >= 2 and b2 < n:
        a = a[max(0, b2 - 2) * w:].copy()
    else:
        a = a[max(0, b0 - 2) * w:].copy()
    # sondaki gürültü patlaması: konuşmanın en sonundaki kısa (≤0,36 sn), hışırtı gibi (yüksek frekanslı) parçalar kesilir.
    # Konuşma seslerinde 4 kHz üstü enerji oranı ~0,05-0,15; TTS'in bıraktığı bozuk sonlarda ~0,5.
    w2 = sr // 100
    for _ in range(3):
        m = len(a) // w2
        if m < 50: break
        db = 20 * np.log10(np.sqrt((a[:m * w2].reshape(m, w2) ** 2).mean(1)) / 32768 + 1e-9)
        e = m - 1
        while e > 0 and db[e] < -40: e -= 1
        b = e
        while b > 0 and db[b] > -40: b -= 1
        if not (0 < e - b <= 36) or b <= 0: break
        x = a[(b + 1) * w2:(e + 1) * w2]
        sp = np.abs(np.fft.rfft(x)); fq = np.fft.rfftfreq(len(x), 1 / sr)
        if sp.sum() <= 0 or sp[fq > 4000].sum() / sp.sum() < 0.35: break
        a = a[:(b + 1) * w2].copy(); kes += (len(x)) / sr
    g = min(len(a), int(0.015 * sr)); a[:g] *= np.linspace(0, 1, g)
    f = min(len(a), int(0.03 * sr)); a[len(a) - f:] *= np.linspace(1, 0, f)
    pad = np.zeros(int(0.4 * sr), np.float32)
    out = np.concatenate([a, pad]).clip(-32768, 32767).astype(np.int16).tobytes()
    # cızırtı önleme: kırpılmış (clip) tepeleri onar, sonra sesi -2 dB tepe sınırında yumuşakça sınırla
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-',
                    '-af', 'adeclip=threshold=10,alimiter=limit=0.7:attack=3:release=80:level=false', dst], input=out, check=True)
    return kes

if __name__ == '__main__':
    print(f'{temizle(sys.argv[1], sys.argv[2]):.2f}')
