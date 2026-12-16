"""Kadir hareket kütüphanesi: bir kez çizilir, sonra her videoda beklemeden kullanılır (tools/video/kadir_ekle.py).

Klipler (30 fps, saydam arka plan, 512×640, her biri 3 ağız durumunda: 0 gülüş, 1 yarı açık, 2 açık):
  gir        4 sn  sağdan yürüyerek gelir, el sallar, durur
  bos        2 sn  bekleme/konuşma döngüsü (nefes, baş sallama)
  bos_kirp   2 sn  aynısı, ortasında göz kırpar
  zipla      2 sn  zıplar ve sol üstü (fotoğrafı) gösterir
  harita_ac  2 sn  haritayı çıkarıp açar
  harita     2 sn  haritayı tutar (döngü)
Bütün döngüler 2 sn'lik ızgaraya oturur: her klip "bos"un başlangıç duruşuyla başlar/biter (harita hariç).
Çıktı: <kare>/<klip>_<agiz>_<kare>.png

Kullanım (render3d.yml arayüzü): python tools/3d/kadir_kutuphane.py kare P BITIS ORNEK  (P: 1,31,…,181 → 7 parça)
Yerel deneme: KARELER=klip_agiz_kare,… (ör. zipla_2_015)
"""
import math
import os
import sys

import bpy

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karakter as K  # noqa: E402

FPS = 30
W, H = 512, 640
KLIPLER = [('gir', 120), ('bos', 60), ('bos_kirp', 60), ('zipla', 60), ('harita_ac', 60), ('harita', 60)]
R_ = math.radians
TAU = 2 * math.pi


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
    tx.image = bpy.data.images.load(os.path.join(KOK, 'tools/3d/kadir_harita_genel.jpg'))
    ton = nt.nodes.new('ShaderNodeMixRGB')   # biraz koyulaştır: ışık altında beyaza kaçmasın
    ton.blend_type = 'MULTIPLY'
    ton.inputs['Fac'].default_value = 1.0
    ton.inputs['Color2'].default_value = (0.72, 0.72, 0.72, 1)
    nt.links.new(tx.outputs['Color'], ton.inputs['Color1'])
    nt.links.new(ton.outputs['Color'], bs.inputs['Base Color'])
    if 'Emission Color' in bs.inputs:
        nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = 0.0
    bs.inputs['Roughness'].default_value = 0.8
    p.data.materials.append(m)
    for s in (-1, 1):
        K.silindir(f'gz_rulo_{s}', (0.46 * s, 0, 0), 0.03, 0.70, K.malzeme('rulo', (0.92, 0.85, 0.68), 0.8), p,
                   don=(R_(90), 0, 0))
    return p


def kur(ornek):
    s = K.sahne_hazirla(W, H, ornek)
    s.render.fps = FPS
    s.render.film_transparent = True
    s.render.image_settings.color_mode = 'RGBA'
    s.render.use_persistent_data = True
    s.cycles.use_adaptive_sampling = True
    bpy.data.objects.get('Plane').is_shadow_catcher = True
    R = K.kur()
    R['harita'] = harita_nesnesi(R['govde'])
    K.kamera((0, -7.5, 1.35), hedef=(0, 0, 1.25), odak=85)
    return s, R


def bos_poz(f):
    """2 sn'de bir tekrarlayan bekleme duruşu (f: döngü içi zaman, sn)."""
    w = TAU / 2.0
    return dict(
        govde_z=0.62 + 0.012 * math.sin(w * f),
        govde_y=R_(1.5 * math.sin(w * f)),
        bas=[R_(3 * math.sin(2 * w * f)), R_(3 * math.sin(w * f)), R_(-8 + 5 * math.sin(w * f))],
        sag=[R_(-4 * (1 + math.sin(2 * w * f)) / 2), R_(-8 - 5 * math.sin(w * f)), 0.0],
        sol=[R_(-4 * (1 + math.sin(2 * w * f + 1)) / 2), R_(8 + 5 * math.sin(w * f)), 0.0],
        x=0.0, z=0.0, don=0.0, adim=0.0, harita=0.0, acil=0.0, kirp=False)


def poz(klip, t):
    """klip içindeki t (sn) için duruş."""
    if klip == 'gir':
        P = bos_poz(t)  # 4 sn = 2 döngü: sonda döngü başına oturur
        yt = 1.2
        if t < yt:
            u = t / yt
            P['x'] = 2.1 * (1 - ease(u))
            P['don'] = R_(-70) * (1 - ease((u - 0.55) / 0.45))
            P['adim'] = 1 - ease((u - 0.75) / 0.25)
        faz = t * TAU * 1.9
        if P['adim'] > 0:
            a = P['adim']
            P['bac'] = (R_(28 * math.sin(faz)) * a, R_(-28 * math.sin(faz)) * a)
            P['sag'] = [R_(-30 * math.sin(faz)) * a, R_(-8), 0]
            P['sol'] = [R_(30 * math.sin(faz)) * a, R_(8), 0]
            P['z'] = 0.05 * abs(math.sin(faz)) * a
        if yt <= t < 3.6:
            k = ease((t - yt) / 0.3) * (1 - ease((t - 3.2) / 0.4))
            S = P['sag']
            P['sag'] = [R_(-10) * k + S[0] * (1 - k), R_(125) * k + S[1] * (1 - k),
                        R_(-10 + 22 * math.sin((t - yt) * TAU * 1.6)) * k]
        if t >= 3.0:
            P['kirp'] = 3.3 <= t < 3.43
        return P
    if klip in ('bos', 'bos_kirp'):
        P = bos_poz(t)
        P['kirp'] = klip == 'bos_kirp' and 1.0 <= t < 1.13
        return P
    if klip == 'zipla':
        P = bos_poz(t)
        u = t - 0.05
        if 0 <= u < 0.45:
            P['z'] += 0.22 * 4 * (u / 0.45) * (1 - u / 0.45)
            P['sol'] = [P['sol'][0], R_(8 + 50 * math.sin(math.pi * u / 0.45)), 0]
        if 0.2 <= u < 1.9:
            k = ease((u - 0.2) / 0.3) * (1 - ease((u - 1.5) / 0.4))
            S = P['sag']
            P['sag'] = [R_(-15) * k + S[0] * (1 - k), R_(140) * k + S[1] * (1 - k), S[2] * (1 - k)]
            P['bas'][2] += R_(-14) * k
            P['bas'][0] += R_(-8) * k
        return P
    if klip in ('harita_ac', 'harita'):
        P = bos_poz(t)
        hk = ease(t / 0.5) if klip == 'harita_ac' else 1.0
        P['harita'] = hk
        P['acil'] = ease((t - 0.25) / 0.55) if klip == 'harita_ac' else 1.0
        S, L = P['sag'], P['sol']
        P['sag'] = [R_(-78) * hk + S[0] * (1 - hk), R_(-14) * hk + S[1] * (1 - hk), 0]
        P['sol'] = [R_(-78) * hk + L[0] * (1 - hk), R_(14) * hk + L[1] * (1 - hk), 0]
        P['bas'][0] += R_(6) * hk
        P['kirp'] = klip == 'harita' and 1.0 <= t < 1.13
        return P
    raise ValueError(klip)


def uygula(R, P, agiz):
    kok, govde, bas = R['kok'], R['govde'], R['bas']
    kok.location = (P['x'], 0, P['z'])
    kok.rotation_euler = (0, 0, P['don'])
    govde.location.z = P['govde_z'] + 0.012 * agiz
    govde.rotation_euler = (0, P['govde_y'], 0)
    bas.rotation_euler = P['bas']
    R['kollar']['sag'].rotation_euler = P['sag']
    R['kollar']['sol'].rotation_euler = P['sol']
    bs, bl = P.get('bac', (0, 0))
    R['bacaklar']['sag'].rotation_euler = (bs, 0, 0)
    R['bacaklar']['sol'].rotation_euler = (bl, 0, 0)
    a = (0.0, 0.5, 1.0)[agiz]
    R['agiz_acik'].scale = (0.055 + 0.01 * a, 0.02, max(0.001, 0.05 * a))
    R['agiz_gulus'].scale = (1, 1, 1) if agiz == 0 else (0.001, 0.001, 0.001)
    for g in R['gozler']:
        g.scale = (1, 1, 0.12 if P['kirp'] else 1)
    hp = R['harita']
    gorun = P['harita'] > 0
    for o in [hp] + list(hp.children):
        o.hide_render = not gorun
    hp.scale = (max(0.03, P['acil']), 1, 1)


def liste():
    L = []
    for klip, n in KLIPLER:
        for agiz in range(3):
            for i in range(n):
                L.append((klip, agiz, i))
    return L


if __name__ == '__main__':
    out = sys.argv[1]
    p = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    ornek = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    os.makedirs(out, exist_ok=True)
    s, R = kur(ornek)
    L = liste()
    if os.environ.get('KARELER'):
        sec = []
        for k in os.environ['KARELER'].split(','):
            kl, ag, i = k.rsplit('_', 2)
            sec.append((kl, int(ag), int(i)))
    else:
        parca = (p - 1) // 30
        adim = math.ceil(len(L) / 7)
        sec = L[parca * adim:(parca + 1) * adim]
    for klip, agiz, i in sec:
        uygula(R, poz(klip, i / FPS), agiz)
        s.frame_set(1)
        s.render.filepath = os.path.join(out, f'{klip}_{agiz}_{i:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', klip, agiz, i, flush=True)
