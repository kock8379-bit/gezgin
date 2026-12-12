"""Günlük tanıtım videoları için 3B harita girişi: yerin üzerine alçalan kamera, OSM binaları, kırmızı iğne + ad.
Kullanım (shorts.py içinden): g = Giris(lat, lon, ad, klasor); kare = g.kare(u)  # u: 0..1, RGB numpy (1920x1080)
Karolar tile.openstreetmap.org'dan (nazik hız, önbellek), binalar Overpass'tan iner; ikisi de yoksa None döner."""
import json, math, os, sys, time, urllib.parse, urllib.request
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video'))
import uc
import cairocffi as cairo
W, H = uc.W, uc.H
UA = {'User-Agent': 'gezginharita.com video (kock8379-bit@users.noreply.github.com)'}

def _al(u, data=None, t=90):
    return urllib.request.urlopen(urllib.request.Request(u, data=data, headers=UA), timeout=t).read()

class Giris:
    def __init__(self, lat, lon, ad, klasor, z=17, yari=5):
        os.makedirs(klasor, exist_ok=True)
        self.lat, self.lon, self.ad = lat, lon, ad
        n = 2 ** z; fx = (lon + 180) / 360 * n; fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        tx0, ty0 = int(fx) - yari, int(fy) - yari; k = 2 * yari + 1
        HM = np.zeros((k * 256, k * 256, 3), np.uint8)
        for j in range(k):
            for i in range(k):
                f = f'{klasor}/{z}_{tx0 + i}_{ty0 + j}.png'
                if not os.path.exists(f):
                    open(f, 'wb').write(_al(f'https://tile.openstreetmap.org/{z}/{tx0 + i}/{ty0 + j}.png', t=60)); time.sleep(.2)
                HM[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = cv2.imread(f)
        g = cv2.cvtColor(HM, cv2.COLOR_BGR2GRAY).astype(np.float32)
        HM = np.clip(HM * .78 + np.dstack([g * .80, g * .88, g * .97]) * .22, 0, 255).astype(np.uint8)
        HM = cv2.convertScaleAbs(HM, alpha=1.08, beta=-18)
        bf = f'{klasor}/bina.json'
        if not os.path.exists(bf):
            d = .0045; bb = f'{lat - d},{lon - d * 1.3},{lat + d},{lon + d * 1.3}'
            q = (f'[out:json][timeout:60];(way["building"]({bb});node["natural"="tree"]({bb});way["leisure"~"^(park|garden)$"]({bb});'
                 f'way["landuse"~"^(forest|grass|meadow|recreation_ground|village_green|orchard)$"]({bb});way["natural"~"^(wood|scrub)$"]({bb}););out geom;')
            ok = False
            for k, ep in enumerate(['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter'] * 2):
                try:
                    b = _al(ep, urllib.parse.urlencode({'data': q}).encode(), 150)
                    if len(json.loads(b).get('elements', [])) == 0 and k < 5: raise ValueError('boş yanıt')
                    open(bf, 'wb').write(b); ok = True; break
                except Exception as e: print('overpass', ep, e, flush=True); time.sleep(10 + 10 * k)
            if not ok: raise RuntimeError('OSM bina/ağaç verisi alınamadı; 3B giriş atlandı')
        uc.merkez(lat, lon)
        self.DN = uc.Dunya(klasor, HM, z, tx0, ty0, bf)
        self.P = uc.wxy(lat, lon)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
        self.VIG = np.clip(1.08 - .38 * r ** 2, .55, 1.1)[..., None]

    def kare(self, u):
        e = 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, u)))
        cam = self.DN.kamera(self.P + np.array([0.0, -60.0 * e]), 1250 - 820 * e, 62 - 18 * e, 200 + 45 * e)
        zem = self.DN.zemin(cam)
        img = np.dstack([zem, np.full(zem.shape[:2], 255, np.uint8)]).copy()
        sur = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4); cr = cairo.Context(sur)
        self.DN.ciz(cam, cr)
        gr = cairo.LinearGradient(0, 0, 0, H * .42); gr.add_color_stop_rgba(0, .90, .86, .80, .92); gr.add_color_stop_rgba(1, .90, .86, .80, 0)
        cr.rectangle(0, 0, W, H * .42); cr.set_source(gr); cr.fill()
        a = min(1, max(0, (u - .15) / .3))
        if a > 0:
            p = self.P; (g0, h0), zz = self.DN.proj(cam, np.array([[p[0], p[1], 0], [p[0], p[1], 70 * a]]))
            if (zz > 5).all():
                x0, y0 = g0; x, y = h0
                cr.set_source_rgba(1, 1, 1, .95 * a); cr.set_line_width(5); cr.move_to(x0, y0); cr.line_to(x, y); cr.stroke()
                cr.arc(x0, y0, 9, 0, 2 * math.pi); cr.set_source_rgba(.80, .14, .08, a); cr.fill()
                cr.arc(x, y - 10, 30, 0, 2 * math.pi); cr.set_source_rgba(.80, .14, .08, a); cr.fill_preserve()
                cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(5); cr.stroke()
                cr.arc(x, y - 10, 10, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()
                cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(40)
                t = self.ad; ex = cr.text_extents(t); lx = min(max(x - ex[2] / 2, 40), W - 40 - ex[2]); ly = y - 70
                cr.set_source_rgba(.07, .07, .08, .78 * a); cr.rectangle(lx - 16, ly - ex[3] - 16, ex[2] + 32, ex[3] + 32); cr.fill()
                cr.set_source_rgba(1, 1, 1, a); cr.move_to(lx - ex[0], ly); cr.show_text(t)
        sur.flush(); out = np.ndarray((H, W, 4), np.uint8, sur.get_data())[:, :, :3].astype(np.float32)
        return np.clip(out * self.VIG, 0, 255).astype(np.uint8)[:, :, ::-1].copy()   # BGR->RGB

if __name__ == '__main__':
    g = Giris(float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4])
    for u in (0, .5, 1): cv2.imwrite(f'{sys.argv[4]}/deneme_{u}.jpg', g.kare(u)[:, :, ::-1])
