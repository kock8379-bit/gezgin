# 3B rota haritası: OSM binaları yükseklikleriyle, harita dokulu zemin, kamera uçuşu (saf numpy + cairo)
import numpy as np, cv2, json, math, hashlib
import cairocffi as cairo
W, H = 1080, 1920
LAT0, LON0 = 41.0303, 28.9480
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def merkez(lat, lon):
    global LAT0, LON0, KX
    LAT0, LON0 = lat, lon; KX = 111320 * math.cos(math.radians(LAT0))
def wxy(lat, lon): return np.array([(lon - LON0) * KX, (lat - LAT0) * KY])
VFOV = math.radians(60); F = (H / 2) / math.tan(VFOV / 2)

class Dunya:
    def __init__(self, D, harita_img, z, tx0, ty0, bina_json, ozel=None):
        self.HM = harita_img
        n = 2 ** z
        def px(lat, lon):
            x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
            return ((x - tx0) * 256, (y - ty0) * 256)
        # harita pikseli -> dünya (metre) afin dönüşümü (iki noktadan)
        p0 = np.array(px(LAT0, LON0)); p1 = np.array(px(LAT0 + .003, LON0 + .003)); w1 = wxy(LAT0 + .003, LON0 + .003)
        sx = w1[0] / (p1[0] - p0[0]); sy = w1[1] / (p1[1] - p0[1])
        self.A = np.array([[sx, 0, -sx * p0[0]], [0, sy, -sy * p0[1]], [0, 0, 1]])   # map px -> world
        self.bina = []
        ozel = ozel or {}
        try: els = json.load(open(bina_json))['elements']
        except Exception: els = []
        pal = [(.80, .45, .33), (.86, .70, .42), (.42, .62, .62), (.80, .55, .58), (.90, .84, .72), (.55, .68, .80), (.72, .78, .55), (.88, .60, .40)]
        for e in els:
            g = e.get('geometry')
            if not g or len(g) < 4: continue
            t = e.get('tags', {})
            pts = np.array([wxy(p['lat'], p['lon']) for p in g])
            if np.linalg.norm(pts[0] - pts[-1]) < .01: pts = pts[:-1]
            if len(pts) < 3: continue
            h = None
            try: h = float(str(t.get('height', '')).replace('m', '').strip())
            except Exception: pass
            if h is None:
                try: h = float(t.get('building:levels')) * 3.2 + 1.5
                except Exception: h = None
            nm = (t.get('name') or '') + ' ' + (t.get('name:tr') or '')
            for k, v in ozel.items():
                if k.lower() in nm.lower(): h = v
            if h is None:
                b = t.get('building', 'yes')
                h = {'church': 16, 'mosque': 12, 'school': 14, 'garage': 3.5, 'shed': 3, 'roof': 4}.get(b, 10 + (int(hashlib.md5(str(e['id']).encode()).hexdigest(), 16) % 5) * 1.4)
            # saat yönü düzelt (dış normaller için CCW)
            a = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
            if a < 0: pts = pts[::-1]
            if abs(a) < 6: continue
            c = pal[int(hashlib.md5(str(e['id']).encode()).hexdigest(), 16) % len(pal)]
            self.bina.append((pts, h, np.array(c), pts.mean(0)))
        self.cen = np.array([b[3] for b in self.bina]) if self.bina else np.zeros((0, 2))
        self.sun = np.array([-.55, -.35, .76]); self.sun /= np.linalg.norm(self.sun)

    def kamera(self, hedef, mesafe, el, az):
        """hedef: dünya xy; el: yükseklik açısı (derece); az: kameranın hedefe göre yönü (derece, 0=kuzey, saat yönü)."""
        e, a = math.radians(el), math.radians(az)
        C = np.array([hedef[0] + mesafe * math.cos(e) * math.sin(a), hedef[1] + mesafe * math.cos(e) * math.cos(a), mesafe * math.sin(e)])
        T = np.array([hedef[0], hedef[1], 0.0])
        f = T - C; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
        return C, r, u, f

    def proj(self, cam, P):
        C, r, u, f = cam; d = P - C
        zc = d @ f; xc = d @ r; yc = d @ u
        zc = np.maximum(zc, 1e-3)
        return np.stack([W / 2 + F * xc / zc, H / 2 - F * yc / zc], -1), zc

    def zemin(self, cam):
        C, r, u, f = cam
        # z=0 düzlemi için homografi: (x,y,1) -> ekran
        M = np.array([[F * r[0] + W / 2 * f[0], F * r[1] + W / 2 * f[1], -(F * r @ C) - W / 2 * (f @ C)],
                      [-F * u[0] + H / 2 * f[0], -F * u[1] + H / 2 * f[1], (F * u @ C) - H / 2 * (f @ C)],
                      [f[0], f[1], -(f @ C)]])
        Hm = M @ self.A
        return cv2.warpPerspective(self.HM, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(150, 170, 185))

    def ciz(self, cam, cr, sis_ust=0.0):
        C = cam[0]
        if not len(self.bina): return
        # görüş içindeki binalar, uzaktan yakına
        dd = np.linalg.norm(self.cen - C[:2], axis=1)
        sira = np.argsort(-dd)
        lim = C[2] * 4.5 + 400
        for i in sira:
            if dd[i] > lim: continue
            pts, h, col, cen = self.bina[i]
            n = len(pts)
            P0 = np.c_[pts, np.zeros(n)]; P1 = np.c_[pts, np.full(n, h)]
            s0, z0 = self.proj(cam, P0); s1, z1 = self.proj(cam, P1)
            if (z0 < 2).any() or (z1 < 2).any(): continue
            xs = np.r_[s0[:, 0], s1[:, 0]]; ys = np.r_[s0[:, 1], s1[:, 1]]
            if xs.max() < -50 or xs.min() > W + 50 or ys.max() < -50 or ys.min() > H + 50: continue
            sis = min(.55, max(0, (dd[i] - 250) / 1400))
            # duvarlar (kameraya bakanlar), arkadan öne
            wl = []
            for k in range(n):
                a, b = pts[k], pts[(k + 1) % n]
                e = b - a; nrm = np.array([e[1], -e[0], 0.0]); L = np.linalg.norm(nrm)
                if L < .3: continue
                nrm /= L; mid = np.r_[(a + b) / 2, h / 2]
                if (C - mid) @ nrm <= 0: continue
                wl.append((np.linalg.norm(C[:2] - (a + b) / 2), k, max(.35, .55 + .45 * (nrm @ self.sun))))
            for _, k, sh in sorted(wl, reverse=True):
                k2 = (k + 1) % n
                c = col * sh * (1 - sis) + np.array([.86, .80, .74]) * sis
                cr.move_to(*s0[k]); cr.line_to(*s0[k2]); cr.line_to(*s1[k2]); cr.line_to(*s1[k]); cr.close_path()
                cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .18 * (1 - sis)); cr.set_line_width(.8); cr.stroke()
            # çatı
            rc = (col * .45 + np.array([.62, .38, .30]) * .55) * 1.02 * (1 - sis) + np.array([.86, .80, .74]) * sis
            cr.move_to(*s1[0])
            for p in s1[1:]: cr.line_to(*p)
            cr.close_path(); cr.set_source_rgb(*np.clip(rc, 0, 1)); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .25 * (1 - sis)); cr.set_line_width(1); cr.stroke()
