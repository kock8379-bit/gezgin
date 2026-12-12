# Gezgin reklam: "Eski adlar" katmanı
import os, sys, math, subprocess, wave, numpy as np, cv2, cairocffi as cairo
from PIL import Image
Z = '/home/claude/ea'; OUT = Z + '/out'; os.makedirs(OUT + '/t', exist_ok=True)
W, H, FPS = 1080, 1920, 30
ICON = open('/home/claude/repo/icon.svg').read()
P = ([l.split('://', 1)[1] for l in os.popen('env').read().splitlines() if l.lower().startswith('https_proxy=')] or [None])[0]
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

SES = [f'{Z}/ses/{n}.wav' for n in ('ea-1', 'ea-2', 'ea-3b', 'ea-4', 'son')]
def dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
D = [dur(p) for p in SES]
OF = [0.35, 0.3, 0.25, 0.25, 0.35]
MIN = [3.0, 4.4, 7.2, 4.2, 4.8]
B = [0.0]
for i in range(5): B.append(B[-1] + max(MIN[i], OF[i] + D[i] + (0.4 if i < 4 else 0.9)))
TOT = B[-1]
NAMES = [(3.16, 'Konstantinopolis', 'İstanbul'), (4.68, 'Ankyra', 'Ankara'), (5.69, 'Smyrna', 'İzmir')]
print('süre', round(TOT, 2), [round(x, 2) for x in B])

HEAD = '''<html><head><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,800;1,9..144,700&family=Figtree:wght@600;700;800&display=swap" rel="stylesheet">
<style>html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Figtree,sans-serif;color:#fff}
.t{position:absolute;left:70px;right:70px;top:150px;text-align:center;font:800 84px/1.12 Fraunces,serif;text-shadow:0 4px 24px rgba(0,0,0,.75),0 1px 3px rgba(0,0,0,.8)}
.big{position:absolute;left:40px;right:40px;top:760px;text-align:center;font:800 210px/1 Fraunces,serif;text-shadow:0 6px 40px rgba(0,0,0,.8)}
.nm{position:absolute;left:0;right:0;top:130px;text-align:center}
.nm b{display:inline-block;font:italic 700 92px/1.1 Fraunces,serif;color:#fbeee0;background:rgba(107,42,20,.92);padding:14px 44px 20px;border-radius:28px}
.nm s{display:block;text-decoration:none;font:700 44px Figtree,sans-serif;margin-top:14px;text-shadow:0 2px 12px rgba(0,0,0,.9)}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px;gap:30px}
.end .b{display:flex;align-items:center;gap:22px;font:800 120px/1 Fraunces,serif}
.end .l{font:700 60px/1.28 Figtree,sans-serif}
.end .u{margin-top:26px;font:800 66px Figtree,sans-serif;background:#fbeee0;color:#7a2e1d;padding:20px 48px;border-radius:999px}
.end .s{font:600 38px Figtree,sans-serif;opacity:.8}
.cr{position:absolute;left:60px;right:60px;bottom:70px;text-align:center;font:600 26px/1.45 Figtree,sans-serif;opacity:.72}</style></head><body>'''
YAZI = {
 't1': '<div class="t">İstanbul’un eski adını<br>biliyor musun?</div>',
 'q': '<div class="big">?</div>',
 't2': '<div class="t">Gezgin’de haritayı aç</div>',
 't2b': '<div class="t">📜 “Eski adlar”a dokun</div>',
 't3': '<div class="t">Şehirler tarihteki<br>adlarıyla görünür</div>',
 't4': '<div class="t">Bir ada dokun,<br>dönemini öğren</div>',
 'end': '<div class="end"><div class="b">' + ICON.replace('<svg', '<svg width="110" height="110"', 1) + 'Gezgin</div>'
        '<div class="l">Şehirlerin eski adlarını<br>haritada keşfet</div><div class="u">gezginharita.com</div>'
        '<div class="s">Ücretsiz · İndirmeden, tarayıcıda</div></div>'
        '<div class="cr">Harita verisi © OpenStreetMap katkıcıları</div>',
}
for i, (_, n, b) in enumerate(NAMES): YAZI[f'n{i}'] = f'<div class="nm"><b>{n}</b><s>bugün: {b}</s></div>'
if not all(os.path.exists(f'{OUT}/t/{k}.png') for k in YAZI):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(proxy={'server': 'http://' + P}) if P else p.chromium.launch()
        pg = b.new_page(viewport={'width': W, 'height': H})
        for k, v in YAZI.items():
            pg.set_content(HEAD + v + '</body></html>'); pg.wait_for_timeout(300)
            pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(700)
            pg.screenshot(path=f'{OUT}/t/{k}.png', omit_background=True)
        b.close()
T = {k: Image.open(f'{OUT}/t/{k}.png').convert('RGBA') for k in YAZI}

def rd(p, w=500, h=992): return cv2.resize(cv2.imread(p), (w, h), interpolation=cv2.INTER_AREA)
EK = Z + '/ek'
A0, A1, PRE, POP = rd(EK + '/a0.jpg'), rd(EK + '/a1.jpg'), rd(EK + '/pre.jpg'), rd(EK + '/pop.jpg')
ZF = [rd(f'{EK}/z_{i:03d}.jpg') for i in range(37)]
# arka plan: tam ekran harita (yalnız harita bölgesi), sepya ve hafif bulanık
def mapcrop(p):
    im = cv2.imread(p); y0, y1 = 250, 800; x0, x1 = 36, 744
    m = im[y0:y1, x0:x1]; s = H / m.shape[0]
    m = cv2.resize(m, (int(m.shape[1] * s), H), interpolation=cv2.INTER_CUBIC)
    cx = m.shape[1] // 2; return m[:, cx - W // 2:cx + W // 2] if m.shape[1] >= W else cv2.resize(m, (W, H))
def sepia(im, k=1.0):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    s = np.dstack([g * .70, g * .86, g * 1.02])
    return np.clip(im * (1 - k) + s * k, 0, 255).astype(np.uint8)
BG0 = sepia(mapcrop(EK + '/a0.jpg'), .55)
BG1 = cv2.GaussianBlur(sepia(mapcrop(EK + '/z_036.jpg'), .7), (0, 0), 6)
def zoomc(im, z):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

SW, SH = 600, 1190
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
def phone(screen, tap=None):
    scr = cv2.resize(screen, (SW, SH), interpolation=cv2.INTER_CUBIC)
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
        c.set_source_rgba(1, 1, 1, .35 * ta); c.arc(bez + tx * k, bez + ty * k, 40, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(.48, .18, .11, .9 * ta); c.set_line_width(4); c.arc(bez + tx * k, bez + ty * k, 40, 0, 2 * math.pi); c.stroke()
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
TAP_BTN = (301 * 500 / 390, 101 * 500 / 390)
TAP_ANK = (232 * 500 / 390, 165 * 500 / 390)
GRAD = np.zeros((H, 1, 1), np.float32); GRAD[:640, 0, 0] = 0.8 * np.clip(1 - (np.arange(640) - 400) / 240, 0, 1)

def frame(t):
    b0, b1, b2, b3, b4, b5 = B
    # arka plan
    if t < b2:
        bg = zoomc(BG0, 1.0 + .06 * ease(t / b2)); bl = ease((t - (b1 - .4)) / .8)
        if bl > 0: bg = cv2.addWeighted(bg, 1 - bl, BG1, bl, 0)
    else: bg = zoomc(BG1, 1.0 + .05 * ease((t - b2) / (b4 - b2)))
    d = .35 + .2 * ease((t - (b1 - .4)) / .7)
    fr = cv2.addWeighted(bg, 1 - d, np.zeros_like(bg), d, 0) if d > 0 else bg.copy()
    ph = None; s = 1.0; cx, cy = W / 2, 1100
    if t >= b1 - .25:
        rise = eo((t - (b1 - .25)) / .9); cy = 1100 + (1 - rise) * 1300
        if t < b2:
            tb = b1 + 2.0
            if t < tb + .35: scr = A0
            else: e = ease((t - (tb + .35)) / .5); scr = cv2.addWeighted(A0, 1 - e, A1, e, 0)
            ph = phone(scr, (*TAP_BTN, tapw(t, tb - .25, tb + .3)))
        elif t < b3:
            u = (t - (b2 + .2)) / max(.5, (b3 - .6) - (b2 + .2))
            ph = phone(ZF[int(round(36 * ease(u)))])
            s = 1 + .14 * min(ease((t - b2) / .6), 1 - ease((t - (b3 - .4)) / .4)); cy += 120 * (s - 1) / .14
        elif t < b4:
            ta = b3 + 1.1
            scr = PRE if t < ta + .2 else POP
            if ta + .2 <= t < ta + .45: scr = cv2.addWeighted(PRE, 1 - ease((t - ta - .2) / .25), POP, ease((t - ta - .2) / .25), 0)
            ph = phone(scr, (*TAP_ANK, tapw(t, ta - .3, ta + .25)))
            s = 1 + .3 * min(ease((t - b3) / .7), 1 - ease((t - (b4 - .35)) / .35)); cy += 520 * (s - 1) / .3; cx -= 40 * (s - 1) / .3
        pal = 1 - ease((t - (b4 - .1)) / .4)
        if ph is not None and pal > 0: fr = paste(fr, ph, cx, cy, s, pal)
    g = ease((t - (b1 - .2)) / .6)
    if g > 0: fr = (fr.astype(np.float32) * (1 - g * GRAD)).astype(np.uint8)
    im = Image.fromarray(fr[:, :, ::-1]).convert('RGBA')
    over(im, T['t1'], win(t, .25, b1 - .35), 20 * (1 - ease((t - .25) / .4)))
    over(im, T['q'], win(t, 1.4, b1 - .35))
    over(im, T['t2'], win(t, b1 + .2, b1 + 1.75))
    over(im, T['t2b'], win(t, b1 + 1.9, b2 - .2))
    over(im, T['t3'], win(t, b2 + .2, b2 + OF[2] + NAMES[0][0] - .35, .35, .2))
    for i, (st, _, _) in enumerate(NAMES):
        a = b2 + OF[2] + st - .1; z_ = (b2 + OF[2] + NAMES[i + 1][0] - .15) if i < 2 else b3 - .3
        over(im, T[f'n{i}'], win(t, a, z_, .2, .2), 30 * (1 - ease((t - a) / .25)))
    over(im, T['t4'], win(t, b3 + .2, b4 - .3))
    out = np.asarray(im.convert('RGB'))[:, :, ::-1]
    e = ease((t - b4) / .5)
    if e > 0:
        card = np.zeros_like(out); card[:] = (22, 38, 74)
        ci = Image.fromarray(card[:, :, ::-1]).convert('RGBA'); over(ci, T['end'], ease((t - (b4 + .25)) / .5))
        out = cv2.addWeighted(out, 1 - e, np.asarray(ci.convert('RGB'))[:, :, ::-1], e, 0)
    return np.ascontiguousarray(out)

if len(sys.argv) > 1 and sys.argv[1] == 'kareler':
    for x in sys.argv[2:]: cv2.imwrite(f'{OUT}/k_{float(x):05.2f}.jpg', frame(float(x)), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit()

sr = 48000; n = int(TOT * sr); tt = np.arange(n) / sr; mus = np.zeros(n)
def note(f): return 440 * 2 ** ((f - 69) / 12)
chords = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]]
cl = TOT / 4
for i, ch in enumerate(chords):
    a, b = i * cl, (i + 1) * cl + .6
    m = (tt >= a) & (tt < b); x = tt[m] - a
    env = np.minimum(1, x / .8) * np.minimum(1, np.maximum(0, (b - tt[m]) / .8))
    for nn in ch:
        f = note(nn); mus[m] += env * (np.sin(2 * np.pi * f * x) * .5 + np.sin(2 * np.pi * f * 2.003 * x) * .12) * .06
    for j in range(8):
        st = a + j * cl / 8; f = note(ch[(j * 3) % 4] + 12)
        m2 = (tt >= st) & (tt < st + 1.4); x2 = tt[m2] - st
        mus[m2] += np.sin(2 * np.pi * f * x2) * np.exp(-x2 * 3.2) * np.minimum(1, x2 / .01) * .05
mus *= np.minimum(1, tt / 1.0) * np.minimum(1, (TOT - tt) / 1.5)
k = np.exp(-np.arange(int(.25 * sr)) / (.08 * sr)); k /= k.sum()
mus = mus * .6 + np.convolve(mus, k, 'same') * .4 * 3
mus = mus / np.abs(mus).max() * .5
vo = np.zeros(n)
for i, p in enumerate(SES):
    a_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    v = np.frombuffer(a_, np.int16).astype(np.float64) / 32768
    s0 = int((B[i] + OF[i]) * sr); v = v[:max(0, n - s0)]; vo[s0:s0 + len(v)] += v
vo = vo / np.abs(vo).max() * .8
env = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.3 * sr)) / int(.3 * sr), 'same')
mus = mus * (1 - .6 * np.clip(env * 3, 0, 1)) * .55
Lc, Rc = mus + vo, np.roll(mus, 240) + vo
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
os.replace(tmp, OUT + '/gezgin-reklam-eski-adlar.mp4'); print('BİTTİ')
