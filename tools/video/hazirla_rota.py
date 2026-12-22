"""Rota videosu için çalışma klasörünü hazırlar (sandbox'ta çalışır).
Kullanım: python3 tools/video/hazirla_rota.py <rota-id> <indirilen-veri-klasörü> [çalışma-klasörü]
 - rota/kaynak/<id>.json'dan durakları okur
 - yaya yolunu routing.openstreetmap.de'den alır → rota.json ([boylam, enlem] listesi)
 - OSM karolarını (tile.openstreetmap.org, nazik hızda) birleştirir → harita.png + harita.txt (z tx0 ty0)
 - veri klasöründen <id>-1.jpg… fotoğrafları img/1.jpg… olarak kopyalar, derinlik haritası (_d.png) üretir
 - bina-<id>.json → bina.json
 - video.json taslağı yazar (yazıları sen doldur; bkz. tools/video/README.md)"""
import json, math, os, shutil, sys, time, urllib.request
import cv2, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = {'User-Agent': 'gezginharita.com video (kock8379-bit@users.noreply.github.com)'}
rid, veri = sys.argv[1], sys.argv[2]
D = sys.argv[3] if len(sys.argv) > 3 else f'/home/claude/v/{rid}'
os.makedirs(D + '/img', exist_ok=True); os.makedirs(D + '/ses', exist_ok=True)
S = json.load(open(f'{KOK}/rota/kaynak/{rid}.json', encoding='utf-8')); DU = S['duraklar']
# yaya yolu
k = ';'.join(f"{p['lon']},{p['lat']}" for p in DU)
j = json.load(urllib.request.urlopen(urllib.request.Request(f'https://routing.openstreetmap.de/routed-foot/route/v1/driving/{k}?overview=full&geometries=geojson', headers=UA), timeout=60))
R = j['routes'][0]['geometry']['coordinates']; json.dump(R, open(D + '/rota.json', 'w'))
print('rota', round(j['routes'][0]['distance']), 'm')
# karolar
la = [p[1] for p in R] + [p['lat'] for p in DU]; lo = [p[0] for p in R] + [p['lon'] for p in DU]
pay = 0.0035
s, n_, w, e = min(la) - pay, max(la) + pay, min(lo) - pay * 1.3, max(lo) + pay * 1.3
def t(lat, lon, z):
    n = 2 ** z; return ((lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
for z in (18, 17, 16):
    x0, y0 = t(n_, w, z); x1, y1 = t(s, e, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    if (tx1 - tx0 + 1) <= 14 and (ty1 - ty0 + 1) <= 14: break
print('karo', z, tx1 - tx0 + 1, 'x', ty1 - ty0 + 1)
HM = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
os.makedirs(D + '/karo', exist_ok=True)
for ty in range(ty0, ty1 + 1):
    for tx in range(tx0, tx1 + 1):
        f = f'{D}/karo/{z}_{tx}_{ty}.png'
        if not os.path.exists(f):
            open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://tile.openstreetmap.org/{z}/{tx}/{ty}.png', headers=UA), timeout=60).read()); time.sleep(.25)
        HM[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = cv2.imread(f)
cv2.imwrite(D + '/harita.png', HM); open(D + '/harita.txt', 'w').write(f'{z} {tx0} {ty0}')
# binalar
if os.path.exists(f'{veri}/bina-{rid}.json'): shutil.copy(f'{veri}/bina-{rid}.json', D + '/bina.json')
else: print('UYARI: bina verisi yok, 3B binalar çizilmez'); json.dump({'elements': []}, open(D + '/bina.json', 'w'))
# fotoğraflar + derinlik
M = '/home/claude/midas.onnx'
if not os.path.exists(M):
    urllib.request.urlretrieve('https://github.com/isl-org/MiDaS/releases/download/v2_1/model-small.onnx', M)
net = cv2.dnn.readNet(M); kredi = []
for i in range(len(DU)):
    src = f'{veri}/{rid}-{i+1}.jpg'
    if not os.path.exists(src): print('UYARI: foto yok', src); continue
    im = cv2.imread(src); h, w_ = im.shape[:2]; sc = min(1, 2200 / max(h, w_)); im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{D}/img/{i+1}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92]); h, w_ = im.shape[:2]
    x = cv2.resize(im, (256, 256))[:, :, ::-1].astype(np.float32) / 255.; x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    net.setInput(x.transpose(2, 0, 1)[None].astype(np.float32)); d = cv2.resize(net.forward()[0], (w_, h), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6); cv2.imwrite(f'{D}/img/{i+1}_d.png', (d * 255).astype(np.uint8))
    b = json.load(open(src.replace('.jpg', '.json'))); kredi.append(f"{b['yazar']} ({b['lisans']})")
V = {'id': rid, 'ust': S['ust'], 'baslik_html': S['kisa'], 'alt': '', 'son_k': 'KAYDET · GÖNDER', 'son_h': 'Kiminle<br>yürüyeceksin?',
     'son_s': f'Harita ve yol tarifi: gezginharita.com/rota/{rid}', 'end_l': 'Rotayı haritada aç,<br>adım adım yürü',
     'kredi': 'Fotoğraflar: ' + ', '.join(kredi) + ' / Wikimedia Commons · Harita ve rota © OpenStreetMap katkıcıları',
     'duraklar': [{'ad': p['ad'], 'yer': '', 'alt': '', 'lat': p['lat'], 'lon': p['lon'], 'foto': f'img/{i+1}.jpg', 'cx': .5, 'cy': .5} for i, p in enumerate(DU)],
     'ozel': {}, 'ses': [f'ses/{i}.wav' for i in range(len(DU) + 2)], 'stil': 'foto', 'gen': [20, -40, 950, 55, 188], 'az': [200 + 15 * (i % 3) for i in range(len(DU))]}
if not os.path.exists(D + '/video.json'): json.dump(V, open(D + '/video.json', 'w'), ensure_ascii=False, indent=1)
print('hazır:', D)
