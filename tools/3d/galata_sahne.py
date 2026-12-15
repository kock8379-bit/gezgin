"""Kadir Galata Kulesi'nde: kısa animasyon (render3d.yml arayüzü).

python tools/3d/galata_sahne.py kare_klasoru P BITIS ORNEK   (P: 1, 31, … 181 → kareler 7 parçaya bölünür)
Veri: tools/3d/kadir_galata.json {"fps", "w", "h", "agiz":[…], "bolum":[sn, sn, sn]}
Ortam: KARELER=a-b (yerel deneme)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karakter as K  # noqa: E402
import galata as G  # noqa: E402

V = json.load(open(os.environ.get('GALATA_VERI', os.path.join(KOK, 'tools/3d/kadir_galata.json'))))
FPS = V['fps']
AGIZ = V['agiz']
N = len(AGIZ)
BOL = V['bolum']
TOT = N / FPS
R_ = math.radians
KULE = (0, 6, 0)
KADIR = (0.9, -1.2, 0)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# kamera yolu: (zaman, konum, hedef, odak)
YOL = [
    (0.0, (1.7, -5.6, 1.5), (0.8, -1.2, 1.6), 30),
    (1.6, (1.6, -5.8, 1.6), (0.7, -1.2, 1.9), 28),
    (3.8, (1.9, -6.6, 1.7), (0.0, 6, 7.5), 22),
    (BOL[1] + 0.6, (3.8, -5.0, 3.6), (0.0, 6, 8.5), 24),
    (BOL[2] - 1.0, (-3.6, 0.2, 11.2), (0.0, 6, 11.0), 26),
    (BOL[2] + 2.6, (-3.4, -4.5, 9.0), (0.0, 6, 8.5), 24),
    (TOT - 1.6, (0.6, -10.5, 2.4), (0.2, 4, 6.2), 22),
    (TOT + 1.0, (0.6, -11.0, 2.4), (0.2, 4, 6.2), 22),
]


def kamera_at(t):
    for i in range(len(YOL) - 1):
        t0, p0, h0, o0 = YOL[i]
        t1, p1, h1, o1 = YOL[i + 1]
        if t <= t1 or i == len(YOL) - 2:
            u = ease((t - t0) / (t1 - t0))
            p = Vector(p0).lerp(Vector(p1), u)
            h = Vector(h0).lerp(Vector(h1), u)
            return p, h, o0 + (o1 - o0) * u


def kur(ornek):
    s = K.sahne_hazirla(int(V['w']), int(V['h']), ornek)
    s.render.fps = FPS
    s.render.use_persistent_data = True
    s.cycles.use_adaptive_sampling = True
    G.gokyuzu()
    G.kur_galata(KULE)
    G.cevre()
    for o in list(bpy.data.objects):
        if o.parent is None and (o.name.startswith('ev') or o.name.startswith('agac')):
            o.location.y += KULE[1]
    R = K.kur(KADIR)
    bulutlar = [G.bulut('b1', (-8, 22, 17), 2.0), G.bulut('b2', (8, 26, 20), 2.4), G.bulut('b3', (20, 30, 15), 2.2)]
    martilar = [G.marti(f'm{i}') for i in range(3)]
    kam = K.kamera((0, -6, 1.5))
    return s, R, kam, bulutlar, martilar


def poz(f, R, kam, bulutlar, martilar):
    t = (f - 1) / FPS
    a = AGIZ[f - 1]
    p, h, odak = kamera_at(t)
    kam.location = p
    kam.rotation_euler = (h - p).to_track_quat('-Z', 'Y').to_euler()
    kam.data.lens = odak
    # bulutlar ve martılar
    for i, b in enumerate(bulutlar):
        b.location.x += 0  # konum başlangıçta verildi
        b.location.x = (-8, 8, 20)[i] + 0.35 * t
    for i, m in enumerate(martilar):
        r = 4.6 + 1.2 * i
        w = 0.35 + 0.08 * i
        ang = w * t + i * 2.1
        m.location = (KULE[0] + r * math.cos(ang), KULE[1] + r * math.sin(ang), 13.0 + 1.5 * i + 0.4 * math.sin(t * 1.3 + i))
        m.rotation_euler = (0, R_(-18), ang + math.pi)
        kan = R_(30 * math.sin(t * 2 * math.pi * (2.6 + 0.3 * i)))
        for c in m.children:
            if '_kanat' in c.name:
                c.rotation_euler = (0, kan if c.name.endswith('-1') else -kan, 0)
    # Kadir
    kok, govde, bas = R['kok'], R['govde'], R['bas']
    sag, sol = R['kollar']['sag'], R['kollar']['sol']
    bsag, bsol = R['bacaklar']['sag'], R['bacaklar']['sol']
    x, zk, don, adim = 0.0, 0.0, R_(-8), 0.0
    bas_rot = [R_(4 * math.sin(t * 2.1) * (0.4 + a)), R_(3 * math.sin(t * 1.4)), R_(-6 * math.sin(t * 0.9))]
    sag_rot = [R_(-6 * a), R_(-8 - 5 * math.sin(t * 1.9)), 0.0]
    sol_rot = [R_(-8 * a), R_(8 + 5 * math.sin(t * 1.7)), 0.0]
    yt = 1.2
    if t < yt:
        u = t / yt
        x = 2.0 * (1 - ease(u))
        don = R_(-70) * (1 - ease((u - 0.55) / 0.45)) + R_(-8)
        adim = 1 - ease((u - 0.75) / 0.25)
    faz = t * 2 * math.pi * 1.9
    if adim > 0:
        bsag.rotation_euler = (R_(28 * math.sin(faz)) * adim, 0, 0)
        bsol.rotation_euler = (R_(-28 * math.sin(faz)) * adim, 0, 0)
        sag_rot = [R_(-30 * math.sin(faz)) * adim, R_(-8), 0]
        sol_rot = [R_(30 * math.sin(faz)) * adim, R_(8), 0]
        zk = 0.05 * abs(math.sin(faz)) * adim
    else:
        bsag.rotation_euler = (0, 0, 0)
        bsol.rotation_euler = (0, 0, 0)
    # el sallar, sonra kuleyi gösterip başını kaldırır
    if yt <= t < 2.6:
        k = ease((t - yt) / 0.3) * (1 - ease((t - 2.3) / 0.3))
        sag_rot = [R_(-10) * k + sag_rot[0] * (1 - k), R_(125) * k + sag_rot[1] * (1 - k),
                   R_(-10 + 22 * math.sin((t - yt) * 2 * math.pi * 1.6)) * k]
    if 2.4 <= t < BOL[1] + 1.0:
        k = ease((t - 2.4) / 0.4) * (1 - ease((t - BOL[1] - 0.6) / 0.4))
        sol_rot = [R_(-150) * k + sol_rot[0] * (1 - k), R_(20) * k + sol_rot[1] * (1 - k), 0]
        bas_rot[0] += R_(-18) * k
        zk += 0.12 * 4 * ease((t - 2.4) / 0.4) * (1 - ease((t - 2.4) / 0.4)) * (1 if t < 3.0 else 0)
    # sonda iki kolla el sallar ve zıplar
    son = TOT - 3.2
    if t >= son:
        k = ease((t - son) / 0.4)
        sal = math.sin((t - son) * 2 * math.pi * 1.6)
        sag_rot = [R_(-10) * k, R_(125) * k + sag_rot[1] * (1 - k), R_(22 * sal) * k]
        sol_rot = [R_(-10) * k, R_(-125) * k + sol_rot[1] * (1 - k), R_(-22 * sal) * k]
        u = (t - son - 0.9) % 1.1
        if t > son + 0.9 and u < 0.45:
            zk += 0.2 * 4 * (u / 0.45) * (1 - u / 0.45)
    kok.location = (KADIR[0] + x, KADIR[1], zk)
    kok.rotation_euler = (0, 0, don)
    govde.location.z = 0.62 + 0.012 * math.sin(t * math.pi) + 0.015 * a
    bas.rotation_euler = bas_rot
    sag.rotation_euler = sag_rot
    sol.rotation_euler = sol_rot
    R['agiz_acik'].scale = (0.055 + 0.01 * a, 0.02, max(0.001, 0.05 * a))
    R['agiz_gulus'].scale = (1, 1, 1) if a < 0.15 else (0.001, 0.001, 0.001)
    kirp = ((f + 20) % int(FPS * 3.1)) < 4
    for g in R['gozler']:
        g.scale = (1, 1, 0.12 if kirp else 1)


if __name__ == '__main__':
    out = sys.argv[1]
    p = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    ornek = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    os.makedirs(out, exist_ok=True)
    s, R, kam, bl, ml = kur(ornek)
    i = (p - 1) // 30
    adim_ = math.ceil(N / 7)
    a_, b_ = i * adim_ + 1, min(N, (i + 1) * adim_)
    if os.environ.get('KARELER'):
        a_, b_ = [int(v) for v in os.environ['KARELER'].split('-')]
    for f in range(a_, b_ + 1):
        poz(f, R, kam, bl, ml)
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', f, flush=True)
