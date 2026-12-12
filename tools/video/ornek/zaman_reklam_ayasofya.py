# Gezgin reklam: "Aynı noktadan çek" (Zaman Penceresi) — Ayasofya
import os, sys, math, subprocess, wave, numpy as np, cv2, cairocffi as cairo
from PIL import Image
Z = '/home/claude/zp'; OUT = Z + '/out2'; os.makedirs(OUT + '/t', exist_ok=True)
W, H, FPS = 1080, 1920, 30
ICON = open('/home/claude/repo/icon.svg').read()
P = ([l.split('://', 1)[1] for l in os.popen('env').read().splitlines() if l.lower().startswith('https_proxy=')] or [None])[0]
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

# ---------- ses ve zaman çizelgesi ----------
SES = [f'{Z}/ses/t/zp{i}.wav' for i in ('1', '2', 'n', '3', '4', '5')]
def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
D = [dur(p) for p in SES]
OF = [0.35, 0.25, 0.25, 0.2, 0.25, 0.3]          # bölüm başından sesin başlamasına
MIN = [5.0, 5.2, 4.8, 4.2, 4.2, 4.6]            # bölümlerin en kısa süresi
B = [0.0]
for i in range(6): B.append(B[-1] + max(MIN[i], OF[i] + D[i] + (0.45 if i < 5 else 0.9)))
TOT = B[-1]
print('süre', round(TOT, 2), 'bölümler', [round(x, 2) for x in B], 'ses', [round(x, 2) for x in D])

# ---------- yazılar ----------
HEAD = '''<html><head><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800&family=Figtree:wght@600;700;800&display=swap" rel="stylesheet">
<style>html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Figtree,sans-serif;color:#fff}
.t{position:absolute;left:70px;right:70px;top:150px;text-align:center;font:800 84px/1.12 Fraunces,serif;text-shadow:0 4px 24px rgba(0,0,0,.75),0 1px 3px rgba(0,0,0,.8)}
.t small{display:block;font:700 48px/1.3 Figtree,sans-serif;margin-top:18px;text-shadow:0 2px 14px rgba(0,0,0,.8)}
.tag{position:absolute;left:70px;top:1560px;font:800 64px Figtree,sans-serif;background:#7a2e1d;color:#fff;padding:14px 34px;border-radius:999px}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px;gap:30px}
.end .b{display:flex;align-items:center;gap:22px;font:800 120px/1 Fraunces,serif}
.end .l{font:700 60px/1.28 Figtree,sans-serif}
.end .u{margin-top:26px;font:800 66px Figtree,sans-serif;background:#fbeee0;color:#7a2e1d;padding:20px 48px;border-radius:999px}
.end .s{font:600 38px Figtree,sans-serif;opacity:.8}
.cr{position:absolute;left:60px;right:60px;bottom:70px;text-align:center;font:600 24px/1.45 Figtree,sans-serif;opacity:.72}</style></head><body>'''
YAZI = {
 't1': '<div class="t">Ayasofya’nın önündesin…</div>',
 't1b': '<div class="t">130 yıl önce<br>burası nasıldı?</div>',
 'tag': '<div class="tag">~1897</div>',
 'tagn': '<div class="tag">Bugün</div>',
 't2': '<div class="t">Gezgin’de Ayasofya’yı aç</div>',
 't2b': '<div class="t">📷 “Aynı noktadan çek”e dokun</div>',
 'tn': '<div class="t">Harita seni<br>çekim noktasına götürür</div>',
 't3': '<div class="t">Eski fotoğrafı<br>binayla hizala</div>',
 't4': '<div class="t">Dün ve bugün,<br>yan yana</div>',
 't4b': '<div class="t" style="top:1640px;font-size:60px">Paylaşmaya hazır ✓</div>',
 'end': '<div class="end"><div class="b">' + ICON.replace('<svg', '<svg width="110" height="110"', 1) + 'Gezgin</div>'
        '<div class="l">Gezdiğin yerin<br>geçmişiyle fotoğraf çek</div><div class="u">gezginharita.com</div>'
        '<div class="s">Ücretsiz · İndirmeden, tarayıcıda</div></div>'
        '<div class="cr">Eski fotoğraf: Ayasofya, ~1897, fotokrom (kamu malı) · Bugün: Zehra Kekeç (CC BY-SA 4.0)<br>Wikimedia Commons · Kamera görüntüsü canlandırmadır</div>',
}
if not all(os.path.exists(f'{OUT}/t/{k}.png') for k in YAZI):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(proxy={'server': 'http://' + P}) if P else p.chromium.launch()
        pg = b.new_page(viewport={'width': W, 'height': H})
        for k, v in YAZI.items():
            pg.set_content(HEAD + v + '</body></html>'); pg.wait_for_timeout(300)
            pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
            pg.screenshot(path=f'{OUT}/t/{k}.png', omit_background=True)
        b.close()
T = {k: Image.open(f'{OUT}/t/{k}.png').convert('RGBA') for k in YAZI}

# ---------- arka plan: hizalı eski / yeni ----------
YK = cv2.imread(Z + '/h/yeni_k.jpg'); EK = cv2.imread(Z + '/h/eski_hiza_k.jpg')
def sepia(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return np.clip(np.dstack([g * .78, g * .92, g * 1.08]), 0, 255).astype(np.uint8)
bh, bw = YK.shape[:2]
def crop(src, z):
    sc = H / bh * 1.02 * z; cw, ch = W / sc, H / sc
    x0 = (bw - cw) / 2 + 40; y0 = (bh - ch) / 2
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR)

# ---------- telefon ----------
def rd(p, w=500, h=992): return cv2.resize(cv2.imread(p), (w, h), interpolation=cv2.INTER_AREA)
S1 = rd(Z + '/ek/S1.png'); S2 = rd(Z + '/ek/S2.png')
CAM = [rd(f'{Z}/cam2/a_{i:03d}.jpg') for i in range(40)]; RES = rd(Z + '/cam2/res.jpg')
NK = [rd(f'{Z}/nk/n_{i:03d}.jpg') for i in range(37)]
SON = cv2.imread(Z + '/cam2/sonuc.jpg')
SW, SH = 600, 1190
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
def phone(screen, tap=None, flash=0):
    scr = cv2.resize(screen, (SW, SH), interpolation=cv2.INTER_CUBIC)
    if flash > 0: scr = cv2.addWeighted(scr, 1 - flash, np.full_like(scr, 255), flash, 0)
    bez = 22; PW, PH = SW + 2 * bez, SH + 2 * bez
    sur = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); c = cairo.Context(sur)
    rr(c, 0, 0, PW, PH, 78); c.set_source_rgb(.06, .06, .07); c.fill()
    rr(c, 2, 2, PW - 4, PH - 4, 76); c.set_source_rgba(.35, .35, .38, 1); c.set_line_width(3); c.stroke()
    img = np.dstack([scr, np.full(scr.shape[:2], 255, np.uint8)]).copy()
    isur = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, SW, SH, SW * 4)
    c.save(); rr(c, bez, bez, SW, SH, 58); c.clip(); c.set_source_surface(isur, bez, bez); c.paint(); c.restore()
    k = SW / 500
    if tap is not None and tap[2] > 0:
        tx, ty, ta = tap
        c.set_source_rgba(1, 1, 1, .35 * ta); c.arc(bez + tx * k, bez + ty * k, 44, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, .75 * ta); c.set_line_width(3); c.arc(bez + tx * k, bez + ty * k, 44, 0, 2 * math.pi); c.stroke()
    rr(c, PW / 2 - 70, bez + 16, 140, 40, 20); c.set_source_rgb(0, 0, 0); c.fill()
    sur.flush()
    return np.ndarray((PH, PW, 4), np.uint8, sur.get_data()).copy()
def paste(fr, ph, cx, cy, s=1.0, al=1.0):
    if s != 1.0: ph = cv2.resize(ph, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = ph.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return fr
    sub = ph[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) * al; a = sub[:, :, 3:4] / 255
    fr[ya:yb, xa:xb] = (sub[:, :, :3] + fr[ya:yb, xa:xb].astype(np.float32) * (1 - a)).astype(np.uint8)
    return fr
def over(im, tx, al, dy=0):
    if al <= 0: return
    t = tx.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * min(1, al))))
    im.alpha_composite(t, dest=(0, max(0, int(dy))))
def win(t, a, b, fi=.35, fo=.3): return min(ease((t - a) / fi), 1 - ease((t - b) / fo))
def tapw(t, a, b): return min(1, max(0, (t - a) / .15)) * (1 - min(1, max(0, (t - b) / .2))) if a < t < b + .2 else 0

GRAD = np.zeros((H, 1, 1), np.float32); GRAD[:640, 0, 0] = 0.82 * np.clip(1 - (np.arange(640) - 400) / 240, 0, 1)
SEP = sepia(EK)
def frame(t):
    b0, b1, bn, b2, b3, b4, b5 = B
    z = 1.0 + 0.08 * ease(t / b1)
    # 0) kanca: bugün → 1897 (aynı açı)
    old = ease((t - (b0 + 2.4)) / .9) - ease((t - (b1 - .5)) / .6)
    fr = crop(YK, z)
    if old > 0: fr = cv2.addWeighted(fr, 1 - old, crop(SEP, z), old, 0)
    if t >= b1 - .4:
        d = .55 * ease((t - (b1 - .4)) / .7); fr = cv2.addWeighted(fr, 1 - d, np.zeros_like(fr), d, 0)
    ph = None; s = 1.0; cy = 1090; pal = 1.0
    if t >= b1 - .2:
        rise = eo((t - (b1 - .2)) / .9); cy = 1090 + (1 - rise) * 1300
        if t < bn:
            sw = ease((t - (b1 + 1.9)) / .5)   # S1 → S2 kaydırma
            if sw <= 0: scr = S1
            elif sw >= 1: scr = S2
            else:
                off = int(sw * 874); L = np.vstack([S1[118:], S2[118:]]); scr = S1.copy(); scr[118:] = L[off:off + 874]
            tap = (235, 733, tapw(t, bn - 1.3, bn - .6)) if sw >= 1 else None
            if t >= bn - .25: scr = NK[0]; tap = None
            ph = phone(scr, tap)
        elif t < b2:
            u = (t - (bn + .3)) / max(.5, (b2 - 1.1) - (bn + .3))
            ph = phone(NK[int(round(36 * ease(u)))], (300, 784, tapw(t, b2 - .7, b2 - .25)))
            s = 1 + .2 * min(ease((t - bn) / .6), 1 - ease((t - (b2 - .45)) / .45)); cy += 70 * (s - 1) / .2
        elif t < b3:
            u = (t - (b2 + .1)) / max(.5, (b3 - .9) - (b2 + .1))
            i = int(round(39 * ease(u)))
            fl = max(0, 1 - abs(t - (b3 - .25)) / .2) if t > b3 - .45 else 0
            ph = phone(CAM[i], (250, 884, tapw(t, b3 - .75, b3 - .3)), fl)
        elif t < b3 + 1.2:
            ph = phone(RES)
            s = 1.0 + .12 * ease((t - b3) / 1.2)
        else:
            pal = 1 - ease((t - (b3 + 1.2)) / .3)
            if pal > 0: ph = phone(RES); s = 1.12
    if ph is not None: fr = paste(fr, ph, W / 2, cy, s, pal)
    # 3) sonuç görseli büyük
    if t >= b3 + 1.3:
        e = ease((t - (b3 + 1.3)) / .5); zz = 1 + .04 * ease((t - b3 - 1.1) / (b4 - b3))
        ww = int(980 * zz); hh = int(ww * 1350 / 1080)
        son = cv2.resize(SON, (ww, hh), interpolation=cv2.INTER_AREA)
        bg = np.zeros_like(fr); bg[:] = (20, 26, 44)
        y0 = 1000 - hh // 2; x0 = (W - ww) // 2
        bg[y0:y0 + hh, x0:x0 + ww] = son
        fr = cv2.addWeighted(fr, 1 - e, bg, e, 0)
    g = ease((t - (b1 - .2)) / .6)
    if g > 0: fr = (fr.astype(np.float32) * (1 - g * GRAD)).astype(np.uint8)
    im = Image.fromarray(fr[:, :, ::-1]).convert('RGBA')
    over(im, T['t1'], win(t, .25, 2.3), 20 * (1 - ease((t - .25) / .4)))
    over(im, T['tagn'], win(t, .5, 2.4))
    over(im, T['t1b'], win(t, 2.6, b1 - .45))
    over(im, T['tag'], win(t, 2.9, b1 - .45))
    over(im, T['t2'], win(t, b1 + .2, b1 + 2.2))
    over(im, T['t2b'], win(t, b1 + 2.5, bn - .2))
    over(im, T['tn'], win(t, bn + .2, b2 - .3))
    over(im, T['t3'], win(t, b2 + .2, b3 - .3))
    over(im, T['t4'], win(t, b3 + .3, b4 - .3))
    over(im, T['t4b'], win(t, b3 + 1.8, b4 - .3))
    out = np.asarray(im.convert('RGB'))[:, :, ::-1]
    e = ease((t - b4) / .5)
    if e > 0:
        card = np.zeros_like(out); card[:] = (10, 18, 42)
        ci = Image.fromarray(card[:, :, ::-1]).convert('RGBA'); over(ci, T['end'], ease((t - (b4 + .25)) / .5))
        out = cv2.addWeighted(out, 1 - e, np.asarray(ci.convert('RGB'))[:, :, ::-1], e, 0)
    return np.ascontiguousarray(out)

if len(sys.argv) > 1 and sys.argv[1] == 'kareler':
    for x in sys.argv[2:]: cv2.imwrite(f'{OUT}/k_{float(x):05.2f}.jpg', frame(float(x)), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit()

# ---------- müzik + ses ----------
sr = 48000; n = int(TOT * sr); tt = np.arange(n) / sr; mus = np.zeros(n)
def note(f): return 440 * 2 ** ((f - 69) / 12)
chords = [[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 60, 64], [55, 62, 67, 71]]
cl = TOT / 4
for i, ch in enumerate(chords):
    a, b = i * cl, (i + 1) * cl + .6
    m = (tt >= a) & (tt < b); x = tt[m] - a
    env = np.minimum(1, x / .8) * np.minimum(1, np.maximum(0, (b - tt[m]) / .8))
    for nn in ch:
        f = note(nn); mus[m] += env * (np.sin(2 * np.pi * f * x) * .5 + np.sin(2 * np.pi * f * 2.003 * x) * .12) * .06
    for j in range(8):
        st = a + j * cl / 8; f = note(ch[j % 4] + 12)
        m2 = (tt >= st) & (tt < st + 1.4); x2 = tt[m2] - st
        mus[m2] += np.sin(2 * np.pi * f * x2) * np.exp(-x2 * 3.2) * np.minimum(1, x2 / .01) * .05
mus *= np.minimum(1, tt / 1.0) * np.minimum(1, (TOT - tt) / 1.5)
k = np.exp(-np.arange(int(.25 * sr)) / (.08 * sr)); k /= k.sum()
mus = mus * .6 + np.convolve(mus, k, 'same') * .4 * 3
mus = mus / np.abs(mus).max() * .5
# deklanşör sesi (kısa, yumuşak tık)
sh = np.zeros(n); st0 = int((B[4] - .25) * sr); L = int(.06 * sr)
rng = np.random.default_rng(1); sh[st0:st0 + L] = rng.standard_normal(L) * np.exp(-np.arange(L) / (.012 * sr)) * .18
vo = np.zeros(n)
for i, p in enumerate(SES):
    a_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    v = np.frombuffer(a_, np.int16).astype(np.float64) / 32768
    s0 = int((B[i] + OF[i]) * sr); v = v[:max(0, n - s0)]; vo[s0:s0 + len(v)] += v
vo = vo / np.abs(vo).max() * .8
env = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.3 * sr)) / int(.3 * sr), 'same')
mus = mus * (1 - .6 * np.clip(env * 3, 0, 1)) * .55
Lc, Rc = mus + vo + sh, np.roll(mus, 240) + vo + sh
pk = max(1, np.abs(Lc).max() / .9, np.abs(Rc).max() / .9)
with wave.open(OUT + '/ses.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.vstack([Lc / pk, Rc / pk]).T * 32767).astype(np.int16).tobytes())

tmp = OUT + '/v.tmp.mp4'
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', OUT + '/ses.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-af', 'volume=-1.5dB,alimiter=limit=0.6:level=false',
                       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)):
    pr.stdin.write(frame(i / FPS).tobytes())
pr.stdin.close(); assert pr.wait() == 0
os.replace(tmp, OUT + '/gezgin-reklam-ayni-noktadan.mp4'); print('BİTTİ')
