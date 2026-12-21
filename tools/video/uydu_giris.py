"""Uydudan şehre yakınlaşan giriş (Google Earth tarzı), 1080x1920, 30 fps.
Kullanım: python3 tools/video/uydu_giris.py <lat> <lon> <çıktı.mp4> [--sure 5.5] [--z0 5.2] [--z1 15.6] [--ad "ESKİŞEHİR"]
Görüntü: Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) — künyeye ekle:
  "Uydu: Sentinel-2 cloudless 2016 by EOX (CC BY 4.0, içerir: Copernicus Sentinel verisi)"
Karolar /home/claude/uydu-karo altında önbelleğe alınır.
"""
import argparse, math, os, subprocess, urllib.request, time
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('lat', type=float); ap.add_argument('lon', type=float); ap.add_argument('out')
ap.add_argument('--sure', type=float, default=5.5); ap.add_argument('--z0', type=float, default=5.2); ap.add_argument('--z1', type=float, default=15.6)
ap.add_argument('--ad', default='')
a = ap.parse_args()
W, H, FPS = 1080, 1920, 30
ONB = '/home/claude/uydu-karo'; os.makedirs(ONB, exist_ok=True)
MAXZ = 15
URL = 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'

def dunya(lat, lon, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
_bel = {}
def karo(z, x, y):
    k = (z, x, y)
    if k in _bel: return _bel[k]
    f = f'{ONB}/{z}_{x}_{y}.jpg'
    if not os.path.exists(f):
        for i in range(4):
            try:
                r = urllib.request.urlopen(urllib.request.Request(URL.format(z=z, x=x, y=y), headers={'User-Agent': 'gezginharita.com video'}), timeout=30).read()
                open(f, 'wb').write(r); break
            except Exception as e:
                time.sleep(2 + i * 3)
        else:
            _bel[k] = np.zeros((256, 256, 3), np.uint8); return _bel[k]
    im = cv2.imread(f); _bel[k] = im if im is not None else np.zeros((256, 256, 3), np.uint8)
    return _bel[k]
def gorus(lat, lon, Z):
    """Z (kesirli) yakınlıkta 1080x1920 görüntü: bir üst tamsayı seviyeden alıp küçült."""
    L = min(MAXZ, math.ceil(Z)); s = 2 ** (Z - L)          # L seviyesindeki piksel -> çıktı pikseli ölçeği (<=1 ya da MAXZ'de >1)
    cx, cy = dunya(lat, lon, L)
    w, h = W / s, H / s
    x0, y0 = cx - w / 2, cy - h / 2
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + w) // 256), int((y0 + h) // 256)
    n = 2 ** L
    mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if 0 <= ty < n: mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = karo(L, tx % n, ty)
    M = np.float32([[s, 0, -(x0 - tx0 * 256) * s], [0, s, -(y0 - ty0 * 256) * s]])
    return cv2.warpAffine(mos, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

N = int(a.sure * FPS)
# yumuşak hızlanma/yavaşlama; yakınlık logaritmik değiştiği için sabit "uçuş" hissi verir
def e(t): return t * t * (3 - 2 * t)
# renk: uydu görüntüsü biraz canlı ve sıcak
lut = np.clip((np.arange(256) / 255.0) ** 0.85 * 255 * 1.05, 0, 255).astype(np.uint8)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', a.out + '.tmp.mp4'], stdin=subprocess.PIPE)
for i in range(N):
    t = i / (N - 1); Z = a.z0 + (a.z1 - a.z0) * e(t)
    im = gorus(a.lat, a.lon, Z)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); hsv[:, :, 1] = cv2.LUT(hsv[:, :, 1], np.clip(np.arange(256) * 1.25, 0, 255).astype(np.uint8)); im = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    im = cv2.LUT(im, lut)
    # hedef iğnesi: nabız gibi atan halka + nokta
    p = (0.5 + 0.5 * math.sin(i / FPS * 2 * math.pi * 1.2))
    r = int(22 + 26 * p)
    ov = im.copy(); cv2.circle(ov, (W // 2, H // 2), r, (60, 70, 230), -1, cv2.LINE_AA); im = cv2.addWeighted(ov, 0.25 * (1 - p) + 0.1, im, 1 - (0.25 * (1 - p) + 0.1), 0)
    cv2.circle(im, (W // 2, H // 2), 16, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (W // 2, H // 2), 11, (50, 60, 225), -1, cv2.LINE_AA)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
os.replace(a.out + '.tmp.mp4', a.out); print('uydu girişi', a.out, N, 'kare')
