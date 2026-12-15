"""Galata Kulesi — Kadir'in dünyasına uygun oyuncak/çizgi film tarzı model.

kur_galata(konum, olcek) kuleyi kurar; cevre(...) etrafına basit Galata evleri, ağaçlar ve zemin koyar.
Önizleme: python tools/3d/galata.py cikti_klasoru [ornek]
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karakter as K  # noqa: E402

R_ = math.radians
TAS = (0.88, 0.79, 0.64)      # kulenin sıcak taş rengi
TAS_KOYU = (0.74, 0.64, 0.50)
CATI = (0.34, 0.38, 0.47)     # kurşun kaplı konik çatı
PENCERE = (0.16, 0.13, 0.13)
ALTIN = (0.92, 0.74, 0.30)


def _pencere(ad, yer, aci, gen, boy, mat, ebeveyn):
    """Kemerli pencere: dikdörtgen + üstte yarım daire. 'aci' kulenin merkezine göre yönü."""
    bos = K.bos(ad, yer, ebeveyn)
    bos.rotation_euler = (0, 0, aci)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    g = bpy.context.object
    g.scale = (gen, 0.12, boy)
    K._ad(g, ad + '_g', mat, bos, yumusak=False)
    bpy.ops.mesh.primitive_cylinder_add(radius=gen / 2, depth=0.12, vertices=24, location=(0, 0, boy / 2),
                                        rotation=(R_(90), 0, 0))
    u = bpy.context.object
    K._ad(u, ad + '_u', mat, bos, yumusak=False)
    return bos


def halka(ad, z, r, kal, mat, ebeveyn):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=kal, major_segments=96, minor_segments=16,
                                     location=(0, 0, z))
    return K._ad(bpy.context.object, ad, mat, ebeveyn)


def kur_galata(konum=(0, 0, 0), olcek=1.0):
    M = dict(tas=K.malzeme('g_tas', TAS, 0.85), koyu=K.malzeme('g_tas_koyu', TAS_KOYU, 0.85),
             cati=K.malzeme('g_cati', CATI, 0.45), pen=K.malzeme('g_pencere', PENCERE, 1.0),
             altin=K.malzeme('g_altin', ALTIN, 0.3, 0.6), demir=K.malzeme('g_demir', (0.2, 0.2, 0.22), 0.5))
    kok = K.bos('galata', konum)
    kok.scale = (olcek, olcek, olcek)
    # kaide ve gövde (yukarı doğru hafif incelen)
    K.silindir('g_kaide', (0, 0, 0.35), 2.45, 0.7, M['koyu'], kok, ver=96)
    bpy.ops.mesh.primitive_cone_add(radius1=2.15, radius2=1.95, depth=9.0, vertices=96, location=(0, 0, 0.7 + 4.5))
    K._ad(bpy.context.object, 'g_govde', M['tas'], kok)
    # taş sıra bantları
    for z in (2.6, 5.0, 7.4):
        r = 2.15 - (z - 0.7) / 9.0 * 0.2
        halka(f'g_bant_{z}', z, r + 0.02, 0.06, M['koyu'], kok)
    # küçük mazgal pencereler, sıra sıra
    for sira, (z, adet, gen, boy) in enumerate(((1.8, 6, 0.32, 0.55), (4.0, 8, 0.3, 0.55), (6.3, 8, 0.3, 0.6))):
        r = 2.15 - (z - 0.7) / 9.0 * 0.2
        for k in range(adet):
            a = 2 * math.pi * (k + 0.5 * (sira % 2)) / adet
            _pencere(f'g_p{sira}_{k}', (r * math.sin(a), -r * math.cos(a), z), a, gen, boy, M['pen'], kok)
    # kapı
    _pencere('g_kapi', (0, -2.2, 0.75), 0, 0.9, 1.1, M['pen'], kok)
    # seyir balkonu (çıkıntılı galeri) — konsollar, döşeme, korkuluk
    zb = 9.75
    for k in range(24):
        a = 2 * math.pi * k / 24
        bpy.ops.mesh.primitive_cone_add(radius1=0.05, radius2=0.16, depth=0.45, vertices=12,
                                        location=(2.0 * math.sin(a), -2.0 * math.cos(a), zb - 0.3))
        K._ad(bpy.context.object, f'g_konsol_{k}', M['koyu'], kok)
    K.silindir('g_balkon', (0, 0, zb), 2.45, 0.14, M['koyu'], kok, ver=96)
    halka('g_korkuluk', zb + 0.55, 2.4, 0.035, M['demir'], kok)
    for k in range(48):
        a = 2 * math.pi * k / 48
        K.silindir(f'g_dikme_{k}', (2.4 * math.sin(a), -2.4 * math.cos(a), zb + 0.3), 0.022, 0.5, M['demir'], kok, ver=8)
    # üst kat: kemerli büyük pencereler
    K.silindir('g_ust', (0, 0, zb + 0.95), 1.92, 1.8, M['tas'], kok, ver=96)
    for k in range(12):
        a = 2 * math.pi * k / 12
        _pencere(f'g_ust_p{k}', (1.93 * math.sin(a), -1.93 * math.cos(a), zb + 0.75), a, 0.48, 0.8, M['pen'], kok)
    halka('g_ust_bant', zb + 1.85, 1.98, 0.09, M['koyu'], kok)
    # konik kurşun çatı + alem
    zc = zb + 1.9
    bpy.ops.mesh.primitive_cone_add(radius1=2.12, radius2=0.0, depth=4.6, vertices=96, location=(0, 0, zc + 2.3))
    cati = K._ad(bpy.context.object, 'g_cati', M['cati'], kok)
    sub = cati.modifiers.get('Subdivision')
    if sub:
        cati.modifiers.remove(sub)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    halka('g_cati_etek', zc + 0.05, 2.08, 0.08, M['cati'], kok)
    K.silindir('g_alem_cubuk', (0, 0, zc + 4.85), 0.03, 0.6, M['altin'], kok, ver=12)
    K.kure('g_alem_top', (0, 0, zc + 4.95), (0.11, 0.11, 0.11), M['altin'], kok)
    return kok


def ev(ad, yer, gen, der, boy, renk, cati_renk=(0.72, 0.30, 0.20), don=0.0):
    e = K.bos(ad, yer)
    e.rotation_euler = (0, 0, don)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, boy / 2))
    g = bpy.context.object
    g.scale = (gen, der, boy)
    K._ad(g, ad + '_g', K.malzeme(ad + 'm', renk, 0.85), e, yumusak=False)
    bv = g.modifiers.new('b', 'BEVEL'); bv.width = 0.04; bv.segments = 2
    # kırma çatı
    bpy.ops.mesh.primitive_cone_add(radius1=0.75, radius2=0.0, depth=0.5, vertices=4, location=(0, 0, boy + 0.25),
                                    rotation=(0, 0, R_(45)))
    c = bpy.context.object
    c.scale = (gen * 1.02, der * 1.02, 1)
    K._ad(c, ad + '_c', K.malzeme(ad + 'cm', cati_renk, 0.7), e, yumusak=False)
    # pencereler (ön yüz)
    pm = K.malzeme(ad + 'pm', (0.95, 0.92, 0.80), 0.5)
    katlar = max(1, int(boy / 1.1))
    for kk in range(katlar):
        for j in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(j * gen * 0.22, -der / 2 - 0.01, 0.75 + kk * 1.05))
            p = bpy.context.object
            p.scale = (gen * 0.16, 0.03, 0.42)
            K._ad(p, f'{ad}_p{kk}{j}', pm, e, yumusak=False)
    return e


def cevre(tohum=7):
    random.seed(tohum)
    renkler = [(0.93, 0.80, 0.62), (0.86, 0.62, 0.50), (0.80, 0.84, 0.74), (0.95, 0.88, 0.72), (0.78, 0.70, 0.82),
               (0.70, 0.80, 0.86), (0.94, 0.72, 0.56)]
    # meydan zemini (taş döşeme rengi)
    z = bpy.data.objects.get('Plane')
    if z:
        z.data.materials[0] = K.malzeme('meydan', (0.56, 0.51, 0.47), 0.95)
    yerler = []
    for k in range(26):
        a = 2 * math.pi * k / 26 + random.uniform(-0.08, 0.08)
        r = random.uniform(5.2, 7.5) if k % 2 else random.uniform(8.0, 11)
        yerler.append((r * math.sin(a), r * math.cos(a), a))
    for k, (x, y, a) in enumerate(yerler):
        if y < -3 and abs(x) < 4.5:      # kameranın önünü boş bırak (Kadir'in durduğu meydan)
            continue
        ev(f'ev{k}', (x, y, 0), random.uniform(1.4, 2.2), random.uniform(1.4, 2.0), random.uniform(2.2, 4.2),
           random.choice(renkler), don=-a)
    yesil = K.malzeme('agac', (0.36, 0.60, 0.38), 0.8)
    govde = K.malzeme('agac_govde', (0.45, 0.30, 0.18), 0.8)
    for x, y in ((-4.4, -2.5), (4.6, -2.0), (-6.5, 2.5), (6.2, 3.5), (-3.2, -5.5), (3.6, -6.2)):
        h = random.uniform(1.6, 2.2)
        K.silindir('agac_govde', (x, y, h * 0.25), 0.08, h * 0.5, govde)
        K.kure('agac', (x, y, h * 0.7), (h * 0.36, h * 0.36, h * 0.44), yesil, seg=24)


def gokyuzu():
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.98 ** 2.2, 0.84 ** 2.2, 0.66 ** 2.2, 1)
    e[1].position = 0.35; e[1].color = (0.50 ** 2.2, 0.72 ** 2.2, 0.92 ** 2.2, 1)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs[0])


def bulut(ad, yer, olcek=1.0):
    m = K.malzeme('bulut', (1, 1, 1), 0.9)
    b = K.bos(ad, yer)
    for dx, dz, r in ((0, 0, 1.0), (0.9, -0.15, 0.75), (-0.9, -0.2, 0.7), (0.4, 0.35, 0.7), (-0.4, 0.3, 0.6)):
        K.kure(ad + '_k', (dx * olcek, 0, dz * olcek), (r * olcek, r * olcek * 0.7, r * olcek * 0.75), m, b, seg=24)
    return b


def marti(ad):
    m = K.malzeme('marti', (0.97, 0.97, 0.97), 0.6)
    b = K.bos(ad)
    for s in (-1, 1):
        kn = K.bos(f'{ad}_kanat{s}', (0, 0, 0), b)
        K.kapsul(f'{ad}_k{s}', (0.22 * s, 0, 0), 0.04, 0.42, m, kn, don=(0, R_(90), 0))
    K.kure(ad + '_g', (0, 0, 0), (0.07, 0.16, 0.07), m, b, seg=16)
    return b


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/galata'
    ornek = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    os.makedirs(out, exist_ok=True)
    boy = int(os.environ.get('BOY', 540))
    s = K.sahne_hazirla(boy, int(boy * 16 / 9), ornek)
    gokyuzu()
    kur_galata((0, 6, 0))
    for o in bpy.data.objects:
        if o.name.startswith('ev') or o.name.startswith('agac'):
            pass
    bpy.context.view_layer.update()
    # evleri kulenin etrafına kaydır
    cevre()
    for o in list(bpy.data.objects):
        if o.parent is None and (o.name.startswith('ev') or o.name.startswith('agac')):
            o.location.y += 6
    R = K.kur((0.9, -1.2, 0))
    R['kollar']['sag'].rotation_euler = (R_(-10), R_(125), R_(-10))
    R['bas'].rotation_euler = (R_(-6), 0, R_(-10))
    bulut('b1', (-6, 22, 17), 2.0)
    bulut('b2', (8, 26, 20), 2.4)
    for i, (yer) in enumerate(((-3, 4, 13), (3.5, 3, 15))):
        mm = marti(f'm{i}'); mm.location = yer; mm.rotation_euler = (0, R_(10), R_(30 * i))
    for ad, yer, hedef, odak in (('genis', (0, -9.5, 2.2), (0, 4, 7.0), 24), ('kadir', (1.8, -5.5, 1.5), (0.5, 2, 4.5), 22)):
        K.kamera(yer, hedef=hedef, odak=odak)
        s.render.filepath = os.path.join(out, f'{ad}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', ad, flush=True)
