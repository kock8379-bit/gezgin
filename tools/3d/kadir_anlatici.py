"""Maskot Kadir'i anlatıcı olarak, saydam arka planla çizer (rota videolarının üstüne bindirilir).

Kullanım: python tools/3d/kadir_anlatici.py kare_klasoru P BITIS ORNEK   (render3d.yml arayüzü)
  P: parça başlangıcı (1, 31, …, 181) → toplam kare 7 parçaya eşit bölünür; BITIS yok sayılır.
Veri: KADIR_VERI (varsayılan tools/3d/kadir_rota.json)
  {"fps":30, "w":640, "h":800, "agiz":[0..1 …], "bolum":[sn, …], "harita_t": sn, "harita": "tools/3d/kadir_harita.jpg"}
  bolum: her anlatım bölümünün başladığı an (ilk bölümde yürüyerek gelir ve el sallar, sonrakilerde zıplar ve gösterir)
  harita_t: bu andan sonra haritayı açıp tutar.
Ortam: KARELER=a-b (yerelde deneme için)
"""
import json
import math
import os
import sys

import bpy

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karakter as K  # noqa: E402

V = json.load(open(os.environ.get('KADIR_VERI', os.path.join(KOK, 'tools/3d/kadir_rota.json'))))
FPS = V.get('fps', 30)
AGIZ = V['agiz']
N = len(AGIZ)
BOL = V['bolum']
HT = V.get('harita_t', 1e9)
R_ = math.radians


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def harita_nesnesi(govde):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    p = bpy.context.object
    p.name = 'gz_harita_acik'
    p.parent = govde
    p.location = (0, -0.56, 0.36)
    p.rotation_euler = (R_(82), 0, 0)
    p.dimensions = (0.92, 0.66, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = bpy.data.materials.new('harita_doku')
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(KOK, V.get('harita', 'tools/3d/kadir_harita.jpg')))
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    if 'Emission Color' in bs.inputs:
        nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = 0.12
    bs.inputs['Roughness'].default_value = 0.8
    p.data.materials.append(m)
    # kâğıdın iki yanında rulo
    rulolar = []
    for s in (-1, 1):
        r = K.silindir(f'gz_rulo_{s}', (0.46 * s, 0, 0), 0.03, 0.70, K.malzeme('rulo', (0.92, 0.85, 0.68), 0.8), p,
                       don=(R_(90), 0, 0))
        rulolar.append(r)
    return p


def kur():
    w, h = int(V.get('w', 640)), int(V.get('h', 800))
    s = K.sahne_hazirla(w, h, ORNEK)
    s.render.fps = FPS
    s.render.film_transparent = True
    s.render.image_settings.color_mode = 'RGBA'
    s.render.use_persistent_data = True
    s.cycles.use_adaptive_sampling = True
    z = bpy.data.objects.get('Plane')
    z.is_shadow_catcher = True
    R = K.kur()
    R['harita'] = harita_nesnesi(R['govde'])
    kam = K.kamera((0, -7.5, 1.35), hedef=(0, 0, 1.25), odak=85)
    return s, R, kam


def poz(R, f):
    t = (f - 1) / FPS
    a = AGIZ[f - 1]
    kok, govde, bas = R['kok'], R['govde'], R['bas']
    sag, sol = R['kollar']['sag'], R['kollar']['sol']
    bsag, bsol = R['bacaklar']['sag'], R['bacaklar']['sol']
    # --- varsayılan: nefes + konuşma ---
    x, zk, don = 0.0, 0.0, 0.0
    adim = 0.0          # yürüme salınımı (0..1)
    govde_z = 0.62 + 0.012 * math.sin(t * math.pi) + 0.015 * a
    bas_rot = [R_(4 * math.sin(t * 2.1) * (0.4 + a)), R_(3 * math.sin(t * 1.4)), R_(-8 + 6 * math.sin(t * 0.9))]
    sag_rot = [R_(-6 * a), R_(-8 - 5 * math.sin(t * 1.9)), 0.0]
    sol_rot = [R_(-8 * a), R_(8 + 5 * math.sin(t * 1.7)), 0.0]
    # konuşurken sağ el ara ara jest yapar
    jest = max(0.0, math.sin(t * 1.3)) * a
    sag_rot[0] += R_(-35 * jest)
    sag_rot[1] += R_(-15 * jest)

    # --- açılış: sağdan yürüyerek gelir, sonra el sallar ---
    b0 = BOL[0]
    yt = 1.3
    if t < yt:
        u = t / yt
        x = 2.1 * (1 - ease(u))
        don = R_(-70) * (1 - ease((u - 0.55) / 0.45))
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
    el_bas, el_son = yt, max(yt + 1.6, b0 + 2.4)
    if el_bas <= t < el_son:
        k = ease((t - el_bas) / 0.3) * (1 - ease((t - (el_son - 0.35)) / 0.35))
        sag_rot = [R_(-10) * k + sag_rot[0] * (1 - k), R_(125) * k + sag_rot[1] * (1 - k),
                   R_(-10 + 22 * math.sin((t - el_bas) * 2 * math.pi * 1.6)) * k]

    # --- yeni bölüm: zıplar ve yukarıyı (fotoğrafı) gösterir ---
    for b in BOL[1:]:
        if HT - 0.2 <= b:
            continue
        u = t - (b + 0.05)
        if 0 <= u < 0.45:
            zk += 0.22 * 4 * (u / 0.45) * (1 - u / 0.45)
            sol_rot = [sol_rot[0], R_(8 + 50 * math.sin(math.pi * u / 0.45)), 0]
        if 0.2 <= u < 2.2:
            k = ease((u - 0.2) / 0.3) * (1 - ease((u - 1.85) / 0.35))
            sag_rot = [R_(-15) * k + sag_rot[0] * (1 - k), R_(140) * k + sag_rot[1] * (1 - k), sag_rot[2] * (1 - k)]
            bas_rot[2] += R_(-14) * k
            bas_rot[0] += R_(-8) * k

    # --- kapanış: haritayı açar ve tutar ---
    hk = ease((t - HT) / 0.5)
    hp = R['harita']
    if hk > 0:
        for o in [hp] + list(hp.children):
            o.hide_render = False
        acil = ease((t - HT - 0.25) / 0.55)
        hp.scale = (max(0.03, acil), 1, 1)
        sag_rot = [R_(-78) * hk + sag_rot[0] * (1 - hk), R_(-14) * hk + sag_rot[1] * (1 - hk), 0]
        sol_rot = [R_(-78) * hk + sol_rot[0] * (1 - hk), R_(14) * hk + sol_rot[1] * (1 - hk), 0]
        bas_rot[0] += R_(6) * hk
    else:
        for o in [hp] + list(hp.children):
            o.hide_render = True

    kok.location = (x, 0, zk)
    kok.rotation_euler = (0, 0, don)
    govde.location.z = govde_z
    govde.rotation_euler = (0, R_(1.5 * math.sin(t * 1.3)), 0)
    bas.rotation_euler = bas_rot
    sag.rotation_euler = sag_rot
    sol.rotation_euler = sol_rot
    # ağız ve göz
    R['agiz_acik'].scale = (0.055 + 0.01 * a, 0.02, max(0.001, 0.05 * a))
    R['agiz_gulus'].scale = (1, 1, 1) if a < 0.15 else (0.001, 0.001, 0.001)
    kirp = ((f + 20) % int(FPS * 3.1)) < 4
    for g in R['gozler']:
        g.scale = (1, 1, 0.12 if kirp else 1)


if __name__ == '__main__':
    out = sys.argv[1]
    p = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    ORNEK = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    os.makedirs(out, exist_ok=True)
    s, R, kam = kur()
    i = (p - 1) // 30
    adim_ = math.ceil(N / 7)
    bas_, son_ = i * adim_ + 1, min(N, (i + 1) * adim_)
    if os.environ.get('KARELER'):
        bas_, son_ = [int(v) for v in os.environ['KARELER'].split('-')]
    for f in range(bas_, son_ + 1):
        poz(R, f)
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', f, flush=True)
