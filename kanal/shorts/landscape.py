# 16:9 long-form renderer (Kapanmayan Dosyalar / Old Case Files Archive)
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sound import build_audio
W, H, FPS = 1920, 1080, 30
G = "/usr/share/fonts/truetype/google-fonts/ofl/"
ANTON = G + "anton/Anton-Regular.ttf"; SANS = G + "montserrat/Montserrat[wght].ttf"; SERIF_I = G + "gelasio/Gelasio-Italic[wght].ttf"
def font(p, s, var=None):
    f = ImageFont.truetype(p, s)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
ACC = (214, 64, 52); INK = (244, 238, 230); DIM = (196, 182, 172)
_cache = {}
def load(img):
    if img not in _cache:
        im = Image.open(f"/home/claude/shorts/crimearch/{img}").convert("RGB")
        # sepia-dark grade for consistency
        g = np.asarray(im.convert("L"), dtype=np.float32) / 255
        tone = np.stack([g * 235 + 12, g * 214 + 10, g * 186 + 8], 2)
        im = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8))
        bg = im.resize((W, int(W * im.height / im.width)) if im.width / im.height < W / H else (int(H * im.width / im.height), H))
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.fromarray((np.asarray(bg, dtype=np.float32) * 0.35).astype(np.uint8))
        _cache[img] = (im, bg)
    return _cache[img]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.6 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.8)) ** 2), 0.25, 1)[:, :, None]
GRAD = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), (np.clip((yy - H * 0.52) / (H * 0.48), 0, 1) * 235).astype(np.uint8)]), "RGBA")
def frame(sc, tl, dur, wm):
    if sc.get("img"):
        im, bg = load(sc["img"]); z0, z1, (fx0, fy0), (fx1, fy1) = sc["kb"]; k = tl / dur
        z = z0 + (z1 - z0) * k; fx = fx0 + (fx1 - fx0) * k; fy = fy0 + (fy1 - fy0) * k
        th = int(H * 0.86 * z); tw = int(th * im.width / im.height)
        if tw > W * 0.92 * z: tw = int(W * 0.92 * z); th = int(tw * im.height / im.width)
        fg = im.resize((max(1, tw), max(1, th)), Image.BILINEAR)
        x = int(W / 2 - fx * tw + (0.5 * tw - W / 2) * 0 ); x = int(W / 2 - fx * tw); y = int(H * 0.46 - fy * th)
        if tw <= W: x = (W - tw) // 2 + int((0.5 - fx) * min(tw * 0.2, 200))
        if th <= H * 0.95: y = int(H * 0.46 - th / 2 + (0.5 - fy) * min(th * 0.2, 120))
        base = bg.copy(); base.paste(fg, (x, y))
    else:
        base = Image.new("RGB", (W, H), (20, 12, 12))
    a = np.asarray(base, dtype=np.float32) * VIG
    fr = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); fr.alpha_composite(GRAD)
    d = ImageDraw.Draw(fr)
    if sc.get("big"):
        f = font(ANTON, 230); al = int(255 * ease(tl / 0.5))
        d.text((W // 2, H // 2 - 60), sc["big"], font=f, anchor="mm", fill=ACC + (al,))
    al = ease((tl - 0.15) / 0.5)
    if al > 0:
        fk = font(SANS, 34, "Bold"); sz = 76
        fh = font(ANTON, sz)
        while fh.getlength(sc["head"]) > W - 220 and sz > 40: sz -= 4; fh = font(ANTON, sz)
        d.text((110, H - 250), sc["kicker"], font=fk, fill=ACC + (int(255 * al),))
        d.text((108, H - 205), sc["head"], font=fh, fill=INK + (int(255 * al),), stroke_width=2, stroke_fill=(0, 0, 0, int(160 * al)))
    if sc.get("cap"):
        d.text((W - 50, 46), sc["cap"], font=font(SANS, 22, "Medium"), anchor="rm", fill=(230, 222, 210, 190), stroke_width=2, stroke_fill=(0, 0, 0, 150))
    fr.alpha_composite(wm)
    return fr.convert("RGB")
def render(v):
    slug = v["slug"]; outdir = f"/home/claude/shorts/work/{slug}"; os.makedirs(outdir, exist_ok=True)
    vd = json.load(open("/home/claude/shorts/vo/durs.json"))[slug]
    for sc, d in zip(v["scenes"], vd): sc["dur"] = round(max(3.5, d + 0.3 + 0.7), 2)
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wm); fw = font(SANS, 26, "Bold")
    dw.text((60, 34), v["channel"], font=fw, fill=ACC + (235,)); dw.line([60, 70, 60 + fw.getlength(v["channel"]), 70], fill=ACC + (150,), width=2)
    parts = []
    for si, sc in enumerate(v["scenes"]):
        out = f"{outdir}/scene{si:02d}.mp4"
        if os.path.exists(out): parts.append(out); continue
        n = int(round(sc["dur"] * FPS))
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for i in range(n):
            tl = i / FPS; fr = frame(sc, tl, sc["dur"], wm)
            fade = min(1, tl / 0.4, (sc["dur"] - tl) / 0.4)
            if fade < 1: fr = Image.fromarray((np.asarray(fr, dtype=np.float32) * max(0, fade)).astype(np.uint8))
            p.stdin.write(fr.tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out); parts.append(out)
        print(slug, "scene", si, flush=True)
    mix = build_audio(slug, v["scenes"], v["root"], "/home/claude/shorts/vo", outdir, lead=0.4)
    with open(f"{outdir}/list.txt", "w") as f:
        for p_ in parts: f.write(f"file '{p_}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt", "-c", "copy", f"{outdir}/silent.mp4"], check=True)
    final = f"/home/claude/shorts/out/{slug}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{outdir}/silent.mp4", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", final + ".tmp.mp4"], check=True)
    os.replace(final + ".tmp.mp4", final); print("FINAL", final)
if __name__ == "__main__":
    import importlib
    MOD = os.environ.get("LMOD", "content_jack:JACK").split(":")
    v = getattr(importlib.import_module(MOD[0]), MOD[1])[int(sys.argv[2])]
    if sys.argv[1] == "check":
        vd = json.load(open("/home/claude/shorts/vo/durs.json"))[v["slug"]]
        wm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(wm).text((60, 34), v["channel"], font=font(SANS, 26, "Bold"), fill=ACC + (235,))
        for si in [int(x) for x in sys.argv[3].split(",")]:
            sc = v["scenes"][si]; frame(sc, 2.5, 6, wm).save(f"/tmp/jk_{si}.jpg", quality=85)
    else: render(v)
