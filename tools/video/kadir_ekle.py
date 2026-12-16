"""Maskot Kadir'i hazır bir dikey videonun sağ altına anlatıcı olarak ekler — render BEKLEMEDEN.

Kadir'in hareketleri bir kez çizilip "kütüphane" olarak GitHub sürümüne (release `kadir-kutuphane-v1`) kondu
(tools/3d/kadir_kutuphane.py). Bu betik kütüphaneyi indirir, videonun sesine göre kareleri seçip bindirir:
  python3 tools/video/kadir_ekle.py <video.mp4> <çıktı.mp4> [--rota /home/claude/v/<id> | --bolum 0.4,7.9,…] [--haritasiz]
- Ağız: videonun konuşma sesinden (ağız 3 durum).
- Kadir başta yürüyerek gelip el sallar; her yeni bölümde (rota videosunda her durakta) zıplayıp fotoğrafı gösterir;
  son bölümde haritayı açıp tutar (--haritasiz: harita yok, konuşmaya devam eder; zaman/özellik videoları için).
- Rota videolarında --rota ver: bölüm başları rota3d'nin zamanlamasından kesin hesaplanır.
  Diğerlerinde ≥0,8 sn sessizlikten sonra başlayan konuşmalar bölüm sayılır (ya da --bolum ile ver).
Sonra README'deki kalite kontrolleri (kalite.py, dinle.py, kare tablosu) zorunlu.
"""
import glob
import math
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS = 30
W, H = 512, 640          # Kadir katmanı (videoda sağ alt)
X, Y = 588, 1062         # 1080×1920 içinde sol üst köşe; ayaklar ~1700'de, en alttaki lisans yazısı açık kalır


def sure(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def ses_oku(p, sr=16000):
    # konuşma bandı (müzik ve uğultu azalır)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-af',
                        'highpass=f=300,lowpass=f=3400', '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768, sr


def rota_bolum(klasor):
    """rota3d.py ile aynı zamanlama: her anlatım bölümünün sesinin başladığı an."""
    import wave
    sesler = sorted(glob.glob(os.path.join(klasor, 'ses', '*.wav')), key=lambda p: int(os.path.basename(p)[:-4]))
    SD = []
    for p in sesler:
        w = wave.open(p)
        SD.append(w.getnframes() / w.getframerate())
    N = len(SD) - 2
    OF = [0.4] + [0.9] * N + [0.5]
    LN = [max(3.4, OF[0] + SD[0] + .5)] + [max(4.6, OF[i] + SD[i] + .55) for i in range(1, N + 1)] + \
         [max(5.2, OF[N + 1] + SD[N + 1] + 1.2)]
    B = np.concatenate([[0], np.cumsum(LN)])
    return [round(float(B[i] + OF[i]), 2) for i in range(N + 2)]


KUTUPHANE = os.environ.get('KADIR_KUTUPHANE', '/home/claude/kadir-kutuphane')
SURUM = 'kadir-kutuphane-v1'


def kutuphane():
    if os.path.exists(os.path.join(KUTUPHANE, 'bos_0_000.png')):
        return KUTUPHANE
    os.makedirs(KUTUPHANE, exist_ok=True)
    js = json.loads(subprocess.run(['gh', 'api', f'repos/kock8379-bit/gezgin/releases/tags/{SURUM}'],
                                   capture_output=True, text=True, check=True).stdout)
    aid = next(x['id'] for x in js['assets'] if x['name'].endswith('.zip'))
    tok = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
    z = os.path.join(KUTUPHANE, 'k.zip')
    subprocess.run(['curl', '-sL', '-H', f'Authorization: Bearer {tok}', '-H', 'Accept: application/octet-stream',
                    f'https://api.github.com/repos/kock8379-bit/gezgin/releases/assets/{aid}', '-o', z], check=True)
    subprocess.run(['unzip', '-q', '-o', '-j', z, '-d', KUTUPHANE], check=True)
    os.remove(z)
    return KUTUPHANE


def agiz_ve_bolum(video, bolum=None):
    n = int(round(sure(video) * FPS))
    x, sr = ses_oku(video)
    h = sr // FPS
    e = np.array([np.sqrt(np.mean(x[k * h:(k + 1) * h] ** 2)) if k * h < len(x) else 0 for k in range(n)])
    ref = np.percentile(e[e > 1e-4], 95) if (e > 1e-4).any() else 1
    e = e / ref
    taban = np.percentile(e, 20)          # müzik zemini
    agiz = np.clip((e - taban - 0.12) / 0.8, 0, 1)
    agiz = np.convolve(agiz, [0.25, 0.5, 0.25], 'same')
    if not bolum:
        konus = agiz > 0.12
        bolum, sessiz = [], 99
        for k, v in enumerate(konus):
            if v and sessiz >= int(0.8 * FPS):
                bolum.append(round(k / FPS, 2))
            sessiz = 0 if v else sessiz + 1
        b2 = []
        for t in bolum:
            if not b2 or t - b2[-1] >= 2.5:
                b2.append(t)
        bolum = b2 or [0.4]
    return n, agiz, bolum


def plan(n, bolum, haritali=True):
    """Her kare için (klip, klip içi kare). 2 sn'lik (60 kare) yuvalar."""
    Y = 60
    yuva = {}
    yuva[0] = 'gir'; yuva[1] = 'gir'
    son_yuva = (n - 1) // Y
    ht = bolum[-1] - 0.3 if haritali and len(bolum) > 1 else None
    hy = None
    if ht is not None:
        hy = max(2, math.ceil((ht * FPS - 15) / Y))
        if hy > son_yuva:
            hy = None
    for b in bolum[1:]:
        if ht is not None and b >= ht - 0.2:
            continue
        y = max(2, math.ceil((b * FPS - 15) / Y))
        while y in yuva:
            y += 1
        if (hy is None or y < hy) and y <= son_yuva:
            yuva[y] = 'zipla'
    bos_say = 0
    for y in range(2, son_yuva + 1):
        if hy is not None and y >= hy:
            yuva[y] = 'harita_ac' if y == hy else 'harita'
        elif y not in yuva:
            yuva[y] = 'bos_kirp' if bos_say % 2 else 'bos'
            bos_say += 1
    out = []
    for k in range(n):
        y = k // Y
        klip = yuva[y]
        i = k % Y + (Y if (klip == 'gir' and y == 1) else 0)
        out.append((klip, i))
    return out


def ekle(video, cikti, bolum=None, haritali=True):
    kt = kutuphane()
    n, agiz, bolum = agiz_ve_bolum(video, bolum)
    P = plan(n, bolum, haritali)
    tmp = tempfile.mkdtemp()
    for k, (klip, i) in enumerate(P):
        a = agiz[k]
        d = 0 if a < 0.15 else (1 if a < 0.5 else 2)
        os.symlink(os.path.join(kt, f'{klip}_{d}_{i:03d}.png'), os.path.join(tmp, f'{k:05d}.png'))
    ara = cikti + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'),
                    '-filter_complex', f'[1:v]scale={W}:{H},format=rgba[k];[0:v][k]overlay={X}:{Y}:format=auto,format=yuv420p[v]',
                    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                    '-af', 'alimiter=limit=0.8:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', ara], check=True)
    os.replace(ara, cikti)
    shutil.rmtree(tmp)
    print(f'tamam {cikti}  (bölüm başları {bolum})')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    bol = None
    if '--bolum' in a:
        bol = [float(v) for v in a[a.index('--bolum') + 1].split(',')]
    if '--rota' in a:
        bol = rota_bolum(a[a.index('--rota') + 1])
    ekle(a[0], a[1], bol, '--haritasiz' not in a)
