"""Rota videoları için KENDİ çizdiğimiz çizgi film tarzı harita (OSM karo görüntüsünün yerine).
Kullanım: python3 tools/video/harita_ciz.py <çalışma-klasörü>
 - Klasörde harita.txt + harita.png (OSM karoları; hazirla_rota.py hazırlar) olmalı.
 - Karodaki renklerden yalnızca ALAN türünü çıkarır (su, park, bina, yol, meydan…); yazıları, simgeleri,
   etiketleri tamamen atar ve her şeyi kendi renklerimizle, yumuşak kenarlı, sade bir harita olarak yeniden boyar.
 - Çıktı: harita.png (bizim harita), harita_osm.png (karo yedeği), harita.ozel (rota3d.py renk oynamasın diye).
"""
import os, sys, shutil
import cv2, numpy as np

D = sys.argv[1]
if not os.path.exists(D + '/harita_osm.png'): shutil.copy(D + '/harita.png', D + '/harita_osm.png')
OSM = cv2.imread(D + '/harita_osm.png'); H, W = OSM.shape[:2]
def bgr(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (4, 2, 0)]

# OSM Carto renkleri -> sınıf   (sınıf: 0 kara 1 bina 2 su 3 park 4 orman 5 meydan 6 yol 7 ana yol 8 sarı yol 9 ticari/yerleşim 10 kum)
KAYNAK = [('f2efe9', 0), ('ede9e3', 0), ('f2eee8', 0), ('e0dfdf', 9), ('f2dad9', 9), ('ffd6d1', 9), ('f5dcba', 9), ('d9d0c9', 1), ('c4b6ab', 1),
          ('aad3df', 2), ('c8facc', 3), ('cdebb0', 3), ('add19e', 4), ('aed1a0', 4), ('dfe9d8', 3), ('dddde8', 5), ('ffffff', 6), ('fefefe', 6),
          ('fcd6a4', 7), ('f7fabf', 8), ('f8fabf', 8), ('fff1ba', 10), ('eee5dc', 0), ('e9e7e2', 0), ('f0f0d8', 3), ('ebdbe8', 9), ('d0d0d0', 5)]
S_SAY = 11
ref = np.array([bgr(h) for h, _ in KAYNAK], np.int16); sinif = np.array([s for _, s in KAYNAK])
# en yakın renk (yarım çözünürlükte hız için değil: tam çözünürlük, parça parça)
lab = np.full((H, W), 255, np.uint8)
for y in range(0, H, 256):
    blk = OSM[y:y + 256].astype(np.int16)
    d = np.abs(blk[:, :, None, :] - ref[None, None]).sum(3)
    i = d.argmin(2); ok = d.min(2) <= 18
    lab[y:y + 256] = np.where(ok, sinif[i], 255)
# yazı/simge pikselleri (bilinmeyen) + koyu yazıların beyaz halesi: komşulardan doldur
bil = (lab == 255).astype(np.uint8)
koyu = (cv2.cvtColor(OSM, cv2.COLOR_BGR2GRAY) < 150).astype(np.uint8)
bil = np.maximum(bil, cv2.dilate(koyu, np.ones((7, 7), np.uint8)))
bil = cv2.dilate(bil, np.ones((3, 3), np.uint8))
yer = lab.copy(); yer[bil > 0] = 255
for r in range(40):                                        # bilinmeyeni en yakın bilinen sınıfla doldur
    if not (yer == 255).any(): break
    for s in (6, 7, 8, 2, 3, 4, 5, 1, 9, 10, 0):          # önce yollar: yazılar çoğu zaman yolun üstünde
        m_ = cv2.dilate((yer == s).astype(np.uint8), np.ones((5, 5), np.uint8))
        yer[(yer == 255) & (m_ > 0)] = s
yer[yer == 255] = 0
# kenarları yumuşat: her sınıfın bulanık maskesinde en güçlüyü seç (çoğunluk süzgeci)
skor = np.zeros((H, W), np.float32); son = np.zeros((H, W), np.uint8)
for s in range(S_SAY):
    mk = cv2.GaussianBlur((yer == s).astype(np.float32), (0, 0), 3.2 if s not in (6, 7, 8) else 1.6)
    if s == 2: mk = cv2.GaussianBlur((yer == s).astype(np.float32), (0, 0), 5)
    b = mk > skor; skor[b] = mk[b]; son[b] = s
# küçük kırıntıları at (ince ok/çizgi artıkları)
for s in (1, 3, 4, 5, 9, 10):
    k, l, st, _ = cv2.connectedComponentsWithStats((son == s).astype(np.uint8), connectivity=4)
    kucuk = np.isin(l, np.where(st[:, cv2.CC_STAT_AREA] < 420)[0]) & (l > 0)
    son[kucuk] = 0 if s != 1 else 9

# ---------- kendi renklerimiz ----------
REN = {0: 'f4ead6', 1: 'e8d3b8', 2: '6db7dc', 3: 'abd48f', 4: '8fc57b', 5: 'efe4d2', 6: 'fffaf0', 7: 'ffd27a', 8: 'fff0b0', 9: 'f0dfc6', 10: 'f6e3a8'}
pal = np.zeros((256, 3), np.uint8)
for s, h in REN.items(): pal[s] = bgr(h)
out = pal[son]
# kenar çizgileri: bina, park, meydan, su ve yollar için ince koyu ton
def kontur(s, renk, kal=3):
    m_ = (son == s).astype(np.uint8)
    e = cv2.morphologyEx(m_, cv2.MORPH_GRADIENT, np.ones((kal, kal), np.uint8)) > 0
    out[e & (m_ > 0)] = bgr(renk)
kontur(1, 'c9a983', 3); kontur(3, '84b86b', 4); kontur(4, '6ea45d', 4); kontur(5, 'd6c4a9', 3)
yol = np.isin(son, (6, 7, 8)).astype(np.uint8)
e = (cv2.dilate(yol, np.ones((7, 7), np.uint8)) > 0) & (yol == 0) & (son != 2)
out[e] = bgr('d8c3a5')
# su: kıyıda açık bant + kıyı çizgisi + seyrek dalga çizgileri
su = (son == 2).astype(np.uint8)
dt = cv2.distanceTransform(su, cv2.DIST_L2, 5)
out[(su > 0) & (dt < 26)] = bgr('9fd2ec')
out[(su > 0) & (dt < 4)] = bgr('4f97c0')
yy, xx = np.mgrid[0:H, 0:W]
dalga = (np.sin(xx / 30.0 + np.sin(yy / 70.0) * 2.0 - yy / 9.0) > .97) & ((xx // 140 + yy // 60) % 3 == 0) & (dt > 50)
out[dalga] = bgr('9fd2ec')
# park içine minik ağaç benekleri (çizgi film dokusu)
rng = np.random.default_rng(5); park = np.isin(son, (3, 4)).astype(np.uint8)
pd = cv2.distanceTransform(park, cv2.DIST_L2, 5)
P = rng.integers(0, [W, H], (int(W * H / 900), 2))
for x, y in P:
    if pd[y, x] > 14:
        cv2.circle(out, (int(x), int(y)), 7, bgr('7fb466'), -1, cv2.LINE_AA)
        cv2.circle(out, (int(x) - 2, int(y) - 2), 3, bgr('a6d68c'), -1, cv2.LINE_AA)
# hafif kâğıt dokusu
doku = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1.2), (W, H))[..., None]
out = np.clip(out.astype(np.float32) * (1 + doku * .02), 0, 255).astype(np.uint8)
cv2.imwrite(D + '/harita.png', out); open(D + '/harita.ozel', 'w').write('1')
print('harita çizildi', W, 'x', H, {s: round(float((son == s).mean()) * 100, 1) for s in range(S_SAY)})
