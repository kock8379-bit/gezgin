"""Maskot Kadir'i hazır bir dikey videonun sağ altına anlatıcı olarak ekler.

1) Veri:   python3 tools/video/kadir_ekle.py veri <video.mp4> [--rota <klasör> | --bolum 0.4,7.9,…] [--harita-kare SN|yok]
   Rota videolarında --rota /home/claude/v/<id> ver: bölüm başları rota3d'nin zamanlamasından kesin hesaplanır.
   → tools/3d/kadir_rota.json (ağız hareketi, bölüm başları, harita anı) ve tools/3d/kadir_harita.jpg yazar.
   --bolum verilmezse konuşma başları sesten bulunur (≥0,8 sn sessizlikten sonra başlayan konuşma).
   Kadir ilk bölümde yürüyerek gelip el sallar, sonraki her bölümde zıplayıp fotoğrafı gösterir,
   son bölümde (harita varsa) haritayı açıp tutar. --harita-kare: haritanın alınacağı an (varsayılan: sondan 4 sn
   önce; rota videolarında bu rota haritasıdır). Harita olmayan videolarda (zaman/özellik) --harita-kare yok.
2) Çizim:  commit + push, sonra
   gh api -X POST repos/kock8379-bit/gezgin/actions/workflows/render3d.yml/dispatches -f ref=main \
       -f "inputs[sahne]=tools/3d/kadir_anlatici.py" -f "inputs[ornek]=10"
   (~30–45 dk; 7 parça). Bitince: gh run download <id> -R kock8379-bit/gezgin → kare-*/ altında PNG'ler.
   Aynı anda tek render3d çalıştır; kadir_rota.json her video için yeniden yazılır.
3) Bindir:  python3 tools/video/kadir_ekle.py bindir <video.mp4> <kare_kökü> <çıktı.mp4>
   (kare_kökü altındaki tüm PNG'leri bulur; kare sayısı videoyla aynı olmalı.)
Sonra README'deki kalite kontrolleri (kalite.py, dinle.py, kare tablosu) zorunlu.
"""
import glob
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


def veri(video, bolum=None, harita_kare=None):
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
        # çok sık başlangıçları birleştir (en az 2,5 sn ara)
        b2 = []
        for t in bolum:
            if not b2 or t - b2[-1] >= 2.5:
                b2.append(t)
        bolum = b2 or [0.4]
    d = {'fps': FPS, 'w': W, 'h': H, 'agiz': [round(float(v), 3) for v in agiz], 'bolum': bolum,
         'harita': 'tools/3d/kadir_harita.jpg'}
    if harita_kare != 'yok':
        t = float(harita_kare) if harita_kare else max(0, n / FPS - 4)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', '-vf',
                        'crop=1080:777:0:560,scale=640:460', os.path.join(KOK, 'tools/3d/kadir_harita.jpg')], check=True)
        d['harita_t'] = round(bolum[-1] - 0.3, 2)
    else:
        d['harita_t'] = 1e9
    json.dump(d, open(os.path.join(KOK, 'tools/3d/kadir_rota.json'), 'w'))
    print(f'kare {n}, bölüm başları {bolum}, harita {d["harita_t"]}')


def bindir(video, kare_koku, cikti):
    kareler = sorted(glob.glob(os.path.join(kare_koku, '**', '*.png'), recursive=True), key=os.path.basename)
    n = int(round(sure(video) * FPS))
    if abs(len(kareler) - n) > 1:
        sys.exit(f'Kare sayısı tutmuyor: {len(kareler)} PNG, video {n} kare')
    tmp = tempfile.mkdtemp()
    for k, p in enumerate(kareler, 1):
        os.symlink(os.path.abspath(p), os.path.join(tmp, f'{k:04d}.png'))
    ara = cikti + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'),
                    '-filter_complex', f'[1:v]scale={W}:{H},format=rgba[k];[0:v][k]overlay={X}:{Y}:format=auto,format=yuv420p[v]',
                    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                    '-af', 'alimiter=limit=0.8:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', ara], check=True)
    os.replace(ara, cikti)
    shutil.rmtree(tmp)
    print('tamam', cikti)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'veri':
        bol = har = None
        if '--bolum' in a:
            bol = [float(v) for v in a[a.index('--bolum') + 1].split(',')]
        if '--rota' in a:
            bol = rota_bolum(a[a.index('--rota') + 1])
        if '--harita-kare' in a:
            har = a[a.index('--harita-kare') + 1]
        veri(a[1], bol, har)
    elif a and a[0] == 'bindir':
        bindir(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
