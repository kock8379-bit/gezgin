# -*- coding: utf-8 -*-
import json, math, os, random, subprocess, sys, wave
from sound import build_audio
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from content import VIDEOS, CHANNEL
CHANNEL = os.environ.get("CHANNEL", CHANNEL)

W, H, FPS = 1080, 1920, 30
G = "/usr/share/fonts/truetype/google-fonts/ofl/"
ANTON = G + "anton/Anton-Regular.ttf"
SERIF = G + "gelasio/Gelasio[wght].ttf"
SERIF_I = G + "gelasio/Gelasio-Italic[wght].ttf"
SANS = G + "montserrat/Montserrat[wght].ttf"
SS = 2  # supersampling for illustrations

def font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_layer(lines, f, color, lh):
    h = int(lh * len(lines) + f.size * 0.4)
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        # soft shadow
        d.text((92, i * lh + 4), ln, font=f, fill=(0, 0, 0, 150))
    im = im.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((90, i * lh), ln, font=f, fill=color + (255,))
    return im

def fade(layer, a):
    if a >= 0.999: return layer
    l = layer.copy(); al = l.getchannel("A").point(lambda v: int(v * a)); l.putalpha(al); return l

def make_bg(p):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    c1, c2 = np.array(p["bg1"], float), np.array(p["bg2"], float)
    t = np.clip(y * 0.9 + 0.1 * np.abs(x), 0, 1)[..., None]
    img = c1 * (1 - t) + c2 * t
    # radial glow behind illustration
    yy = np.linspace(0, H, H)[:, None]; xx = np.linspace(0, W, W)[None, :]
    r = np.sqrt((xx - 540) ** 2 + (yy - 720) ** 2) / 700
    glow = np.clip(1 - r, 0, 1) ** 2 * 0.22
    img = img + glow[..., None] * np.array(p["accent"], float)
    vig = np.clip(1 - (np.sqrt(x ** 2 + ((y - 0.5) * 2) ** 2) - 0.6) * 0.5, 0.55, 1)
    img = img * vig[..., None]
    return np.clip(img, 0, 255)

# ---------------- illustrations (drawn at SS scale) ----------------
def emu(d, x, y, s, ph, col):
    s *= SS; x *= SS; y *= SS
    d.ellipse([x - 70*s, y - 45*s, x + 55*s, y + 35*s], fill=col)          # body
    d.ellipse([x - 95*s, y - 30*s, x - 30*s, y + 25*s], fill=col)          # tail fluff
    d.line([x + 35*s, y - 20*s, x + 62*s, y - 95*s, x + 70*s, y - 150*s], fill=col, width=int(20*s), joint="curve")
    d.ellipse([x + 55*s, y - 172*s, x + 92*s, y - 140*s], fill=col)        # head
    d.polygon([(x + 88*s, y - 160*s), (x + 112*s, y - 154*s), (x + 88*s, y - 148*s)], fill=col)
    for k, sg in ((0, 1), (1, -1)):
        a = math.sin(ph + k * math.pi) * 0.5
        hx, hy = x - 5*s + k*12*s, y + 25*s
        kx, ky = hx + math.sin(a) * 45*s, hy + 55*s
        fx, fy = kx - math.sin(a * 1.3) * 40*s, ky + 60*s
        d.line([hx, hy, kx, ky, fx, fy], fill=col, width=int(9*s), joint="curve")
        d.line([fx, fy, fx + 22*s, fy], fill=col, width=int(7*s))

def dancer(d, x, y, s, ph, col):
    s *= SS; x *= SS; y *= SS
    sw = math.sin(ph)
    hx, hy = x + sw * 14*s, y - 150*s
    d.ellipse([hx - 24*s, hy - 24*s, hx + 24*s, hy + 24*s], fill=col)
    nx, ny = x + sw * 10*s, y - 120*s; px, py = x, y - 30*s
    d.line([nx, ny, px, py], fill=col, width=int(14*s))
    # skirt
    d.polygon([(px - 8*s, py - 30*s), (px + 8*s, py - 30*s), (px + 45*s + sw*10*s, py + 40*s), (px - 45*s + sw*10*s, py + 40*s)], fill=col)
    for k in (-1, 1):
        a = math.sin(ph * 1.3 + k) * 0.6
        ex, ey = nx + k * 45*s, ny + 10*s - abs(a) * 50*s
        hx2, hy2 = ex + k * 35*s, ey - 50*s - a * 30*s
        d.line([nx, ny + 8*s, ex, ey, hx2, hy2], fill=col, width=int(10*s), joint="curve")
    for k in (-1, 1):
        a = math.sin(ph + k) * 0.4
        d.line([px + k*12*s, py + 38*s, px + k*20*s + a*30*s, py + 110*s], fill=col, width=int(11*s))

def bullet(d, x, y, s, col):
    s *= SS; x *= SS; y *= SS
    d.rounded_rectangle([x - 11*s, y - 20*s, x + 11*s, y + 40*s], radius=int(3*s), fill=col)
    d.pieslice([x - 11*s, y - 44*s, x + 11*s, y + 4*s], 180, 360, fill=col)

def blob(seed, cx, cy, r, n=14, j=0.35):
    rnd = random.Random(seed); pts = []
    rs = [r * (1 + rnd.uniform(-j, j)) for _ in range(n)]
    for i in range(n * 6):
        a = i / (n * 6) * 2 * math.pi
        f = i / 6; i0 = int(f) % n; i1 = (i0 + 1) % n; u = f - int(f)
        u = (1 - math.cos(u * math.pi)) / 2
        rr = rs[i0] * (1 - u) + rs[i1] * u
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.2))
    return pts

def parchment_poly(seed, x0, y0, x1, y1):
    rnd = random.Random(seed); pts = []
    for i in range(30): pts.append((x0 + (x1 - x0) * i / 30, y0 + rnd.uniform(-10, 10)))
    for i in range(30): pts.append((x1 + rnd.uniform(-10, 10), y0 + (y1 - y0) * i / 30))
    for i in range(30): pts.append((x1 - (x1 - x0) * i / 30, y1 + rnd.uniform(-10, 10)))
    for i in range(30): pts.append((x0 + rnd.uniform(-10, 10), y1 - (y1 - y0) * i / 30))
    return pts

def portolan(lay, d, t, acc, ink, x0=170, y0=420, x1=910, y1=1010, seed=3, coast=True):
    S = SS
    P = [(x*S, y*S) for x, y in parchment_poly(seed, x0, y0, x1, y1)]
    d.polygon(P, fill=(214, 190, 146))
    lines = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lines)
    mask = Image.new("L", lay.size, 0); ImageDraw.Draw(mask).polygon(P, fill=255)
    roses = [((x0 + x1) / 2, (y0 + y1) / 2), (x0 + 150, y0 + 140), (x1 - 140, y1 - 150)]
    for (cx, cy) in roses:
        for k in range(16):
            a = k / 16 * 2 * math.pi; L = 900 * ease(t * 1.4)
            ex, ey = cx + math.cos(a) * L, cy + math.sin(a) * L
            dl.line([cx*S, cy*S, ex*S, ey*S], fill=(170, 120, 80) if k % 2 else (120, 140, 110), width=2*S)
    lay.alpha_composite(Image.composite(lines, Image.new("RGBA", lay.size, (0, 0, 0, 0)), mask))
    if coast:
        tc = clamp((t - 0.3) / 0.6)
        if tc > 0:
            col = (92, 66, 40)
            for i, (bx, by, br) in enumerate([(320, 560, 90), (380, 800, 120), (720, 640, 110), (770, 880, 80)]):
                if tc > i * 0.2:
                    pts = blob(seed * 10 + i, bx*S, by*S, br*S * ease((tc - i*0.2) / 0.4))
                    d.polygon(pts, fill=(196, 168, 120), outline=col, width=3*S)
    # mask outside parchment
    return P

def compass(d, cx, cy, r, rot, acc, ink):
    S = SS; cx *= S; cy *= S; r *= S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=acc, width=4*S)
    d.ellipse([cx - r*0.82, cy - r*0.82, cx + r*0.82, cy + r*0.82], outline=acc, width=2*S)
    for k in range(32):
        a = rot + k / 32 * 2 * math.pi; L = r * (0.95 if k % 4 == 0 else 0.88)
        d.line([cx + math.cos(a)*r*0.82, cy + math.sin(a)*r*0.82, cx + math.cos(a)*L, cy + math.sin(a)*L], fill=acc, width=2*S)
    for k in range(8):
        a = rot + k / 8 * 2 * math.pi; L = r * (0.78 if k % 2 == 0 else 0.5); w = 0.2 if k % 2 == 0 else 0.25
        tip = (cx + math.cos(a)*L, cy + math.sin(a)*L)
        l = (cx + math.cos(a + math.pi/2)*r*0.09, cy + math.sin(a + math.pi/2)*r*0.09)
        rr = (cx + math.cos(a - math.pi/2)*r*0.09, cy + math.sin(a - math.pi/2)*r*0.09)
        d.polygon([tip, l, (cx, cy)], fill=acc); d.polygon([tip, rr, (cx, cy)], fill=ink if k % 2 == 0 else (120, 100, 70))
    d.ellipse([cx - r*0.06, cy - r*0.06, cx + r*0.06, cy + r*0.06], fill=ink)

_IMG = {}
_FIT = {}
def img_frame(sc, tl):
    if sc.get("fit"):
        return fit_frame(sc, tl)
    base = "/home/claude/shorts/arch/" if os.path.exists("/home/claude/shorts/arch/" + sc["img"]) else "/home/claude/shorts/art/"
    path = base + sc["img"]
    if path not in _IMG:
        im = Image.open(path).convert("RGB")
        s0 = max(W / im.width, H / im.height) * 1.35
        _IMG[path] = im.resize((int(im.width * s0), int(im.height * s0)), Image.LANCZOS)
    big = _IMG[path]; BW, BH = big.size
    z0, z1, f0, f1 = sc.get("kb", (1.0, 1.12, (0.5, 0.5), (0.5, 0.45)))
    u = tl / sc["dur"]; e = u * u * (3 - 2 * u)
    punch = 1 + 0.05 * (1 - ease(tl / 0.45))
    z = (z0 + (z1 - z0) * e) * punch
    fx = f0[0] + (f1[0] - f0[0]) * e; fy = f0[1] + (f1[1] - f0[1]) * e
    cw = BW / 1.35 / z; ch = BH / 1.35 / z
    x0 = min(max(fx * BW - cw / 2, 0), BW - cw); y0 = min(max(fy * BH - ch / 2, 0), BH - ch)
    fr = big.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    return fr

def fit_frame(sc, tl):
    path = "/home/claude/shorts/arch/" + sc["img"]
    if path not in _FIT:
        im = Image.open(path).convert("RGB")
        s0 = max(W / im.width, H / im.height)
        bgc = im.resize((int(im.width * s0) + 2, int(im.height * s0) + 2), Image.BILINEAR)
        bgc = bgc.crop(((bgc.width - W) // 2, (bgc.height - H) // 2, (bgc.width - W) // 2 + W, (bgc.height - H) // 2 + H))
        bgc = bgc.filter(ImageFilter.GaussianBlur(28))
        bgc = Image.fromarray((np.asarray(bgc).astype(np.float32) * 0.45).astype(np.uint8))
        fw = int(W * 1.25); fg = im.resize((fw, int(im.height * fw / im.width)), Image.LANCZOS)
        _FIT[path] = (bgc, fg)
    bgc, fg = _FIT[path]
    z0, z1, f0, f1 = sc.get("kb", (1.0, 1.1, (0.5, 0.5), (0.5, 0.5)))
    u = tl / sc["dur"]; e = u * u * (3 - 2 * u)
    z = (z0 + (z1 - z0) * e) * (1 + 0.04 * (1 - ease(tl / 0.45)))
    fx = f0[0] + (f1[0] - f0[0]) * e
    tw = int(W * 0.96 * z); th = int(fg.height * tw / fg.width)
    frg = fg.resize((tw, th), Image.BILINEAR)
    out = bgc.copy()
    fy = f0[1] + (f1[1] - f0[1]) * e
    x = int(W / 2 - fx * tw); x = min(max(x, W - tw - 30), 30) if tw > W - 60 else (W - tw) // 2
    y = int(640 - fy * th)
    if th > 1000: y = min(max(y, 1000 - th), 250)
    sh = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([20, 20, tw + 20, th + 20], fill=(0, 0, 0, 160))
    out.paste(sh.filter(ImageFilter.GaussianBlur(14)), (x - 14, y - 6), sh.filter(ImageFilter.GaussianBlur(14)))
    out.paste(frg, (x, y))
    return out

def cap_layer(text, acc):
    lay = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font(SANS, 24, "Medium")
    d.text((W - 60, 30), text, font=f, anchor="rm", fill=(235, 228, 215, 210), stroke_width=3, stroke_fill=(0, 0, 0, 170))
    return lay

_SCRIM = None
def scrim(top=False):
    global _SCRIM
    if _SCRIM is None:
        a = np.zeros((H, W), np.float32)
        y = np.arange(H)[:, None]
        a += np.clip((y - 900) / 520, 0, 1) ** 1.2 * 225
        _SCRIM = {False: a.copy()}
        b = a.copy(); b += np.clip((720 - y) / 520, 0, 1) ** 1.2 * 200
        _SCRIM[True] = b
    k = bool(top)
    if isinstance(_SCRIM[k], np.ndarray):
        im = Image.new("RGBA", (W, H), (8, 6, 4, 0)); im.putalpha(Image.fromarray(np.clip(_SCRIM[k], 0, 255).astype(np.uint8)))
        _SCRIM[k] = im
    return _SCRIM[k]

def dust_layer(tl, seed=3):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for i in range(38):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(0, H); sp = rnd.uniform(15, 45); r = rnd.uniform(2, 5)
        x = (x0 + tl * sp * 1.4) % W; y = (y0 - tl * sp) % H
        a = int(90 + 80 * math.sin(tl * 2 + i))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 200, max(0, a)))
    return lay.filter(ImageFilter.GaussianBlur(1.2))

def draw_ill(name, tl, sd, p, zone_cy, small):
    """tl: seconds into scene; sd: scene duration. returns RGBA layer full frame."""
    acc, ink, dim = p["accent"], p["ink"], p["dim"]
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    t = tl / sd; cy = zone_cy
    if name == "emus_run":
        for i in range(4):
            x = -200 + ((tl * 260 + i * 330) % 1500)
            emu(d, x, cy + 120 + (i % 2) * 70, 1.0 - (i % 2) * 0.2, tl * 9 + i, ink if i == 1 else dim)
    elif name == "wheat":
        rnd = random.Random(5)
        for i in range(46):
            x = 60 + i * 21 + rnd.uniform(-6, 6); hgt = rnd.uniform(160, 230); sway = math.sin(tl * 2 + i * 0.4) * 10
            by = cy + 260
            d.line([x*SS, by*SS, (x + sway)*SS, (by - hgt)*SS], fill=(150, 118, 60), width=3*SS)
            for k in range(5):
                yy = by - hgt + k * 14
                d.ellipse([(x + sway - 6)*SS, (yy - 8)*SS, (x + sway + 6)*SS, (yy + 8)*SS], fill=(205, 165, 80))
        for i in range(3):
            x = 1200 - ((tl * 180 + i * 380) % 1500)
            emu(d, x, cy + 60 + i * 30, 0.9, tl * 7 + i, ink)
    elif name == "bullets_many":
        n = int(ease(t * 1.3) * 60)
        for i in range(n):
            r, c = divmod(i, 15)
            bullet(d, 120 + c * 60, cy - 140 + r * 75, 0.8, acc if (i % 7) else ink)
    elif name == "crosshair":
        ex = 540 + math.sin(tl * 2.3) * 220; ey = cy + 60 + math.sin(tl * 3.1) * 40
        emu(d, ex, ey + 80, 1.1, tl * 10, dim)
        cx = 540 + math.sin(tl * 2.3 - 0.9) * 200; cyy = cy - 10 + math.sin(tl * 3.1 - 0.7) * 50
        R = 170
        d.ellipse([(cx - R)*SS, (cyy - R)*SS, (cx + R)*SS, (cyy + R)*SS], outline=acc, width=6*SS)
        d.ellipse([(cx - 60)*SS, (cyy - 60)*SS, (cx + 60)*SS, (cyy + 60)*SS], outline=acc, width=3*SS)
        for a, b in (((-R - 40, 0), (-70, 0)), ((70, 0), (R + 40, 0)), ((0, -R - 40), (0, -70)), ((0, 70), (0, R + 40))):
            d.line([(cx + a[0])*SS, (cyy + a[1])*SS, (cx + b[0])*SS, (cyy + b[1])*SS], fill=acc, width=5*SS)
    elif name == "emus_scatter":
        for i in range(7):
            a = i / 7 * 2 * math.pi + 0.3; L = 30 + ease(t * 1.2) * 330
            emu(d, 540 + math.cos(a) * L * 1.1, cy + 80 + math.sin(a) * L * 0.55, 0.75, tl * 12 + i, ink if i % 3 == 0 else dim)
    elif name == "bullets10":
        n = min(10, int(tl / 0.28))
        for i in range(n):
            bullet(d, 130 + (i % 5) * 90, cy - 20 + (i // 5) * 140, 1.3, acc)
        if tl > 3.0:
            a = ease((tl - 3.0) / 0.5)
            d.text((620*SS, (cy - 20)*SS), "=", font=font(ANTON, 150*SS), fill=ink + (int(255*a),))
            emu(d, 820, cy + 60, 0.9, 0, ink)
    elif name == "emu_single":
        emu(d, 470 + tl * 25, cy + 120, 1.6, tl * 6, ink)
    elif name == "dancer_one":
        dancer(d, 540, cy + 170, 1.7, tl * 5, ink)
    elif name == "days":
        f = font(ANTON, 44 * SS)
        for i in range(6):
            x = 105 + i * 150; y = cy - 40
            on = tl > 0.4 + i * 0.4
            col = acc if i < 4 else dim
            d.rounded_rectangle([x*SS, y*SS, (x + 120)*SS, (y + 150)*SS], radius=14*SS, outline=col, width=5*SS,
                                fill=(col + (200,)) if on else None)
            d.text(((x + 60)*SS, (y + 75)*SS), f"{i+1}", font=f, anchor="mm", fill=(20, 10, 10) if on else col)
        dancer(d, 540, cy + 380 - 140, 0.9, tl * 6, ink)
    elif name in ("dancers_few", "dancers_many"):
        if name == "dancers_few":
            for i in range(5):
                if tl > i * 0.35: dancer(d, 140 + i * 200, cy + 120, 0.8, tl * 5 + i, ink if i == 2 else dim)
        else:
            for i in range(39):
                r, c = divmod(i, 13)
                if tl > i * 0.05: dancer(d, 60 + c * 80, cy - 40 + r * 95, 0.36, tl * 6 + i * 0.7, ink if (i * 7) % 5 == 0 else dim)
    elif name == "notes":
        for i in range(9):
            ph = (tl * 0.35 + i / 9) % 1
            x = 140 + (i * 97) % 800 + math.sin(tl * 2 + i) * 20; y = cy + 320 - ph * 560
            a = int(255 * math.sin(ph * math.pi))
            c = (acc if i % 2 else ink) + (a,)
            d.ellipse([(x - 26)*SS, (y - 18)*SS, (x + 26)*SS, (y + 18)*SS], fill=c)
            d.line([(x + 22)*SS, y*SS, (x + 22)*SS, (y - 100)*SS], fill=c, width=7*SS)
            d.line([(x + 22)*SS, (y - 100)*SS, (x + 58)*SS, (y - 70)*SS], fill=c, width=7*SS)
    elif name == "shrine":
        x0, x1, y0, y1 = 330, 750, cy - 200, cy + 300
        d.rectangle([x0*SS, (y0 + 140)*SS, x1*SS, y1*SS], fill=dim)
        d.polygon([(x0 - 40)*SS, (y0 + 150)*SS, 540*SS, (y0 - 20)*SS, (x1 + 40)*SS, (y0 + 150)*SS], fill=dim)
        d.rectangle([530*SS, (y0 - 110)*SS, 550*SS, (y0 - 20)*SS], fill=dim)
        d.rectangle([505*SS, (y0 - 85)*SS, 575*SS, (y0 - 67)*SS], fill=dim)
        g = 0.6 + 0.4 * math.sin(tl * 4)
        d.rounded_rectangle([480*SS, (y1 - 200)*SS, 600*SS, y1*SS], radius=60*SS, fill=tuple(int(c * g) for c in acc))
    elif name == "question":
        s = 1 + 0.04 * math.sin(tl * 3)
        f = font(ANTON, int(460 * s) * SS)
        d.text((540*SS, (cy + 60)*SS), "?", font=f, anchor="mm", fill=acc)
    elif name == "compass":
        compass(d, 540, cy + 40, 300, tl * 0.25, acc, ink)
    elif name in ("map_draw", "map_draw2", "parchment", "third"):
        tt = t if name in ("map_draw", "map_draw2") else 1.0
        P = portolan(lay, d, tt, acc, ink, seed=3)
        if name == "map_draw2":
            # highlight the western (American) side with a dashed "source" frame
            a = ease((tl - 1.0) / 0.8)
            if a > 0:
                d.rounded_rectangle([200*SS, 450*SS, 520*SS, 980*SS], radius=20*SS, outline=(200, 60, 40, int(255*a)), width=8*SS)
                d.text((360*SS, 1040*SS), "KOLOMB'UN İZİ?", font=font(SANS, 40*SS, "Bold"), anchor="mm", fill=acc + (int(255*a),))
        if name == "parchment":
            compass(d, 540, 715, 120, tl * 0.3, (120, 80, 40), (240, 220, 180))
        if name == "third":
            a = ease((tl - 1.2) / 1.2)
            if a > 0:
                d.rectangle([420*SS, 380*SS, 960*SS, 1060*SS], fill=p["bg2"] + (int(235 * a),))
                for k in range(0, 680, 30):
                    d.line([420*SS, (380 + k)*SS, 420*SS, (395 + k)*SS], fill=acc + (int(255*a),), width=5*SS)
                d.text((690*SS, 720*SS), "KAYIP", font=font(ANTON, 90*SS), anchor="mm", fill=dim + (int(200*a),))
    elif name == "seal":
        r = 230 * (0.9 + 0.1 * ease(t * 3))
        cx, cyy = 540, cy + 40
        pts = []
        for k in range(48):
            a = k / 48 * 2 * math.pi; rr = r * (1 + 0.04 * math.sin(k * 3.7))
            pts.append(((cx + math.cos(a) * rr)*SS, (cyy + math.sin(a) * rr)*SS))
        d.polygon(pts, fill=(150, 30, 30))
        d.ellipse([(cx - r*0.75)*SS, (cyy - r*0.75)*SS, (cx + r*0.75)*SS, (cyy + r*0.75)*SS], outline=(230, 150, 130), width=5*SS)
        d.text((cx*SS, cyy*SS), "1517", font=font(ANTON, 120*SS), anchor="mm", fill=(240, 190, 170))
    out = lay.resize((W, H), Image.LANCZOS)
    return out

# ---------------- audio ----------------
def make_audio(path, total, root, cuts, sr=44100):
    n = int(total * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(int(root))
    out = np.zeros(n)
    for ratio, amp in ((1, 0.35), (1.5, 0.18), (2, 0.15), (2.4, 0.08), (3, 0.06)):
        f = root * ratio
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.07 * ratio) * t + ratio)
        out += amp * lfo * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t))
    # pulse (heartbeat-like) at 84 bpm
    beat = 60 / 84
    for k in range(int(total / beat)):
        s = int(k * beat * sr); L = int(0.25 * sr)
        if s + L > n: break
        e = np.exp(-np.arange(L) / (0.05 * sr))
        out[s:s + L] += 0.5 * e * np.sin(2 * np.pi * 55 * np.arange(L) / sr)
    # whoosh at cuts
    for c in cuts:
        s = int(max(0, c - 0.35) * sr); L = int(0.7 * sr)
        if s + L > n: L = n - s
        nz = rng.standard_normal(L)
        nz = np.convolve(nz, np.ones(30) / 30, mode="same")
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        out[s:s + L] += 1.2 * nz * env
    fi = int(0.8 * sr); out[:fi] *= np.linspace(0, 1, fi); out[-fi * 2:] *= np.linspace(1, 0, fi * 2)
    out = out / np.max(np.abs(out)) * 0.6
    st = np.stack([out, out], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

# ---------------- render ----------------
def render_video(v, outdir, only_frames=None):
    p = v["palette"]; acc, ink, dim = p["accent"], p["ink"], p["dim"]
    vd = json.load(open("/home/claude/shorts/vo/durs.json")).get(v["slug"])
    if vd:
        for sc, d in zip(v["scenes"], vd): sc["dur"] = round(max(3.5, d + 0.3 + 0.55), 2)
    rng = np.random.default_rng(1)
    bg = np.clip(make_bg(p) + rng.normal(0, 4, (H, W, 1)), 0, 255).astype(np.uint8)
    fk = font(SANS, 38, "Bold"); fh = font(ANTON, 100); fs = font(SERIF_I, 50)
    fbig = font(ANTON, 250); fwm = font(SANS, 30, "Bold")
    total = sum(s["dur"] for s in v["scenes"])
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wm)
    dw.text((90, 150), CHANNEL, font=fwm, fill=acc + (240,), stroke_width=3, stroke_fill=(10, 8, 6, 200))
    dw.line([90, 196, 90 + fwm.getlength(CHANNEL), 196], fill=acc + (160,), width=3)
    os.makedirs(outdir, exist_ok=True)
    parts = []; t0 = 0.0
    for si, sc in enumerate(v["scenes"]):
        hl = wrap(sc["head"], fh, 900)
        f_head = fh if len(hl) <= 3 else font(ANTON, 86)
        hl = wrap(sc["head"], f_head, 900)
        L_k = text_layer([sc["kicker"]], fk, acc, 50)
        L_h = text_layer(hl, f_head, ink, int(f_head.size * 1.12))
        L_s = text_layer(wrap(sc["sub"], fs, 880), fs, dim, 64)
        ky = 1090; hy = ky + 70; sy = hy + L_h.height + 10
        counter = sc.get("counter"); ill = sc.get("ill")
        zone = 640 if (counter and ill) else 720
        nfr = int(round(sc["dur"] * FPS))
        frames = range(nfr) if only_frames is None else [f for f in only_frames.get(si, [])]
        if only_frames is not None and not frames: t0 += sc["dur"]; continue
        if only_frames is None:
            tmp = f"{outdir}/scene{si:02d}.tmp.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                                   "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for fi in frames:
            tl = fi / FPS; gt = t0 + tl
            outa = 1 - ease((tl - (sc["dur"] - 0.3)) / 0.3) if si < len(v["scenes"]) - 1 else 1.0
            if sc.get("img"):
                img = img_frame(sc, tl).convert("RGBA")
                img.alpha_composite(scrim(bool(counter) or bool(ill)))
                img.alpha_composite(dust_layer(tl + si * 7))
                if sc.get("cap"): img.alpha_composite(fade(cap_layer(sc["cap"], acc), ease(tl / 0.6) * outa), (0, 1015))
            else:
                img = Image.fromarray(bg).convert("RGBA")
            if ill:
                il = draw_ill(ill, tl, sc["dur"], p, zone if not counter else 820, bool(counter))
                img.alpha_composite(fade(il, ease(tl / 0.4) * outa))
            if counter:
                a, b, pre, suf = counter
                k = ease(clamp(tl / 1.6)); val = int(a + (b - a) * k)
                s = pre + f"{val:,}".replace(",", ".")
                cl = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); dc = ImageDraw.Draw(cl)
                cyc = 230 if not ill else 200
                dc.text((540, cyc), s, font=fbig, anchor="ms", fill=acc + (255,), stroke_width=10, stroke_fill=(15, 10, 6, 230))
                dc.text((540, cyc + 90), suf.strip(), font=font(SANS, 54, "Bold"), anchor="ms", fill=ink + (255,), stroke_width=6, stroke_fill=(15, 10, 6, 230))
                img.alpha_composite(fade(cl, ease(tl / 0.3) * outa), (0, 300 if ill else 430))
            for L, y, dl in ((L_k, ky, 0.05), (L_h, hy, 0.2), (L_s, sy, 0.7)):
                a = ease((tl - dl) / 0.45) * outa
                if a > 0: img.alpha_composite(fade(L, a), (0, int(y + (1 - ease((tl - dl) / 0.45)) * 40)))
            img.alpha_composite(wm)
            fr = img.convert("RGB"); d = ImageDraw.Draw(fr)
            d.rectangle([0, 0, int(W * gt / total), 8], fill=acc)
            if only_frames is not None:
                fr.save(f"{outdir}/check_s{si}_f{fi}.jpg", quality=88)
            else:
                ff.stdin.write(fr.tobytes())
        if only_frames is None:
            ff.stdin.close()
            if ff.wait() != 0: sys.exit("ffmpeg failed")
            os.rename(tmp, f"{outdir}/scene{si:02d}.mp4"); parts.append(f"{outdir}/scene{si:02d}.mp4")
            print(v["slug"], "scene", si, "done", flush=True)
        t0 += sc["dur"]
    if only_frames is not None: return
    cuts = []; acc_t = 0
    for sc in v["scenes"][:-1]:
        acc_t += sc["dur"]; cuts.append(acc_t)
    mix = build_audio(v["slug"], v["scenes"], v["root"], "/home/claude/shorts/vo", outdir)
    with open(f"{outdir}/list.txt", "w") as f:
        for pth in parts: f.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt", "-c", "copy", f"{outdir}/silent.mp4"], check=True)
    final = f"/home/claude/shorts/out/{v['slug']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{outdir}/silent.mp4", "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final + ".tmp.mp4"], check=True)
    os.rename(final + ".tmp.mp4", final); print("FINAL", final)

if __name__ == "__main__":
    mode = sys.argv[1]
    os.makedirs("/home/claude/shorts/out", exist_ok=True)
    if mode == "check":
        for i, v in enumerate(VIDEOS):
            sel = {si: [int(sc["dur"] * FPS * 0.75)] for si, sc in enumerate(v["scenes"])}
            render_video(v, f"/home/claude/shorts/work/{v['slug']}", only_frames=sel)
    elif mode == "check2":
        from content2 import V2
        for v in V2:
            sel = {si: [int(sc["dur"] * FPS * 0.7)] for si, sc in enumerate(v["scenes"])}
            render_video(v, f"/home/claude/shorts/work/{v['slug']}", only_frames=sel)
    elif mode in ("checkm", "fullm"):
        import importlib
        mod = importlib.import_module(sys.argv[2]); VV = mod.V
        sel_v = VV if len(sys.argv) < 4 else [VV[int(sys.argv[3])]]
        for v in sel_v:
            globals()["CHANNEL"] = v.get("channel", CHANNEL)
            if mode == "checkm":
                sel = {si: [int(sc["dur"] * FPS * 0.7)] for si, sc in enumerate(v["scenes"])}
                render_video(v, f"/home/claude/shorts/work/{v['slug']}", only_frames=sel)
            else:
                render_video(v, f"/home/claude/shorts/work/{v['slug']}")
    elif mode in ("check3", "full3"):
        from content3 import V3
        sel_v = V3 if len(sys.argv) < 3 else [V3[int(sys.argv[2])]]
        for v in sel_v:
            globals()["CHANNEL"] = "KAPANMAYAN DOSYALAR" if v["lang"] == "tr" else "OLD CASE FILES ARCHIVE"
            if mode == "check3":
                sel = {si: [int(sc["dur"] * FPS * 0.7)] for si, sc in enumerate(v["scenes"])}
                render_video(v, f"/home/claude/shorts/work/{v['slug']}", only_frames=sel)
            else:
                render_video(v, f"/home/claude/shorts/work/{v['slug']}")
    elif mode == "full2":
        from content2 import V2
        v = V2[int(sys.argv[2])]
        render_video(v, f"/home/claude/shorts/work/{v['slug']}")
    else:
        idx = int(sys.argv[2]); v = VIDEOS[idx]
        render_video(v, f"/home/claude/shorts/work/{v['slug']}")
