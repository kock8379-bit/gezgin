# Gezgin rota videosu (gerçek fotoğraf + 2.5D + 3B harita + rota çizgisi).
# Kullanım: python3 tools/video/rota3d.py <çalışma-klasörü> [kareler t1 t2 ...]
# Klasörde: video.json, harita.png/.txt, bina.json, rota.json, img/N.jpg + N_d.png, ses/*.wav (hazirla_rota.py hazırlar)
import cv2, numpy as np, subprocess, sys, os, json, math, wave
from PIL import Image
import cairocffi as cairo
W, H, FPS = 1080, 1920, 30
D = os.path.abspath(sys.argv[1]); OUT = D + '/out'; os.makedirs(OUT + '/t', exist_ok=True)
ICON = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'icon.svg')).read()
V = json.load(open(D + '/video.json', encoding='utf-8'))
ARG = sys.argv[2:]

# ---------- ortak görüntü işlemleri (sinematik deneme ile aynı) ----------
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def cover(im, cx, cy=.5, k=1.12):
    h, w = im.shape[:2]; s = max(W * k / w, H * k / h)
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    h, w = im.shape[:2]; tw, th = int(W * k), int(H * k)
    x0 = int(min(max(0, cx * w - tw / 2), w - tw)); y0 = int(min(max(0, cy * h - th / 2), h - th))
    return im[y0:y0 + th, x0:x0 + tw]
def lut():
    x = np.arange(256) / 255.
    s = np.clip((x - .5) * 1.12 + .5 + .06 * np.sin(np.pi * x), 0, 1)
    b = np.clip(s + 0.05 * (1 - x) ** 2 - 0.04 * x ** 3, 0, 1); g = np.clip(s + 0.01 * (1 - x), 0, 1)
    r = np.clip(s - 0.03 * (1 - x) ** 2 + 0.06 * x ** 2, 0, 1)
    return [(c * 255).astype(np.uint8) for c in (b, g, r)]
LB, LG, LR = lut()
def grade(im, sat=1.18):
    b, g, r = cv2.split(im); im = cv2.merge([cv2.LUT(b, LB), cv2.LUT(g, LG), cv2.LUT(r, LR)])
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); hsv[:, :, 1] = cv2.LUT(hsv[:, :, 1], np.clip(np.arange(256) * sat, 0, 255).astype(np.uint8))
    im = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    small = cv2.resize(im, None, fx=.25, fy=.25); m = (cv2.cvtColor(small, cv2.COLOR_BGR2GRAY) > 200).astype(np.uint8) * 255
    glow = cv2.GaussianBlur(cv2.bitwise_and(small, small, mask=m), (0, 0), 12)
    return cv2.addWeighted(im, 1, cv2.resize(glow, (im.shape[1], im.shape[0])), .35, 0)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGO = (1 - 0.16 * np.clip((((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2), 0, 1) ** 1.5)[..., None]   # kendi haritamız: hafif
VIG = (1 - 0.45 * np.clip((((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2), 0, 1) ** 1.5)[..., None]
class Foto:
    def __init__(self, f, cx, cy=.5, yon=1):
        im = cv2.imread(f); d = cv2.imread(f.replace('.jpg', '_d.png'), 0)
        img = grade(cover(im, cx, cy)); dd = cover(cv2.merge([d, d, d]), cx, cy)[:, :, 0]
        h, w = img.shape[:2]; y0, x0 = (h - H) // 2, (w - W) // 2
        self.img = img; self.d = cv2.GaussianBlur(dd.astype(np.float32) / 255., (0, 0), 9)[y0:y0 + H, x0:x0 + W]
        self.cx, self.cy, self.yon = w / 2, h / 2, yon
    def at(self, u):
        e = ease(u); z = 1.0 + 0.10 * e; px = 0.035 * (e - .5) * self.yon; k = 1 + 0.10 * e * self.d
        mx = self.cx + (xx - W / 2) / (z * k) - px * W * self.d; my = self.cy + (yy - H / 2) / (z * k)
        return cv2.remap(self.img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- duraklar ----------
DUR = [(d['ad'], d['yer'], d['alt'], d['lat'], d['lon'], d['foto'], d.get('cx', .5), d.get('cy', .5)) for d in V['duraklar']]
N = len(DUR)
FOTO = [Foto(D + '/' + d[5], d[6], d[7], 1 if i % 2 == 0 else -1) for i, d in enumerate(DUR)]
ROTA = json.load(open(D + '/rota.json'))  # [lon, lat] yaya rotası (routing.openstreetmap.de, OSM verisi)

# ---------- harita ----------
z, tx0, ty0 = map(int, open(D + '/harita.txt').read().split())
def px(lat, lon):
    n = 2 ** z; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return ((x - tx0) * 256, (y - ty0) * 256)
HM = cv2.imread(D + '/harita.png')
g = cv2.cvtColor(HM, cv2.COLOR_BGR2GRAY).astype(np.float32)
sep = np.dstack([g * .78, g * .88, g * 1.0])                     # sıcak, soluk kâğıt harita
OZEL = os.path.exists(D + '/harita.ozel')                        # harita_ciz.py ile kendi haritamız: renk oynamaz
if not OZEL:
    HM = np.clip(HM * .35 + sep * .65, 0, 255).astype(np.uint8)
    HM = cv2.convertScaleAbs(HM, alpha=1.25, beta=-60)
SP = [px(d[3], d[4]) for d in DUR]
RP = np.array([px(la, lo) for lo, la in ROTA], np.float32)
# rotada her durağın en yakın noktasının indeksi (çizgi o noktaya kadar çizilir)
RI = [int(np.argmin(((RP - np.array(p)) ** 2).sum(1))) for p in SP]
cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(RP, axis=0), axis=1))])

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import uc
uc.merkez(float(np.mean([d[3] for d in DUR])), float(np.mean([d[4] for d in DUR])))
HM3 = cv2.imread(D + '/harita.png')
g3 = cv2.cvtColor(HM3, cv2.COLOR_BGR2GRAY).astype(np.float32)
if not OZEL:
    HM3 = np.clip(HM3 * .45 + np.dstack([g3 * .80, g3 * .88, g3 * .97]) * .55, 0, 255).astype(np.uint8)
    HM3 = cv2.convertScaleAbs(HM3, alpha=1.1, beta=-25)
UYDU = os.path.exists(D + '/harita.uydu')                       # uydu zemini: kutu bina/ağaç çizilmez
DN = uc.Dunya(D, HM3, z, tx0, ty0, (D + '/bina_yok.json') if UYDU else (D + '/bina.json'), ozel=V.get('ozel', {}))
SW_ = [uc.wxy(d[3], d[4]) for d in DUR]
RW = np.array([uc.wxy(la, lo) for lo, la in ROTA])
cumw = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(RW, axis=0), axis=1))])
RI = [int(np.argmin(((RW - p) ** 2).sum(1))) for p in SW_]
cum = cumw
THUMB = []
for d in DUR:
    im = cv2.imread(D + '/' + d[5]); h, w = im.shape[:2]; s_ = min(h, w); im = im[(h - s_) // 2:(h - s_) // 2 + s_, (w - s_) // 2:(w - s_) // 2 + s_]
    THUMB.append(grade(cv2.resize(im, (150, 150), interpolation=cv2.INTER_AREA)))
def rota_cizgi(cr, cam, rota_u, alpha):
    L = rota_u * cumw[-1]; pts = []
    for i in range(len(RW)):
        if cumw[i] <= L: pts.append(RW[i])
        else:
            if i > 0:
                a = (L - cumw[i - 1]) / max(1e-6, cumw[i] - cumw[i - 1]); pts.append(RW[i - 1] + (RW[i] - RW[i - 1]) * a)
            break
    if len(pts) < 2: return
    q, _ = DN.proj(cam, np.c_[np.array(pts), np.full(len(pts), 0.8)])
    for wdt, col in ((15, (1, 1, 1, .95 * alpha)), (8, (.80, .14, .08, alpha))):
        cr.set_line_width(wdt); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(*q[0])
        for p in q[1:]: cr.line_to(*p)
        cr.set_source_rgba(*col); cr.stroke()
def harita(hedef, mesafe, el, az, rota_u=0.0, aktif=-1, pin_al=1.0):
    cam = DN.kamera(hedef, mesafe, el, az)
    zem = DN.zemin(cam)
    img = np.dstack([zem, np.full(zem.shape[:2], 255, np.uint8)]).copy()
    sur = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4); cr = cairo.Context(sur)
    rota_cizgi(cr, cam, rota_u, 1.0)
    DN.ciz(cam, cr)
    rota_cizgi(cr, cam, rota_u, .45)                     # binaların arkasında kalsa da seçilsin
    # ufuk sisi
    sk = (.07, .10, .16) if os.path.exists(D + '/harita.gece') else (.78, .89, .98) if OZEL else (.90, .86, .80)        # kendi haritamızda açık mavi gökyüzü
    gr = cairo.LinearGradient(0, 0, 0, H * .42); gr.add_color_stop_rgba(0, *sk, .92); gr.add_color_stop_rgba(1, *sk, 0)
    cr.rectangle(0, 0, W, H * .42); cr.set_source(gr); cr.fill()
    # duraklar: yerden yükselen iğne + fotoğraf kartı
    for i, p in enumerate(SW_):
        a = pin_al * (1.0 if aktif < 0 or i == aktif else .6)
        if a <= 0: continue
        (g0, h0), zz = DN.proj(cam, np.array([[p[0], p[1], 0], [p[0], p[1], 45]]))
        if (zz < 5).any(): continue
        x0, y0 = g0; x, y = h0
        if not (-200 < x < W + 200 and -300 < y < H + 200): continue
        sc = 1.25 if i == aktif else 1.0
        cr.set_source_rgba(1, 1, 1, .9 * a); cr.set_line_width(4); cr.move_to(x0, y0); cr.line_to(x, y); cr.stroke()
        cr.arc(x0, y0, 7, 0, 2 * math.pi); cr.set_source_rgba(.80, .14, .08, a); cr.fill()
        tw = (150 if i == aktif else 104) * sc; bx, by = x - tw / 2, y - tw - 34 * sc
        cr.save(); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(bx - 6, by - 6, tw + 12, tw + 12); cr.fill()
        th = cv2.resize(THUMB[i], (int(tw), int(tw))); ti = np.dstack([th, np.full(th.shape[:2], 255, np.uint8)]).copy()
        isur = cairo.ImageSurface.create_for_data(memoryview(ti.reshape(-1)), cairo.FORMAT_ARGB32, int(tw), int(tw), int(tw) * 4)
        cr.set_source_surface(isur, bx, by); cr.paint_with_alpha(a); cr.restore()
        cr.arc(x, y - 8, 22 * sc, 0, 2 * math.pi); cr.set_source_rgba(.80, .14, .08, a); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(4); cr.stroke()
        cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(24 * sc)
        t_ = str(i + 1); e = cr.text_extents(t_); cr.move_to(x - e[2] / 2 - e[0], y - 8 + e[3] / 2); cr.set_source_rgba(1, 1, 1, a); cr.show_text(t_)
        cr.set_font_size(27 * sc); t_ = DUR[i][0]; e = cr.text_extents(t_); lx, ly = x + 30 * sc, y + 2
        cr.set_source_rgba(.07, .07, .08, .74 * a); cr.rectangle(lx - 8, ly - e[3] - 8, e[2] + 16, e[3] + 16); cr.fill()
        cr.set_source_rgba(1, 1, 1, a); cr.move_to(lx, ly); cr.show_text(t_)
    sur.flush(); out = np.ndarray((H, W, 4), np.uint8, sur.get_data())[:, :, :3].astype(np.float32)
    return np.clip(out * (VIGO if OZEL else VIG), 0, 255).astype(np.uint8)

# ---------- ses ve zaman çizelgesi ----------
SES = [D + '/' + p for p in V['ses']]
assert len(SES) == N + 2, 'ses sayısı = durak + 2 olmalı'
def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
SD = [dur(p) for p in SES]
# bölümler: 0 açılış (harita genel) | 1..4 durak (harita uçuşu + fotoğraf) | 5 kapanış
OF = [0.4] + [0.9] * N + [0.5]
LN = [max(3.4, OF[0] + SD[0] + .5)] + [max(4.6, OF[i] + SD[i] + .55) for i in range(1, N + 1)] + [max(5.2, OF[N + 1] + SD[N + 1] + 1.2)]
B = np.concatenate([[0], np.cumsum(LN)]); TOT = float(B[-1])
print('süre', round(TOT, 2), [round(x, 2) for x in B])
CEN = np.mean(SW_, axis=0)
g_ = V.get('gen', [20, -40, 950, 55, 188]); GEN = (CEN + np.array([float(g_[0]), float(g_[1])]), float(g_[2]), float(g_[3]), float(g_[4]))
AZ = V.get('az') or [200] * N
def odak(i): return (np.array(SW_[i]), 330.0, 40.0, float(AZ[i]))
def mix(a, b, e):
    e2 = e; return (np.array(a[0]) * (1 - e2) + np.array(b[0]) * e2, a[1] * (1 - e2) + b[1] * e2, a[2] * (1 - e2) + b[2] * e2, a[3] * (1 - e2) + b[3] * e2)

# ---------- FOTO stili: tam ekran fotoğraflar + köşede yuvarlak mini harita (video.json "stil": "foto") ----------
FST = V.get('stil') == 'foto'
if FST:
    MR = 150                                                   # mini harita yarıçapı (px)
    MC = (40 + MR, 1560)                                       # sol alt köşe (Acun sağ altta)
    allp = np.vstack([RP, np.array(SP)]); lo_, hi_ = allp.min(0), allp.max(0)
    cx_, cy_ = (lo_ + hi_) / 2; ext = max(hi_ - lo_) * .5 * 1.35 + 60
    MS = 2 * MR / (2 * ext)                                    # harita pikseli -> mini pikseli
    Mm = np.float32([[MS, 0, MR - cx_ * MS], [0, MS, MR - cy_ * MS]])
    MBASE = cv2.warpAffine(HM, Mm, (2 * MR, 2 * MR), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    MRP = (RP * MS + np.float32([MR - cx_ * MS, MR - cy_ * MS]))
    MSP = [(np.array(p_) * MS + np.array([MR - cx_ * MS, MR - cy_ * MS])) for p_ in SP]
    yy_, xx_ = np.mgrid[0:2 * MR, 0:2 * MR]; dd_ = np.hypot(xx_ - MR + .5, yy_ - MR + .5)
    MMASK = np.clip(MR - dd_, 0, 1).astype(np.float32)[..., None]
    MRING = (np.clip(MR - dd_, 0, 1) * np.clip(dd_ - (MR - 7), 0, 1)).astype(np.float32)[..., None]
    SH = np.zeros((H, W), np.float32); cv2.circle(SH, (MC[0], MC[1] + 10), MR + 6, 1.0, -1, cv2.LINE_AA); SH = cv2.GaussianBlur(SH, (0, 0), 14)[..., None] * .45
    def mini(img, ru, aktif, t):
        m = MBASE.copy()
        k = int(np.searchsorted(cum / cum[-1], ru)); pts = MRP[:max(2, k + 1)].astype(np.int32)
        cv2.polylines(m, [MRP.astype(np.int32)], False, (255, 255, 255), 3, cv2.LINE_AA)
        if ru > 0: cv2.polylines(m, [pts], False, (40, 70, 235), 6, cv2.LINE_AA)
        for j, q in enumerate(MSP):
            col = (40, 70, 235) if j <= aktif else (150, 150, 150)
            cv2.circle(m, tuple(int(v) for v in q), 9, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(m, tuple(int(v) for v in q), 6, col, -1, cv2.LINE_AA)
        if ru > 0:
            q = MRP[min(len(MRP) - 1, k)]; pr = 12 + 6 * (0.5 + 0.5 * math.sin(t * 6))
            ov = m.copy(); cv2.circle(ov, (int(q[0]), int(q[1])), int(pr + 8), (40, 70, 235), -1, cv2.LINE_AA); m = cv2.addWeighted(ov, .3, m, .7, 0)
            cv2.circle(m, (int(q[0]), int(q[1])), 10, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(m, (int(q[0]), int(q[1])), 7, (40, 70, 235), -1, cv2.LINE_AA)
        img *= (1 - SH)
        x0_, y0_ = MC[0] - MR, MC[1] - MR; reg = img[y0_:y0_ + 2 * MR, x0_:x0_ + 2 * MR]
        reg[:] = reg * (1 - MMASK) + m.astype(np.float32) * MMASK
        reg[:] = reg * (1 - MRING) + 255 * MRING
        return img

# ---------- yazılar ----------
P = ([l.split('://', 1)[1] for l in os.popen('env').read().splitlines() if l.lower().startswith('https_proxy=')] or [None])[0]
HEAD = '''<html><head><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800&family=Figtree:wght@600;700;800&display=swap" rel="stylesheet"><style>
html,body{margin:0;width:1080px;height:1920px;background:transparent;color:#fff}
.t{position:absolute;left:60px;right:60px;top:140px}
.k{font:800 30px Figtree;letter-spacing:4px;color:#ffd9a8;text-shadow:0 2px 10px rgba(0,0,0,.85)}
.h{font:800 96px/1.04 Fraunces,serif;text-shadow:0 4px 26px rgba(0,0,0,.6)}
.h em{font-style:normal;color:#ff8f6b}
.s{font:700 40px/1.3 Figtree;margin-top:12px;text-shadow:0 2px 14px rgba(0,0,0,.9)}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 80px;gap:26px}
.end .b{display:flex;align-items:center;gap:20px;font:800 104px/1 Fraunces,serif}
.end .l{font:700 56px/1.25 Figtree}
.end .u{margin-top:20px;font:800 64px Figtree;background:#fbeee0;color:#7a2e1d;padding:18px 46px;border-radius:999px}
.end .s2{font:600 36px Figtree;opacity:.85}
.cr{position:absolute;left:60px;right:60px;bottom:64px;text-align:center;font:600 26px/1.45 Figtree;opacity:.75}</style></head><body>'''
YAZI = {'ac': f'<div class="t"><div class="k">{V["ust"]}</div><div class="h">{V["baslik_html"]}</div><div class="s">{V["alt"]}</div></div>',
        'son': f'<div class="t"><div class="k">{V["son_k"]}</div><div class="h">{V["son_h"]}</div><div class="s">{V["son_s"]}</div></div>',
        'end': '<div class="end"><div class="b">' + ICON.replace('<svg', '<svg width="100" height="100"', 1) + 'Gezgin</div><div class="l">' + V['end_l'] + '</div><div class="u">gezginharita.com</div><div class="s2">Ücretsiz · İndirmeden</div></div><div class="cr">' + V['kredi'] + '</div>'}
for i, d in enumerate(DUR):
    YAZI[f'd{i}'] = f'<div class="t"><div class="k">{i+1:02d} / {N:02d} · {d[1]}</div><div class="h">{d[0]}</div><div class="s">{d[2]}</div></div>'
if not all(os.path.exists(f'{OUT}/t/{k}.png') for k in YAZI):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(proxy={'server': 'http://' + P}) if P else p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
        for k, v in YAZI.items():
            pg.set_content(HEAD + v + '</body></html>'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(900)
            pg.screenshot(path=f'{OUT}/t/{k}.png', omit_background=True)
        b.close()
T = {k: Image.open(f'{OUT}/t/{k}.png').convert('RGBA') for k in YAZI}
GR = np.zeros((H, 1, 1), np.float32); GR[:760, 0, 0] = .62 * np.clip(1 - (np.arange(760) - 420) / 340, 0, 1)
def over(im, tx, al, dy=0):
    if al <= 0: return
    t = tx.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * min(1, al)))); im.alpha_composite(t, dest=(0, max(0, int(dy))))
def win(t, a, b, fi=.3, fo=.25): return min(ease((t - a) / fi), 1 - ease((t - b) / fo))

def frame(t):
    sec = min(int(np.searchsorted(B, t, side='right') - 1), N + 1); u = t - B[sec]; L = LN[sec]
    if FST:
        ru_ = 0.0; ak_ = -1
        if sec == 0:
            f = FOTO[0].at(0).astype(np.float32) * .55; yz = [('ac', win(t, .3, B[1] - .2))]
        elif sec <= N:
            i = sec - 1; ak_ = i
            ru0 = cumw[RI[i - 1]] / cumw[-1] if i > 0 else 0.0; ru1 = cumw[RI[i]] / cumw[-1]
            ru_ = ru0 + (ru1 - ru0) * ease(u / 1.8)
            f = FOTO[i].at(u / L).astype(np.float32)
            if u < .45 and i > 0: a_ = ease(u / .45); f = FOTO[i - 1].at(1).astype(np.float32) * (1 - a_) + f * a_
            yz = [(f'd{i}', win(t, B[sec] + .2, B[sec + 1] - .25))]
        else:
            ru_ = 1.0; ak_ = N - 1
            f = FOTO[N - 1].at(1).astype(np.float32) * .55; yz = [('son', win(t, B[N + 1] + .3, B[N + 2] - 2.2))]
        f = f * VIG * (1 - GR)
        f = mini(f, ru_, ak_, t)
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[:, :, ::-1]).convert('RGBA')
        for k, al in yz: over(im, T[k], al, 18 * (1 - min(1, max(0, al))))
        out = np.asarray(im.convert('RGB'))[:, :, ::-1]
        e = ease((t - (TOT - 2.4)) / .5)
        if e > 0:
            card = Image.new('RGBA', (W, H), (74, 38, 22, 255)); over(card, T['end'], ease((t - (TOT - 2.1)) / .4))
            out = cv2.addWeighted(out, 1 - e, np.asarray(card.convert('RGB'))[:, :, ::-1], e, 0)
        return np.ascontiguousarray(out)
    if sec == 0:
        cam = mix((CEN, 1300.0, 64.0, 225.0), GEN, ease(u / L)); f = harita(*cam, rota_u=0.0, pin_al=ease((u - .3) / .6)).astype(np.float32)
        yz = [('ac', win(t, .3, B[1] - .2))]
    elif sec <= N:
        i = sec - 1; MF = 1.6                                # harita uçuşu süresi
        ru0 = cumw[RI[i - 1]] / cumw[-1] if i > 0 else 0.0; ru1 = cumw[RI[i]] / cumw[-1]
        if u < MF:
            onceki = odak(i - 1) if i > 0 else GEN
            e = ease(u / MF); cam = mix(onceki, odak(i), e)
            f = harita(*cam, rota_u=ru0 + (ru1 - ru0) * ease((u - .1) / (MF - .3)), aktif=i).astype(np.float32)
            if u > MF - .35:                                 # haritadan fotoğrafa geçiş
                a = (u - (MF - .35)) / .35; f = f * (1 - a) + FOTO[i].at(0).astype(np.float32) * a
        else:
            f = FOTO[i].at((u - MF) / (L - MF)).astype(np.float32)
            if u > L - .3 and sec < N:                       # fotoğraftan haritaya
                a = (u - (L - .3)) / .3; f = f * (1 - a) + harita(*odak(i), rota_u=ru1, aktif=i).astype(np.float32) * a
        yz = [(f'd{i}', win(t, B[sec] + MF - .1, B[sec + 1] - .25))]
    else:
        e = ease(u / 1.4); cam = mix(odak(N - 1), GEN, e)
        if u < .3: f0 = FOTO[N - 1].at(1).astype(np.float32); f = f0 * (1 - u / .3) + harita(*cam, rota_u=1.0).astype(np.float32) * (u / .3)
        else: f = harita(*cam, rota_u=1.0).astype(np.float32)
        yz = [('son', win(t, B[N + 1] + .3, B[N + 2] - 2.2))]
    if sec >= 1 and sec <= N and u >= 1.6: f = f * VIG
    f = f * (1 - GR)
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[:, :, ::-1]).convert('RGBA')
    for k, al in yz: over(im, T[k], al, 18 * (1 - min(1, max(0, al))))
    out = np.asarray(im.convert('RGB'))[:, :, ::-1]
    e = ease((t - (TOT - 2.4)) / .5)                         # son kart
    if e > 0:
        card = Image.new('RGBA', (W, H), (74, 38, 22, 255)); over(card, T['end'], ease((t - (TOT - 2.1)) / .4))
        out = cv2.addWeighted(out, 1 - e, np.asarray(card.convert('RGB'))[:, :, ::-1], e, 0)
    return np.ascontiguousarray(out)

if ARG and ARG[0] == 'kareler':
    for x in ARG[1:]: cv2.imwrite(f'{OUT}/k_{float(x):05.2f}.jpg', frame(float(x)), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit()

# ---------- müzik + ses ----------
sr = 48000; n = int(TOT * sr); tt = np.arange(n) / sr; mus = np.zeros(n)
def note(m): return 440 * 2 ** ((m - 69) / 12)
ch = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]]; cl = TOT / 4
for i, c in enumerate(ch):
    a, b = i * cl, (i + 1) * cl + .6; m = (tt >= a) & (tt < b); x = tt[m] - a
    env = np.minimum(1, x / .8) * np.minimum(1, np.maximum(0, (b - tt[m]) / .8))
    for nn in c: f = note(nn); mus[m] += env * (np.sin(2 * np.pi * f * x) * .5 + np.sin(2 * np.pi * f * 2.003 * x) * .12) * .06
    for j in range(8):
        st = a + j * cl / 8; f = note(c[(j * 3) % 4] + 12); m2 = (tt >= st) & (tt < st + 1.4); x2 = tt[m2] - st
        mus[m2] += np.sin(2 * np.pi * f * x2) * np.exp(-x2 * 3.2) * np.minimum(1, x2 / .01) * .05
mus *= np.minimum(1, tt / 1.0) * np.minimum(1, (TOT - tt) / 1.5)
k = np.exp(-np.arange(int(.25 * sr)) / (.08 * sr)); k /= k.sum(); mus = mus * .6 + np.convolve(mus, k, 'same') * 1.2
mus = mus / np.abs(mus).max() * .5
vo = np.zeros(n)
for i, p in enumerate(SES):
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float64) / 32768
    s0 = int((B[i] + OF[i]) * sr); v = v[:max(0, n - s0)]; vo[s0:s0 + len(v)] += v
vo = vo / np.abs(vo).max() * .8
env = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.3 * sr)) / int(.3 * sr), 'same')
mus = mus * (1 - .6 * np.clip(env * 3, 0, 1)) * .55
Lc, Rc = mus + vo, np.roll(mus, 240) + vo; pk = max(1, np.abs(Lc).max() / .9, np.abs(Rc).max() / .9)
with wave.open(OUT + '/ses.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.vstack([Lc / pk, Rc / pk]).T * 32767).astype(np.int16).tobytes())
tmp = OUT + '/v.tmp.mp4'
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', OUT + '/ses.wav',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-af', 'volume=-1.5dB,alimiter=limit=0.6:level=false',
                       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)): pr.stdin.write(frame(i / FPS).tobytes())
pr.stdin.close(); assert pr.wait() == 0; os.replace(tmp, OUT + f"/gezgin-reklam-rota-{V['id']}.mp4"); print('BİTTİ')
