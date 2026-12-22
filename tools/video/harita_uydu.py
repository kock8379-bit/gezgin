"""Rota videosunun zeminini UYDU görüntüsü yapar (Sentinel-2 cloudless 2016, EOX, CC BY 4.0).
Kullanım: python3 tools/video/harita_uydu.py <çalışma-klasörü>
 - harita.txt'deki (z tx0 ty0) ızgarayla aynı boyutta harita.png yazar (yedek: harita_osm.png yoksa oluşturur).
 - harita.uydu dosyası bırakır: rota3d.py renk oynamaz, 3B kutu binaları/ağaçları çizmez (uydu zaten çatıları gösterir).
 - Künyeye "Uydu: Sentinel-2 cloudless 2016 by EOX (CC BY 4.0)" eklenmeli.
"""
import os, sys, math, shutil, time, urllib.request
import cv2, numpy as np

D = sys.argv[1]
z, tx0, ty0 = map(int, open(D + '/harita.txt').read().split())
if not os.path.exists(D + '/harita_osm.png'): shutil.copy(D + '/harita.png', D + '/harita_osm.png')
H, W = cv2.imread(D + '/harita_osm.png').shape[:2]
ONB = '/home/claude/uydu-karo'; os.makedirs(ONB, exist_ok=True)
L = 15                                   # Sentinel-2 cloudless en yüksek seviye
URL = 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'
def karo(x, y):
    f = f'{ONB}/{L}_{x}_{y}.jpg'
    if not os.path.exists(f):
        for i in range(4):
            try:
                open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(URL.format(z=L, x=x, y=y), headers={'User-Agent': 'gezginharita.com video'}), timeout=30).read()); break
            except Exception: time.sleep(2 + 3 * i)
    im = cv2.imread(f); return im if im is not None else np.zeros((256, 256, 3), np.uint8)
k = 2 ** (z - L)                         # hedef ızgaranın bir pikseli = L seviyesinde 1/k piksel
x0, y0 = tx0 * 256 / k, ty0 * 256 / k    # L seviyesindeki dünya pikseli
x1, y1 = x0 + W / k, y0 + H / k
a, b, c, d = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
mos = np.zeros(((d - b + 1) * 256, (c - a + 1) * 256, 3), np.uint8)
for ty in range(b, d + 1):
    for tx in range(a, c + 1):
        mos[(ty - b) * 256:(ty - b + 1) * 256, (tx - a) * 256:(tx - a + 1) * 256] = karo(tx, ty)
M = np.float32([[k, 0, -(x0 - a * 256) * k], [0, k, -(y0 - b * 256) * k]])
im = cv2.warpAffine(mos, M, (W, H), flags=cv2.INTER_LANCZOS4)
# canlandır: hafif keskinlik, doygunluk ve sıcak ton
bl = cv2.GaussianBlur(im, (0, 0), 3); im = cv2.addWeighted(im, 1.5, bl, -0.5, 0)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.3; hsv[..., 2] = np.clip(hsv[..., 2] * 1.08 + 6, 0, 255)
im = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite(D + '/harita.png', im); open(D + '/harita.uydu', 'w').write('1'); open(D + '/harita.ozel', 'w').write('1')
print('uydu zemini', W, 'x', H, 'karo', (c - a + 1) * (d - b + 1))
