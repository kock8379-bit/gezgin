# Ses tasarımı: seslendirme izi, müzik, konuya özel efektler ve miksaj
import json, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
rng = np.random.default_rng(7)

def bp(x, lo, hi):
    return sosfilt(butter(4, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(4, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, btype="high", fs=SR, output="sos"), x)

def read_wav(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a
def write_wav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
def put(buf, t, x, g=1.0):
    s = int(t * SR)
    if s >= len(buf): return
    e = min(len(buf), s + len(x)); buf[s:e] += x[:e - s] * g

def reverb(x, secs=1.2, mix=0.35):
    L = int(secs * SR); ir = rng.standard_normal(L) * np.exp(-np.arange(L) / (0.25 * SR)); ir = lp(ir, 5000)
    wet = fftconvolve(x, ir)[:len(x)]; wet /= (np.max(np.abs(wet)) + 1e-9)
    return x * (1 - mix) + wet * mix * np.max(np.abs(x))

# ---- efekt üreticileri ----
def gunshot(dist=1.0):
    L = int(1.6 * SR); n = np.arange(L)
    crack = rng.standard_normal(L) * np.exp(-n / (0.012 * SR))
    body = lp(rng.standard_normal(L), 1800) * np.exp(-n / (0.09 * SR)) * 2.5
    thump = np.sin(2 * np.pi * 58 * n / SR) * np.exp(-n / (0.12 * SR)) * 0.9
    x = lp(crack, 6000 / dist) + body + thump
    return reverb(x / np.max(np.abs(x)), 1.4, 0.5)
def tick():
    L = int(0.06 * SR); n = np.arange(L)
    return (np.sin(2 * np.pi * 2600 * n / SR) + 0.5 * np.sin(2 * np.pi * 4100 * n / SR)) * np.exp(-n / (0.008 * SR))
def wind(dur):
    x = lp(rng.standard_normal(int(dur * SR)), 600)
    env = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * np.arange(len(x)) / SR + 1)
    return x * env / np.max(np.abs(x))
def jingle():
    L = int(0.18 * SR); n = np.arange(L)
    x = hp(rng.standard_normal(L), 6000) * np.exp(-n / (0.045 * SR))
    return x / np.max(np.abs(x))
def crowd(dur):
    n = int(dur * SR); x = np.zeros(n)
    for k in range(6):
        v = bp(rng.standard_normal(n), 250 + k * 90, 900 + k * 120)
        am = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(2.5, 6) * np.arange(n) / SR + rng.uniform(0, 6))
        x += v * am
    return x / np.max(np.abs(x))
def bell():
    L = int(4 * SR); n = np.arange(L) / SR; x = np.zeros(L)
    for r, a, d in ((1, 1, 2.5), (2.0, 0.5, 1.6), (2.4, 0.6, 1.2), (3.0, 0.35, 0.9), (4.2, 0.25, 0.6)):
        x += a * np.sin(2 * np.pi * 220 * r * n) * np.exp(-n / d)
    return reverb(x / np.max(np.abs(x)), 2.0, 0.4)
def waves(dur):
    n = int(dur * SR); x = lp(rng.standard_normal(n), 900)
    t = np.arange(n) / SR; env = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 6.5)) ** 2
    return x * env / np.max(np.abs(x))
def quill():
    L = int(rng.uniform(0.08, 0.22) * SR); n = np.arange(L)
    x = bp(rng.standard_normal(L), 2500, 7000) * np.sin(np.pi * n / L) ** 0.5
    return x / np.max(np.abs(x))
def rustle(dur):
    n = int(dur * SR); x = bp(rng.standard_normal(n), 1500, 6000)
    env = np.abs(lp(rng.standard_normal(n), 12)); env /= env.max()
    return x * env ** 2 / np.max(np.abs(x))
def stamp():
    L = int(0.8 * SR); n = np.arange(L)
    x = np.sin(2 * np.pi * 70 * n / SR) * np.exp(-n / (0.06 * SR)) + 0.4 * lp(rng.standard_normal(L), 900) * np.exp(-n / (0.03 * SR))
    return reverb(x / np.max(np.abs(x)), 0.8, 0.3)
def whoosh():
    L = int(0.7 * SR); x = bp(rng.standard_normal(L), 300, 3000)
    return x * np.sin(np.linspace(0, np.pi, L)) ** 2 / np.max(np.abs(x))

def boom():
    L = int(2.5 * SR); n = np.arange(L)
    x = np.sin(2 * np.pi * 42 * n / SR) * np.exp(-n / (0.4 * SR)) + 0.6 * lp(rng.standard_normal(L), 300) * np.exp(-n / (0.25 * SR))
    return reverb(x / np.max(np.abs(x)), 1.8, 0.4)
def rumble(dur):
    x = lp(rng.standard_normal(int(dur * SR)), 120); e = np.linspace(1, 0.2, len(x))
    return x * e / np.max(np.abs(x))
def creak():
    L = int(1.2 * SR); t = np.arange(L) / SR
    f = 180 + 60 * np.sin(2 * np.pi * 1.3 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * t)))
    return bp(x, 150, 1500) * np.sin(np.pi * t / t[-1]) / 2
def shimmer():
    L = int(3 * SR); t = np.arange(L) / SR; x = np.zeros(L)
    for f in (880, 1320, 1760, 2640):
        x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(0.3, 0.8) * t))
    return x * np.sin(np.pi * t / t[-1]) ** 2 / 4
def spark():
    L = int(rng.uniform(0.03, 0.09) * SR); x = hp(rng.standard_normal(L), 2500) * np.exp(-np.arange(L) / (0.01 * SR))
    return x / np.max(np.abs(x))
def fire(dur):
    n = int(dur * SR); x = lp(rng.standard_normal(n), 400) * 0.4
    for k in range(int(dur * 9)):
        p = int(rng.uniform(0, n - 2000)); L = int(rng.uniform(0.005, 0.02) * SR)
        x[p:p + L] += hp(rng.standard_normal(L), 1500) * rng.uniform(0.5, 1.5)
    return x / np.max(np.abs(x))
def music(total, root):
    n = int(total * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for ratio, amp in ((1, 0.35), (1.5, 0.18), (2, 0.15), (2.4, 0.08), (3, 0.06)):
        f = root * ratio; lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * ratio * t + ratio)
        out += amp * lfo * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t))
    beat = 60 / 84
    for k in range(int(total / beat)):
        L = int(0.25 * SR); e = np.exp(-np.arange(L) / (0.05 * SR))
        put(out, k * beat, 0.6 * e * np.sin(2 * np.pi * 55 * np.arange(L) / SR))
    fi = int(0.8 * SR); out[:fi] *= np.linspace(0, 1, fi); out[-2 * fi:] *= np.linspace(1, 0, 2 * fi)
    return out / np.max(np.abs(out))

def sfx_track(slug, starts, durs, total):
    n = int(total * SR); s = np.zeros(n)
    for c in starts[1:]: put(s, c - 0.35, whoosh(), 0.35)
    if slug.startswith("01"):
        put(s, 0, wind(total), 0.10)
        for si, times in ((2, [1.2, 2.0, 3.1]), (3, [1.5, 3.2]), (4, [0.6, 1.1, 1.5, 2.6, 3.9, 5.2]), (5, [0.8, 2.4])):
            for k, tt in enumerate(times):
                if tt < durs[si] - 0.3: put(s, starts[si] + tt, gunshot(1.0 + k % 3), 0.30 / (1 + 0.25 * (k % 3)))
        for i in range(10): put(s, starts[6] + i * 0.28, tick(), 0.18)
    elif slug.startswith("02"):
        for si in range(0, 6):
            beat = 0.5
            for k in range(int(durs[si] / beat)):
                put(s, starts[si] + k * beat + (0.25 if k % 4 == 3 else 0), jingle(), 0.10 + 0.03 * min(si, 4))
        put(s, starts[3], crowd(durs[3] + durs[4]) * np.linspace(0.3, 1, int((durs[3] + durs[4]) * SR)), 0.14)
        put(s, starts[6] + 0.2, bell(), 0.22)
    elif slug.startswith("04"):
        put(s, 0, wind(total), 0.07)
        put(s, starts[1] + 0.8, boom(), 0.55)
        put(s, starts[2], rumble(durs[2]), 0.30)
        put(s, starts[3] + 0.3, creak(), 0.35)
    elif slug.startswith("05"):
        put(s, 0, waves(total), 0.09)
        for si, times in ((0, [0.6, 2.2]), (4, [0.4, 1.3, 2.1, 3.0, 4.2]), (5, [0.8])):
            for k, tt in enumerate(times):
                if tt < durs[si] - 0.3: put(s, starts[si] + tt, gunshot(2.0 + k % 2), 0.32)
    elif slug.startswith("06"):
        put(s, 0, wind(total), 0.06)
        put(s, starts[2] + 0.3, shimmer(), 0.25)
        t = 0.3
        while t < durs[4] - 0.3:
            put(s, starts[4] + t, spark(), 0.22); t += rng.uniform(0.15, 0.6)
        put(s, starts[5], shimmer(), 0.2)
    elif slug.startswith("07"):
        put(s, starts[1], crowd(durs[1] + durs[2]) * 0.6, 0.12)
        put(s, starts[3], fire(durs[3]), 0.28)
        put(s, starts[4] + 0.2, stamp(), 0.45)
    elif slug.startswith("08"):
        for si in (0, 4):
            t = 0.0
            while t < durs[si]:
                put(s, starts[si] + t, tick(), 0.10); t += 1.0
        put(s, starts[1] + 0.3, rustle(2.0), 0.22)
        put(s, starts[3] + 0.2, stamp(), 0.4)
    elif slug.startswith("c"):
        if "somerton" in slug: put(s, 0, waves(total), 0.08)
        if "dyatlov" in slug: put(s, 0, wind(total), 0.16)
        if "axeman" in slug or "lindbergh" in slug:
            for si in (0, 3):
                t = 0.0
                while t < durs[si]: put(s, starts[si] + t, tick(), 0.08); t += 1.0
        put(s, starts[1] + 0.25, boom(), 0.25)
        put(s, starts[-1] + 0.2, stamp(), 0.35)
        if "lizzie" in slug: put(s, starts[5] + 0.2, stamp(), 0.45)
    else:
        put(s, 0, waves(total), 0.12)
        # kalem sesi azaltıldı (kullanıcı isteği 2026-12-09): sadece 1. sahnede 3 kısa, kısık çizik
        for k in range(3):
            put(s, starts[1] + 0.4 + k * 0.45, quill(), 0.04)
        put(s, starts[4] + 0.15, stamp(), 0.45)
        put(s, starts[6] + 0.3, rustle(2.5), 0.25)
    return s

def build_audio(slug, scenes, root, vo_dir, outdir, lead=0.3):
    durs = [sc["dur"] for sc in scenes]; starts = list(np.cumsum([0] + durs[:-1])); total = sum(durs)
    voice = np.zeros(int(total * SR))
    for i in range(len(scenes)):
        put(voice, starts[i] + lead, read_wav(f"{vo_dir}/{slug}_{i}.wav"))
    write_wav(f"{outdir}/voice.wav", voice / np.max(np.abs(voice)) * 0.9)
    write_wav(f"{outdir}/music.wav", music(total, root) * 0.5)
    sx = sfx_track(slug, starts, durs, total); write_wav(f"{outdir}/sfx.wav", sx / max(1, np.max(np.abs(sx))))
    # Miks: müzik seslendirmeye göre kısılır (sidechain), efektler hafif kısılır; sonra -14 LUFS
    fc = ("[1:a]volume=0.55[m];[2:a]volume=1.6[x];[0:a]asplit=3[v][sc1][sc2];"
          "[m][sc1]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[md];"
          "[x][sc2]sidechaincompress=threshold=0.03:ratio=3:attack=10:release=250[xd];"
          "[v][md][xd]amix=inputs=3:normalize=0:weights=1 1 1,"
          "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,pan=stereo|c0=c0|c1=c0[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{outdir}/voice.wav", "-i", f"{outdir}/music.wav", "-i", f"{outdir}/sfx.wav",
                    "-filter_complex", fc, "-map", "[out]", f"{outdir}/mix.wav"], check=True)
    return f"{outdir}/mix.wav"
