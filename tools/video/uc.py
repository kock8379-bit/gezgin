import os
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
        if os.path.exists(D + '/harita.ozel'):   # kendi çizgi film haritamız: canlı pastel oyuncak renkleri
            pal = [(.62, .66, .98), (.55, .86, .99), (.80, .92, .72), (.80, .74, .98), (.96, .96, .98), (.70, .80, .99), (.66, .90, .98), (.84, .82, .96)]
        self.gece = os.path.exists(D + '/harita.gece')
        if self.gece: pal = [(.27, .33, .43), (.30, .37, .48), (.25, .31, .40)]   # gece: lacivert-gri tonlar
        self.agac = []; yesil = []
        YESIL = {'leisure': ('park', 'garden'), 'landuse': ('forest', 'grass', 'meadow', 'recreation_ground', 'village_green', 'orchard'), 'natural': ('wood', 'scrub')}
        for e in els:
            t = e.get('tags', {})
            if e.get('type') == 'node':
                if t.get('natural') == 'tree' and 'lat' in e:
                    self.agac.append((wxy(e['lat'], e['lon']), 7 + (e['id'] % 5)))
                continue
            if 'building' not in t and any(t.get(k) in v for k, v in YESIL.items()):
                g = e.get('geometry')
                if g and len(g) >= 4: yesil.append((np.array([wxy(p['lat'], p['lon']) for p in g]), e['id'], t))
                continue
            g = e.get('geometry')
            if not g or len(g) < 4: continue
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
        # park/orman alanlarına ağaç serp (çim alanlara seyrek), tekil ağaç noktalarıyla birlikte
        rng = np.random.default_rng(7)
        for poly, eid, t in yesil:
            x0, y0 = poly.min(0); x1, y1 = poly.max(0)
            alan = abs(0.5 * np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1]))
            yog = 140 if t.get('landuse') in ('grass', 'meadow', 'village_green') else 70
            n = int(min(alan / yog, 600))
            if n < 1: continue
            P = rng.uniform([x0, y0], [x1, y1], (n * 3, 2))
            ic = cv2.pointPolygonTest
            cnt = poly.astype(np.float32).reshape(-1, 1, 2)
            k = 0
            for q in P:
                if k >= n: break
                if ic(cnt, (float(q[0]), float(q[1])), False) > 0:
                    self.agac.append((q, 6 + rng.uniform(0, 6))); k += 1
        if self.gece: self.agac = []                         # gece stilinde ağaç yok
        if len(self.agac) > 3500:
            self.agac.sort(key=lambda a: np.linalg.norm(a[0])); self.agac = self.agac[:3500]
        self.ag_xy = np.array([a[0] for a in self.agac]) if self.agac else np.zeros((0, 2))
        self.ag_h = np.array([a[1] for a in self.agac]) if self.agac else np.zeros(0)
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
        return cv2.warpPerspective(self.HM, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(51, 37, 28) if getattr(self, 'gece', False) else (150, 170, 185))

    def ciz(self, cam, cr, sis_ust=0.0):
        C = cam[0]
        if not len(self.bina) and not len(self.agac): return
        lim = C[2] * 4.5 + 400
        dd = np.linalg.norm(self.cen - C[:2], axis=1) if len(self.bina) else np.zeros(0)
        da = np.linalg.norm(self.ag_xy - C[:2], axis=1) if len(self.agac) else np.zeros(0)
        # ağaçları ekrana toplu yansıt
        if len(self.agac):
            AB, za = self.proj(cam, np.c_[self.ag_xy, np.zeros(len(self.agac))])
            AT, zt = self.proj(cam, np.c_[self.ag_xy, self.ag_h])
        sira = sorted([(-d, 0, i) for i, d in enumerate(dd) if d <= lim] + [(-d, 1, j) for j, d in enumerate(da) if d <= lim])
        for _, tur, i in sira:
            if tur == 1:
                if za[i] < 3 or zt[i] < 3: continue
                bx, by = AB[i]; tx, ty = AT[i]
                if bx < -60 or bx > W + 60 or by < -60 or by > H + 120: continue
                r = max(1.2, F * self.ag_h[i] * .42 / za[i])
                sis = min(.55, max(0, (da[i] - 250) / 1400))
                cx, cy = bx + (tx - bx) * .72, by + (ty - by) * .72
                # gölge, gövde, taç, ışık
                cr.save(); cr.translate(bx + r * .35, by); cr.scale(1, .45); cr.arc(0, 0, r * 1.05, 0, 6.2832); cr.restore()
                cr.set_source_rgba(.05, .08, .04, .22 * (1 - sis)); cr.fill()
                cr.set_line_width(max(1, r * .22)); cr.move_to(bx, by); cr.line_to(cx, cy); cr.set_source_rgb(*(np.array([.36, .25, .16]) * (1 - sis) + np.array([.86, .80, .74]) * sis)); cr.stroke()
                v = (i * 37 % 11) / 11
                g_ = np.array([.22 + .08 * v, .46 + .10 * v, .20 + .04 * v]) * (1 - sis) + np.array([.78, .80, .72]) * sis
                cr.arc(cx, cy, r, 0, 6.2832); cr.set_source_rgb(*g_); cr.fill()
                cr.arc(cx - r * .28, cy - r * .30, r * .55, 0, 6.2832); cr.set_source_rgba(*(np.clip(g_ * 1.28, 0, 1)), .85); cr.fill()
                continue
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
                c = col * sh * (1 - sis) + (np.array([.11, .14, .20]) if self.gece else np.array([.86, .80, .74])) * sis
                cr.move_to(*s0[k]); cr.line_to(*s0[k2]); cr.line_to(*s1[k2]); cr.line_to(*s1[k]); cr.close_path()
                cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .18 * (1 - sis)); cr.set_line_width(.8); cr.stroke()
            # çatı
            rc = ((col * 1.25) * (1 - sis) + np.array([.11, .14, .20]) * sis) if self.gece else ((col * .45 + np.array([.62, .38, .30]) * .55) * 1.02 * (1 - sis) + np.array([.86, .80, .74]) * sis)
            cr.move_to(*s1[0])
            for p in s1[1:]: cr.line_to(*p)
            cr.close_path(); cr.set_source_rgb(*np.clip(rc, 0, 1)); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .25 * (1 - sis)); cr.set_line_width(1); cr.stroke()
