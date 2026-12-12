"""Gezgin Shorts üretici: ses + cümleler + fotoğraflar -> dikey video (1080x1920) ve web sürümü (720x1280).
Kullanım: python3 shorts.py ayar.json
ayar.json: {slug, lang, ses, baslik, alt, son, cumleler:[...], fotolar:[dosya,...] (cümle başına bir), kaynak:klasör,
            hareket:{dosya:[cx0,cy0,z0,cx1,cy1,z1]} (isteğe bağlı)}
Son cümle (Gezgin'de keşfet...) son ekranda okunur; ona fotoğraf gerekmez."""
import json, math, os, subprocess, sys, re
from PIL import Image, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
A = json.load(open(sys.argv[1]))
slug, lang = A['slug'], A['lang']
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.environ.get("SHORTS_OUT", "/home/claude/vid/out"), f"{slug}-{lang}")
os.makedirs(OUT + '/cap', exist_ok=True); os.makedirs(OUT + '/scenes', exist_ok=True)
# Gemini TTS seslerinin sonundaki kısa 'tık' sesini temizle
sys.path.insert(0, '/home/claude/repo/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ses_temizle import temizle
_kes = temizle(A['ses'], OUT + '/ses.wav'); A['ses'] = OUT + '/ses.wav'
if _kes: print(f'ses sonundaki {_kes:.2f} sn tık sesi kesildi')
SRC = A['kaynak'].rstrip('/') + '/'
# fotoğraflar "klasör/dosya.jpg" biçiminde birden çok indirmeden gelebilir; tek klasörse "dosya.jpg" de olur
meta = {}
for mf in [SRC + 'meta.json'] + [os.path.join(SRC, d, 'meta.json') for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]:
    if not os.path.exists(mf): continue
    sub = os.path.relpath(os.path.dirname(mf), SRC)
    for m in json.load(open(mf)): meta[m['dosya'] if sub == '.' else f"{sub}/{m['dosya']}"] = m
TXT = {'tr': {'pd': 'Kamu malı', 'photos': 'Fotoğraflar', 'note': 'Kaynak: Wikimedia Commons<br>Bu video CC BY-SA 4.0 lisanslıdır. Seslendirme: Google AI Studio.', 'anon': 'Bilinmeyen fotoğrafçı'},
       'en': {'pd': 'Public domain', 'photos': 'Photos', 'note': 'Source: Wikimedia Commons<br>This video is licensed CC BY-SA 4.0. Voice: Google AI Studio.', 'anon': 'Unknown photographer'}}[lang]

# ---------- 1) ses: konuşma parçaları ----------
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', A['ses']]).decode())
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', A['ses'], '-af', 'silencedetect=noise=-35dB:d=0.28', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = [(a, b) for a, b in zip(ss, se) if a > 0.05 and b < dur - 0.05]
segs = []; t = 0.0
for a, b in sil: segs.append((t, a)); t = b
segs.append((t, dur))
segs = [s for s in segs if s[1] - s[0] > 0.12]
cum = A['cumleler']; N, M = len(cum), len(segs)
assert M >= N, f'Seste {M} parça var, metinde {N} cümle: ses eksik ya da duraklamasız okunmuş'
# ---------- 2) cümleleri parçalara eşle (DP): sürelerin harf sayısıyla orantılı olmasına en yakın bölme ----------
L = [len(c) for c in cum]; tot_l = sum(L); tot_t = sum(b - a for a, b in segs)
exp = [l / tot_l * tot_t for l in L]
INF = 1e18; dp = [[INF] * (M + 1) for _ in range(N + 1)]; bk = [[0] * (M + 1) for _ in range(N + 1)]; dp[0][0] = 0
for i in range(1, N + 1):
    for j in range(i, M - (N - i) + 1):
        for k in range(i - 1, j):
            if dp[i - 1][k] >= INF: continue
            d = sum(b - a for a, b in segs[k:j]); c = dp[i - 1][k] + ((d - exp[i - 1]) / max(exp[i - 1], .5)) ** 2
            if c < dp[i][j]: dp[i][j] = c; bk[i][j] = k
grp = []; j = M
for i in range(N, 0, -1): k = bk[i][j]; grp.append((segs[k][0], segs[j - 1][1])); j = k
grp.reverse()
print('Eşleşme:'); [print(f'  {a:5.2f}-{b:5.2f}  {c[:60]}') for (a, b), c in zip(grp, cum)]

# ---------- 3) zaman çizelgesi ----------
def mid(i):  # i. ve i+1. cümle arasındaki sessizliğin ortası
    return (grp[i][1] + grp[i + 1][0]) / 2
bounds = [0.0] + [mid(i) for i in range(N - 1)]
end_start = bounds[N - 1]; total = max(dur + 0.8, end_start + 6.5); cred_dur = 3.2
# Reklam kuyruğu (isteğe bağlı): {ses: wav, foto: eski fotoğraf (isteğe bağlı), yil}
K = A.get('kuyruk') if A.get('kuyruk') and os.path.exists(A['kuyruk'].get('ses', '')) else None
if K:
    k_dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', K['ses']]).decode())
    k_start, k_end = total, total + 0.35 + k_dur + 0.7
else:
    k_end = total
caps = []
for i in range(N - 1):
    a, b = grp[i]; a = max(0, a - 0.15); b = b + 0.15
    if i == A.get('baslik_cumle', 0):
        caps.append([a, max(a + 1.2, b - 1.45), cum[i]]); caps.append([max(a + 1.2, b - 1.45) + 0.05, b + 0.45, '#TITLE'])
    else: caps.append([a, b, cum[i]])
scenes = []
for i in range(N - 1):
    scenes.append((bounds[i], bounds[i + 1], A['fotolar'][i]))

# ---------- 4) yazılar (Playwright) ----------
P = ([l.split('://', 1)[1] for l in os.popen('env').read().splitlines() if l.lower().startswith('https_proxy=')] or [None])[0]
icon = open(os.path.join(ROOT, 'icon.svg')).read()
seen, rows = [], []
for f in dict.fromkeys(A['fotolar'] + [A.get('son_foto', A['fotolar'][0])]):
    m = meta[f]; who = re.sub(r'^(Photograph|Photographer|Photo)\s*:\s*', '', (m['yazar'] or '').strip())
    if not who or 'Unknown' in who or who.startswith('File:'): who = TXT['anon']
    lic = m['lisans'].replace('Public domain', TXT['pd']).replace('FAL', 'Free Art License')
    if (who, lic) in seen: continue
    seen.append((who, lic)); rows.append(f'<li><b>{who}</b> · {lic}</li>')
if A.get('kuyruk') and A['kuyruk'].get('foto') and A['kuyruk'].get('kredi'):
    kr = A['kuyruk']['kredi']
    if lang == 'en': kr = kr.replace('kamu malı', 'public domain').replace('Fotokrom', 'Photochrom')
    rows.append(f'<li><b>{kr}</b></li>')
HEAD = '''<html><head><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800&family=Figtree:wght@600;700;800&display=swap" rel="stylesheet">
<style>html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Figtree,sans-serif;color:#fff}
.brand{position:absolute;top:96px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:14px;font:800 44px Fraunces,serif;text-shadow:0 2px 12px rgba(0,0,0,.6)}
.cap{position:absolute;left:70px;right:70px;bottom:340px;display:flex;justify-content:center;text-align:center}
.cap span{font-weight:800;font-size:64px;line-height:1.25;letter-spacing:.2px;text-shadow:0 2px 4px rgba(0,0,0,.9),0 0 20px rgba(0,0,0,.7),0 0 48px rgba(0,0,0,.45)}
.cap p{margin:0;text-align:center}
.title{position:absolute;left:0;right:0;top:1090px;padding:46px 0 40px;background:linear-gradient(90deg,rgba(20,8,3,0),rgba(20,8,3,.72) 18%,rgba(20,8,3,.72) 82%,rgba(20,8,3,0));text-align:center;font:800 TSIZEpx/1 Fraunces,serif;letter-spacing:3px;text-shadow:0 6px 30px rgba(0,0,0,.7)}
.title small{display:block;font:700 46px Figtree,sans-serif;letter-spacing:10px;margin-top:22px;opacity:.95}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 90px;gap:34px}
.end .b{font:800 120px/1 Fraunces,serif;text-shadow:0 6px 30px rgba(0,0,0,.6)}
.end .l{font:700 58px/1.3 Figtree,sans-serif;text-shadow:0 3px 16px rgba(0,0,0,.7)}
.end .u{margin-top:30px;font:800 64px Figtree,sans-serif;background:#fbeee0;color:#7a2e1d;padding:18px 44px;border-radius:999px}
.cr{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:0 110px}
.cr h2{font:800 66px Fraunces,serif;margin:0 0 36px}.cr ul{list-style:none;margin:0;padding:0;font:600 40px/1.55 Figtree,sans-serif}
.cr p{font:600 34px/1.45 Figtree,sans-serif;opacity:.85;margin-top:40px}
.ky{position:absolute;left:0;right:0;top:1130px;display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 80px;gap:30px}
.ky .t{font:800 76px/1.2 Fraunces,serif;text-shadow:0 4px 24px rgba(0,0,0,.7)}
.ky .s{font:700 46px/1.3 Figtree,sans-serif;opacity:.95;text-shadow:0 3px 14px rgba(0,0,0,.7)}
.ky .u{margin-top:16px;font:800 60px Figtree,sans-serif;background:#fbeee0;color:#7a2e1d;padding:16px 42px;border-radius:999px}</style></head><body>'''
tsize = 150 if len(A['baslik']) <= 9 else (128 if len(A['baslik']) <= 13 else 104)
HEAD = HEAD.replace('TSIZE', str(tsize))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(proxy={'server': 'http://' + P}) if P else p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, ignore_https_errors=True)
    def shot(body, name):
        pg.set_content(HEAD + body + '</body></html>')
        pg.evaluate("Promise.all(['800 40px Fraunces','800 40px Figtree','700 40px Figtree','600 40px Figtree'].map(f=>document.fonts.load(f))).then(()=>document.fonts.ready)")
        assert pg.evaluate("document.fonts.check('800 40px Fraunces')&&document.fonts.check('800 40px Figtree')"), 'yazı tipi yüklenmedi'
        pg.screenshot(path=f'{OUT}/cap/{name}.png', omit_background=True)
    shot(f'<div class="brand">{icon.replace("<svg ", "<svg width=64 height=64 ")}Gezgin</div>', 'brand')
    for k, (_, _, txt) in enumerate(caps):
        shot(f'<div class="title">{A["baslik"]}<small>{A["alt"]}</small></div>' if txt == '#TITLE' else f'<div class="cap"><p><span>{txt}</span></p></div>', f'c{k:02d}')
    shot(f'<div class="end">{icon.replace("<svg ", "<svg width=210 height=210 ")}<div class="b">Gezgin</div><div class="l">{A["son"]}</div><div class="u">gezginharita.com</div></div>', 'end')
    if K:
        KT = {'tr': ('📷 Aynı noktadan çek', 'Eski fotoğrafın çekildiği yere git,<br>bugünü aynı açıdan yakala'),
              'en': ('📷 Shoot the same spot', 'Go where the old photo was taken,<br>capture today from the same angle')}[lang]
        shot(f'<div class="ky"><div class="t">{KT[0]}</div><div class="s">{KT[1]}</div><div class="u">gezginharita.com</div></div>', 'kuyruk')
    shot(f'<div class="cr"><h2>{TXT["photos"]}</h2><ul>{"".join(rows)}</ul><p>{TXT["note"]}</p></div>', 'credits')
    b.close()

# ---------- 5) sahneler ----------
def cover(name, zm=1.05):
    im = Image.open(SRC + name).convert('RGB'); s = max(W / im.width, H / im.height) * zm
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))
ENDBG = ImageEnhance.Brightness(cover(A.get('son_foto', A['fotolar'][0])).filter(ImageFilter.GaussianBlur(18))).enhance(0.45).convert('RGBA')
CAP = [Image.open(f'{OUT}/cap/c{k:02d}.png').convert('RGBA') for k in range(len(caps))]
BRAND = Image.open(f'{OUT}/cap/brand.png').convert('RGBA'); END = Image.open(f'{OUT}/cap/end.png').convert('RGBA'); CRED = Image.open(f'{OUT}/cap/credits.png').convert('RGBA')
g = Image.new('L', (1, H))
for y in range(H):
    v = int(150 * (1 - y / 360)) if y < 360 else 0
    if y > H - 900: v = max(v, int(170 * ((y - (H - 900)) / 900)))
    g.putpixel((0, y), v)
SHADE = Image.new('RGBA', (W, H), (10, 4, 2, 255)); SHADE.putalpha(g.resize((W, H)))
_c = {}
def src(n):
    if n not in _c: _c[n] = Image.open(SRC + n).convert('RGB')
    return _c[n]
def motion(n, k):
    if n in A.get('hareket', {}): return A['hareket'][n]
    im = src(n); r = im.width / im.height
    if r > 1.2:  # yatay: soldan sağa ya da sağdan sola kay
        return [0.38, 0.5, 1.0, 0.62, 0.48, 1.06] if k % 2 == 0 else [0.62, 0.5, 1.06, 0.40, 0.5, 1.0]
    return [0.5, 0.52, 1.0, 0.5, 0.44, 1.14] if k % 2 == 0 else [0.5, 0.44, 1.14, 0.5, 0.52, 1.02]
ease = lambda u: 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, u)))
def fade(o, al):
    if al >= 1: return o
    o = o.copy(); o.putalpha(o.getchannel('A').point(lambda v: int(v * al))); return o
# 2.5B derinlik (MiDaS small, ONNX): fotoğrafta öndeki nesneler arkadakilerden farklı hızda kayar
try:
    import numpy as np, cv2
    _M = os.path.expanduser('~/.cache/midas-small.onnx')
    if not os.path.exists(_M):
        os.makedirs(os.path.dirname(_M), exist_ok=True); import urllib.request
        urllib.request.urlretrieve('https://github.com/isl-org/MiDaS/releases/download/v2_1/model-small.onnx', _M + '.part'); os.replace(_M + '.part', _M)
    NET = cv2.dnn.readNet(_M); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
except Exception as e:
    print('derinlik kapalı:', e); NET = None
_p = {}
def par(n, k):
    if n not in _p:
        m = motion(n, k); im = np.asarray(src(n)); ih, iw = im.shape[:2]; zmax = max(m[2], m[5])
        s0 = max(W / iw, H / ih) * zmax; S = cv2.resize(im, (int(iw * s0 + 1), int(ih * s0 + 1)), interpolation=cv2.INTER_AREA)
        x = cv2.resize(im, (256, 256))[:, :, :3].astype(np.float32) / 255.; x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        NET.setInput(x.transpose(2, 0, 1)[None].astype(np.float32)); d = NET.forward()[0]
        d = (d - d.min()) / (d.max() - d.min() + 1e-6); d = cv2.GaussianBlur(cv2.resize(d.astype(np.float32), (S.shape[1], S.shape[0])), (0, 0), 9)
        _p[n] = (S, d, zmax)
    return _p[n]
GIRIS = None
if A.get('giris') and NET is not None:
    try:
        from harita3d import Giris
        g_ = A['giris']; GIRIS = Giris(g_['lat'], g_['lon'], g_['ad'], g_['klasor'])
    except Exception as e: print('3B harita girişi yapılamadı:', e)
def frame(k, t):
    a, z, n = scenes[k]; m = motion(n, k); u = ease((t - a) / (z - a))
    cx, cy, zm = [m[i] + (m[i + 3] - m[i]) * u for i in range(3)]
    if k == 0 and GIRIS is not None:
        fr = Image.fromarray(GIRIS.kare((t - a) / (z - a))).convert('RGBA')
    elif NET is not None:
        S, D_, zmax = par(n, k); sh, sw = S.shape[:2]; zr = zm / zmax
        vw, vh = W / zr, H / zr; cxp = min(max(cx * sw, vw / 2), sw - vw / 2); cyp = min(max(cy * sh, vh / 2), sh - vh / 2)
        bx = cxp + (XX - W / 2) / zr; by = cyp + (YY - H / 2) / zr
        dd = cv2.remap(D_, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        yon = 1 if k % 2 == 0 else -1; kk = 1 + 0.07 * u * dd; px = 0.028 * (u - .5) * yon * W * dd
        mx = (cxp + (XX - W / 2) / (zr * kk) - px).astype(np.float32); my = (cyp + (YY - H / 2) / (zr * kk)).astype(np.float32)
        fr = Image.fromarray(cv2.remap(S, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)).convert('RGBA')
    else:
        im = src(n); iw, ih = im.size
        s = max(W / iw, H / ih) * zm; vw, vh = W / s, H / s
        x0 = min(max(cx * iw - vw / 2, 0), iw - vw); y0 = min(max(cy * ih - vh / 2, 0), ih - vh)
        fr = im.transform((W, H), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), resample=Image.BICUBIC).convert('RGBA')
    fr.alpha_composite(SHADE); fr.alpha_composite(BRAND)
    for c, (ca, cz, _) in zip(CAP, caps):
        if ca <= t <= cz: fr.alpha_composite(fade(c, min(1, (t - ca) / .25, (cz - t) / .25)))
    return fr.convert('RGB')
def card(t, a, over, fi):
    fr = ENDBG.copy(); fr.alpha_composite(fade(over, min(1, (t - a) / fi))); return fr.convert('RGB')
plan = [(a, z, (lambda k: lambda t: frame(k, t))(k)) for k, (a, z, _) in enumerate(scenes)]
plan.append((end_start, total, lambda t: card(t, end_start, END, .6)))
if K:
    KY = Image.open(f'{OUT}/cap/kuyruk.png').convert('RGBA')
    FOTO = None
    if K.get('foto') and os.path.exists(K['foto']):
        im = Image.open(K['foto']).convert('RGB'); s_ = min(760 / im.width, 680 / im.height); im = im.resize((int(im.width * s_), int(im.height * s_)), Image.LANCZOS)
        fw, fh = im.width + 36, im.height + 36 + (70 if K.get('yil') else 0)
        pol = Image.new('RGBA', (fw, fh), (251, 238, 224, 255)); pol.paste(im, (18, 18))
        if K.get('yil'):
            from PIL import ImageDraw, ImageFont
            try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)
            except Exception: fnt = ImageFont.load_default()
            d = ImageDraw.Draw(pol); tw = d.textlength(str(K['yil']), font=fnt); d.text(((fw - tw) / 2, fh - 66), str(K['yil']), fill=(122, 46, 29), font=fnt)
        FOTO = pol.rotate(-3, resample=Image.BICUBIC, expand=True)
    def kuyruk(t):
        fr = ENDBG.copy(); u = min(1, (t - k_start) / .35)
        if FOTO:
            y = int(1080 - FOTO.height + 40 * (1 - ease(u))); fr.alpha_composite(fade(FOTO, u), ((W - FOTO.width) // 2, max(120, y)))
        fr.alpha_composite(fade(KY, u)); return fr.convert('RGB')
    plan.append((k_start, k_end, kuyruk))
plan.append((k_end, k_end + cred_dur, lambda t: card(t, k_end, CRED, .4)))
if len(sys.argv) > 2 and sys.argv[2] == 'kareler':
    for t in [float(x) for x in sys.argv[3:]]:
        for a, z, fn in plan:
            if a <= t < z: fn(t).save(f'{OUT}/kare_{t:05.2f}.jpg', quality=88)
    sys.exit()
files = []
for k, (a, z, fn) in enumerate(plan):
    out = f'{OUT}/scenes/s{k:02d}.mp4'; tmp = out + '.part.mp4'; n = round((z - a) * FPS)
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(n): pr.stdin.write(fn(a + f / FPS).tobytes())
    pr.stdin.close(); assert pr.wait() == 0; os.replace(tmp, out); files.append(out)
open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video.mp4'])
name = A.get('dosya', f'gezgin-{slug}-{lang}')
if K:
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', A['ses'], '-i', K['ses'], '-filter_complex',
                           f'[0:a]aformat=sample_rates=48000:channel_layouts=mono,apad=whole_dur={k_start + 0.35:.3f}[a];'
                           '[1:a]aformat=sample_rates=48000:channel_layouts=mono[b];[a][b]concat=n=2:v=0:a=1[o]', '-map', '[o]', OUT + '/ses_k.wav'])
    A['ses'] = OUT + '/ses_k.wav'
def enc(dst, extra):
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/video.mp4', '-i', A['ses'], '-map', '0:v', '-map', '1:a'] + extra +
                          ['-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-17:TP=-1.5:LRA=11,aresample=48000,apad', '-shortest', '-movflags', '+faststart', dst + '.part.mp4']); os.replace(dst + '.part.mp4', dst)
enc(f'{OUT}/{name}-shorts.mp4', ['-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '160k'])
enc(f'{OUT}/{name}-web.mp4', ['-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-maxrate', '1300k', '-bufsize', '2600k', '-c:a', 'aac', '-b:a', '96k'])
tp = [c for c in caps if c[2] == '#TITLE'][0]
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str((tp[0] + tp[1]) / 2), '-i', f'{OUT}/{name}-web.mp4', '-frames:v', '1', '-vf', 'scale=540:960', '-q:v', '4', f'{OUT}/{name}-poster.jpg'])
print('BİTTİ', OUT, round(k_end + cred_dur, 2), 'sn')
