"""Rota videoları için KENDİ çizdiğimiz çizgi film tarzı harita (OSM karo görüntüsü yerine).
Kullanım: python3 tools/video/harita_ciz.py <çalışma-klasörü> [zemin.json]
 - Klasörde harita.txt (z tx0 ty0) ve harita.png (OSM karoları) olmalı; hazirla_rota.py hazırlar.
 - zemin.json: video_veri.py'nin indirdiği zemin-<ad>.json (yollar, su, yeşil, meydan). Yoksa klasördeki zemin.json.
 - Deniz/göl sınırını karo görüntüsünden (yalnızca su rengi) maske olarak alır; yazıları ve geri kalan her şeyi atar.
 - Çıktı: harita.png (bizim harita), harita_osm.png (eski karo yedeği), harita.ozel (rota3d.py renk düzeltmesini atlasın diye).
"""
import json, math, os, sys, shutil
import cv2, numpy as np, cairo

D = sys.argv[1]
ZJ = sys.argv[2] if len(sys.argv) > 2 else D + '/zemin.json'
z, tx0, ty0 = map(int, open(D + '/harita.txt').read().split())
if not os.path.exists(D + '/harita_osm.png'): shutil.copy(D + '/harita.png', D + '/harita_osm.png')
OSM = cv2.imread(D + '/harita_osm.png'); H, W = OSM.shape[:2]
n2 = 2 ** z
def px(lat, lon):
    x = (lon + 180) / 360 * n2; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n2
    return ((x - tx0) * 256, (y - ty0) * 256)
mpp = 156543.03 * math.cos(math.radians(41)) / n2          # piksel başına metre (yaklaşık)
def m(x): return x / mpp                                     # metre -> piksel

def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
C = dict(kara=rgb('f4ead6'), yerlesim=rgb('efe2cb'), park=rgb('a9d18e'), park_k=rgb('86b86c'), orman=rgb('8cc47a'),
         su=rgb('6fb8dc'), su_k=rgb('a6d6ee'), kum=rgb('f6e3a8'), meydan=rgb('ece1cf'), meydan_k=rgb('d9c9b0'),
         ibadet=rgb('f0dccf'), otopark=rgb('e6ddd0'), yol_k=rgb('cdb79a'), yol=rgb('fffaf0'), ana=rgb('ffd98a'), ana_k=rgb('d9a55a'),
         yaya=rgb('fbf3e4'), ray=rgb('9a8f86'), bina=rgb('e2cdb4'), bina_k=rgb('c9ae90'))

# ---------- veri ----------
els = json.load(open(ZJ))['elements'] if os.path.exists(ZJ) else []
try: bina = json.load(open(D + '/bina.json'))['elements']
except Exception: bina = []
def halkalar(e):
    """way -> [nokta listesi]; relation -> dış/iç halkalar (parçaları uç uca ekler)"""
    if e['type'] == 'way':
        g = e.get('geometry') or []
        return [[px(p['lat'], p['lon']) for p in g if p]] if len(g) > 2 else []
    parca = [[px(p['lat'], p['lon']) for p in (mb.get('geometry') or []) if p] for mb in e.get('members', []) if mb.get('type') == 'way']
    parca = [p for p in parca if len(p) > 1]; out = []
    while parca:
        r = parca.pop(0)
        for _ in range(500):
            if np.hypot(r[0][0] - r[-1][0], r[0][1] - r[-1][1]) < .5 or not parca: break
            for i, p in enumerate(parca):
                if np.hypot(p[0][0] - r[-1][0], p[0][1] - r[-1][1]) < .5: r += p[1:]; parca.pop(i); break
                if np.hypot(p[-1][0] - r[-1][0], p[-1][1] - r[-1][1]) < .5: r += p[::-1][1:]; parca.pop(i); break
            else: break
        if len(r) > 2: out.append(r)
    return out
def alan(t):
    if t.get('natural') in ('water',) or t.get('waterway') in ('riverbank', 'dock') or t.get('landuse') in ('basin', 'reservoir'): return 'su'
    if t.get('natural') in ('beach', 'sand'): return 'kum'
    if t.get('landuse') in ('forest',) or t.get('natural') in ('wood', 'scrub'): return 'orman'
    if t.get('leisure') in ('park', 'garden', 'playground', 'pitch', 'golf_course', 'nature_reserve') or \
       t.get('landuse') in ('grass', 'meadow', 'recreation_ground', 'village_green', 'orchard', 'cemetery', 'allotments', 'vineyard'): return 'park'
    if t.get('place') == 'square' or (t.get('highway') in ('pedestrian', 'footway') and t.get('area') == 'yes'): return 'meydan'
    if t.get('amenity') == 'place_of_worship': return 'ibadet'
    if t.get('amenity') == 'parking': return 'otopark'
    if t.get('landuse') in ('residential', 'commercial', 'retail', 'religious', 'education'): return 'yerlesim'
    return None
SIRA = ['yerlesim', 'otopark', 'kum', 'orman', 'park', 'ibadet', 'meydan', 'su']
alanlar = {k: [] for k in SIRA}
yollar = []; raylar = []
for e in els:
    t = e.get('tags', {}); a = alan(t)
    if a: alanlar[a] += [halkalar(e)]; continue
    if e['type'] == 'way' and t.get('highway') and t.get('area') != 'yes':
        yollar.append((t['highway'], [px(p['lat'], p['lon']) for p in e.get('geometry') or [] if p], t))
    elif e['type'] == 'way' and t.get('railway'):
        raylar.append((t['railway'], [px(p['lat'], p['lon']) for p in e.get('geometry') or [] if p], t))

# ---------- 1) kara + su (su sınırı karodaki su renginden) ----------
img = np.zeros((H, W, 4), np.uint8)
img[:] = (np.array(C['kara'][::-1]) * 255).astype(np.uint8).tolist() + [255]
d = np.abs(OSM.astype(np.int16) - np.array([223, 211, 170], np.int16)).sum(2)
su = (d < 30).astype(np.uint8) * 255
su = cv2.morphologyEx(su, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))   # yazıları kapat
su = cv2.morphologyEx(su, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
k, lab, st, _ = cv2.connectedComponentsWithStats(su)
for i in range(1, k):
    if st[i, cv2.CC_STAT_AREA] < 6000: su[lab == i] = 0
su = cv2.GaussianBlur(su, (0, 0), 2.5)
sur = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4); cr = cairo.Context(sur)
cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
for hs in alanlar['su']:
    cr.new_path()
    for r in hs:
        cr.move_to(*r[0]); [cr.line_to(*p) for p in r[1:]]; cr.close_path()
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.set_source_rgb(1, 1, 1); cr.fill()
sur.flush()
vsu = (np.ndarray((H, W, 4), np.uint8, sur.get_data())[:, :, 0] > 250) & (np.abs(img[:, :, 0].astype(int) - int(C['kara'][2] * 255)) > 3)
su = np.maximum(su, vsu.astype(np.uint8) * 255)
img[:] = (np.array(C['kara'][::-1]) * 255).astype(np.uint8).tolist() + [255]
# kıyı şeridi (açık mavi bant) + hafif dalga çizgileri
kara = (su < 128).astype(np.uint8)
dt = cv2.distanceTransform(1 - kara, cv2.DIST_L2, 5)
a = (su.astype(np.float32) / 255)[..., None]
renk = np.where((dt < m(14))[..., None], np.array(C['su_k'][::-1]) * 255, np.array(C['su'][::-1]) * 255)
yy, xx = np.mgrid[0:H, 0:W]
dalga = ((np.sin(xx / 38.0 + np.sin(yy / 90.0) * 2.2 + yy / 11.0) > .985) & (dt > m(30)))[..., None]
renk = np.where(dalga, np.array(C['su_k'][::-1]) * 255, renk)
img[:, :, :3] = (img[:, :, :3] * (1 - a) + renk * a).astype(np.uint8)
# kıyı çizgisi
kenar = cv2.morphologyEx((su > 128).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
img[kenar, :3] = (np.array(rgb('5a9fc4')[::-1]) * 255).astype(np.uint8)

# ---------- 2) alanlar, yollar, binalar ----------
cr = cairo.Context(sur)
cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
def doldur(hs, col, kenar=None, kw=3):
    cr.new_path()
    for r in hs:
        cr.move_to(*r[0]); [cr.line_to(*p) for p in r[1:]]; cr.close_path()
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.set_source_rgb(*col)
    if kenar: cr.fill_preserve(); cr.set_source_rgb(*kenar); cr.set_line_width(kw); cr.stroke()
    else: cr.fill()
for k_ in SIRA[:-1]:
    for hs in alanlar[k_]:
        if not hs: continue
        if k_ == 'park': doldur(hs, C['park'], C['park_k'], 4)
        elif k_ == 'orman': doldur(hs, C['orman'], C['park_k'], 4)
        elif k_ == 'meydan': doldur(hs, C['meydan'], C['meydan_k'], 3)
        else: doldur(hs, C[k_])
# bina tabanları (3B binalar zaten üstüne çizilir; eğik bakışta taban görünsün)
for e in bina:
    t = e.get('tags', {})
    if 'building' not in t: continue
    hs = halkalar(e)
    if hs: doldur(hs, C['bina'], C['bina_k'], 2)
GEN = {'motorway': 26, 'trunk': 22, 'primary': 20, 'secondary': 17, 'tertiary': 14, 'unclassified': 11, 'residential': 11,
       'living_street': 10, 'service': 7, 'pedestrian': 9, 'footway': 4.5, 'path': 4, 'steps': 4.5, 'cycleway': 4, 'track': 5}
ANA = {'motorway', 'trunk', 'primary', 'secondary'}
def cizgi(p):
    cr.move_to(*p[0]); [cr.line_to(*q) for q in p[1:]]
yol = [(GEN.get(h, 0), h, p) for h, p, t in yollar if len(p) > 1 and GEN.get(h)]
yol.sort(key=lambda x: x[0])
for w, h, p in yol:                                       # kenar (kontur)
    if h in ('footway', 'path', 'steps', 'cycleway', 'track'): continue
    cizgi(p); cr.set_line_width(m(w) + 7); cr.set_source_rgb(*(C['ana_k'] if h in ANA else C['yol_k'])); cr.stroke()
for w, h, p in yol:                                       # dolgu
    cizgi(p)
    if h in ('footway', 'path', 'steps', 'cycleway', 'track'):
        cr.set_line_width(m(w)); cr.set_source_rgb(*C['yaya']); cr.set_dash([m(3), m(2.5)] if h == 'steps' else []); cr.stroke(); cr.set_dash([])
    else:
        cr.set_line_width(m(w)); cr.set_source_rgb(*(C['ana'] if h in ANA else C['yol'])); cr.stroke()
for h, p, t in raylar:
    if len(p) < 2 or t.get('tunnel') == 'yes' or t.get('layer', '0').startswith('-'): continue
    cizgi(p); cr.set_line_width(m(3.2)); cr.set_source_rgb(*C['ray']); cr.stroke()
    cizgi(p); cr.set_line_width(m(1.6)); cr.set_dash([m(4), m(4)]); cr.set_source_rgb(1, 1, 1); cr.stroke(); cr.set_dash([])
sur.flush()
out = np.ndarray((H, W, 4), np.uint8, sur.get_data())[:, :, :3].copy()
# hafif kâğıt dokusu
rng = np.random.default_rng(3); doku = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1.2)
doku = cv2.resize(doku, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
out = np.clip(out.astype(np.float32) * (1 + doku * .025), 0, 255).astype(np.uint8)
cv2.imwrite(D + '/harita.png', out); open(D + '/harita.ozel', 'w').write('1')
print('harita çizildi', W, 'x', H, '| alan', {k_: len(v) for k_, v in alanlar.items()}, '| yol', len(yol), '| ray', len(raylar))
