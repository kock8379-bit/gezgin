"""Harita girişi için veri: yükseklik (AWS Terrain Tiles) + OpenStreetMap (arazi kullanımı, yollar, binalar).
Kullanım: LAT=.. LON=.. python harita_veri.py <klasor>
"""
import io, json, math, os, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
LAT, LON = float(os.environ['LAT']), float(os.environ['LON'])
Z, T = 12, 6


def tile_xy(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n


fx, fy = tile_xy(LAT, LON, Z); x0, y0 = int(fx) - T // 2, int(fy) - T // 2
big = np.zeros((T * 256, T * 256), np.float32)
for j in range(T):
    for i in range(T):
        u = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x0 + i}/{y0 + j}.png'
        for k in range(4):
            try:
                im = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())).convert('RGB')).astype(np.float32); break
            except Exception:
                if k == 3: raise
                time.sleep(2)
        big[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
np.save(f'{out}/hm.npy', big)
json.dump({'lat': LAT, 'lon': LON, 'z': Z, 't': T, 'fx': fx, 'fy': fy, 'x0': x0, 'y0': y0}, open(f'{out}/meta.json', 'w'))


def bb(km):
    dl = km / 111.0; dn = km / (111.0 * math.cos(math.radians(LAT)))
    return f'{LAT - dl},{LON - dn},{LAT + dl},{LON + dn}'


B8, B3 = bb(8), bb(3)
PARCA = [
 f'way["landuse"]({B8}); relation["landuse"]({B8}); way["natural"~"^(wood|water|wetland|scrub|grassland|heath|bare_rock|beach|sand)$"]({B8}); relation["natural"~"^(wood|water|wetland)$"]({B8}); way["leisure"~"^(park|garden|golf_course)$"]({B8});',
 f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|pedestrian|service|track)$"]({B8}); way["waterway"~"^(river|canal|stream)$"]({B8});',
 f'way["building"]({B3}); way["historic"]({B3}); way["tourism"="attraction"]({B3});',
]
EPS = ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter')
els = []
for parca in PARCA:
    q = f'[out:json][timeout:90];({parca});out geom;'
    got = None
    for deneme in range(6):
        ep = EPS[deneme % len(EPS)]
        try:
            req = urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'gezginharita.com 3D harita'})
            got = json.load(urllib.request.urlopen(req, timeout=120)); break
        except Exception as e:
            print('overpass', ep, e); time.sleep(10 + 10 * deneme)
    if got is None:
        sys.exit('OSM verisi alınamadı')
    els += got.get('elements', [])
# sadece gerekli alanları sakla
keep = []
for e in els:
    tg = e.get('tags', {})
    if e['type'] == 'way' and e.get('geometry'):
        keep.append({'t': tg, 'g': [[p['lat'], p['lon']] for p in e['geometry']]})
    elif e['type'] == 'relation':
        for m in e.get('members', []):
            if m.get('role') == 'outer' and m.get('geometry'):
                keep.append({'t': tg, 'g': [[p['lat'], p['lon']] for p in m['geometry']]})
json.dump(keep, open(f'{out}/osm.json', 'w'))
print('osm öğe:', len(keep), 'bina:', sum(1 for k in keep if 'building' in k['t']))
if not keep: sys.exit('OSM boş')
