"""Gezgin maskotu: minik gezgin çocuk (Blender bpy ile, tamamen kodla kurulur).

Kullanım (önizleme):  python tools/3d/karakter.py cikti_klasoru [ornek]
Başka betikler `kur()` fonksiyonunu çağırıp karakteri sahneye ekleyebilir.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

RENK = {
    'ten': (0.98, 0.74, 0.58),
    'yanak': (0.96, 0.48, 0.42),
    'sac': (0.16, 0.09, 0.05),
    'sapka': (0.48, 0.18, 0.11),     # Gezgin kiremit kırmızısı
    'bant': (0.95, 0.72, 0.25),      # hardal şerit
    'mont': (0.18, 0.42, 0.37),      # Gezgin yeşili
    'pantolon': (0.25, 0.22, 0.30),
    'bot': (0.32, 0.18, 0.10),
    'canta': (0.85, 0.55, 0.22),
    'atki': (0.95, 0.72, 0.25),
    'goz': (0.05, 0.04, 0.04),
    'beyaz': (1, 1, 1),
    'harita': (0.96, 0.90, 0.75),
    'agiz': (0.45, 0.12, 0.10),
}


def malzeme(ad, renk, puruz=0.55, parlak=0.0):
    m = bpy.data.materials.get('gz_' + ad)
    if m:
        return m
    m = bpy.data.materials.new('gz_' + ad)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[c ** 2.2 for c in renk], 1)  # sRGB -> doğrusal
    b.inputs['Roughness'].default_value = puruz
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = parlak if parlak else 0.25
    if ad == 'ten':
        try:
            b.inputs['Subsurface Weight'].default_value = 0.15
            b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        except KeyError:
            pass
    return m


def _ad(o, ad, mat, ebeveyn=None, yumusak=True):
    o.name = ad
    if mat:
        o.data.materials.append(mat)
    if yumusak:
        for p in o.data.polygons:
            p.use_smooth = True
    if ebeveyn:
        o.parent = ebeveyn
    return o


def kure(ad, yer, olcek, mat, ebeveyn=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=yer)
    o = bpy.context.object
    o.scale = olcek
    return _ad(o, ad, mat, ebeveyn)


def silindir(ad, yer, r, d, mat, ebeveyn=None, don=(0, 0, 0), ver=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=ver, radius=r, depth=d, location=yer, rotation=don)
    o = bpy.context.object
    return _ad(o, ad, mat, ebeveyn)


def kapsul(ad, yer, r, boy, mat, ebeveyn=None, don=(0, 0, 0)):
    """Yuvarlatılmış silindir (kol, bacak, gövde)."""
    silindir(ad, yer, r, boy, mat, ebeveyn, don)
    o = bpy.context.object
    m = o.modifiers.new('yumusat', 'BEVEL')
    m.width = r * 0.95
    m.segments = 8
    m.limit_method = 'NONE'
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o


def bos(ad, yer=(0, 0, 0), ebeveyn=None):
    o = bpy.data.objects.new(ad, None)
    bpy.context.collection.objects.link(o)
    o.location = yer
    if ebeveyn:
        o.parent = ebeveyn
    return o


def kur(konum=(0, 0, 0)):
    """Karakteri kurar; hareket için kullanılan boş nesneleri sözlük olarak döndürür."""
    M = {k: malzeme(k, v, 0.35 if k in ('goz', 'bot') else 0.6) for k, v in RENK.items()}
    kok = bos('gz_kok', konum)
    govde_k = bos('gz_govde', (0, 0, 0.62), kok)          # zıplama/eğilme
    bas_k = bos('gz_bas', (0, 0, 0.62), govde_k)          # baş dönmesi (boyun noktası)

    # --- gövde (mont) ---
    g = kapsul('gz_mont', (0, 0, 0.30), 0.30, 0.62, M['mont'], govde_k)
    g.scale = (1.0, 0.82, 1.0)
    # fermuar şeridi
    f = silindir('gz_fermuar', (0, -0.245, 0.30), 0.018, 0.46, M['bant'], govde_k)
    # atkı
    a = bpy.ops.mesh.primitive_torus_add(major_radius=0.21, minor_radius=0.075, location=(0, 0, 0.58))
    a = _ad(bpy.context.object, 'gz_atki', M['atki'], govde_k)
    a.scale = (1.0, 0.9, 1.0)
    uc = kapsul('gz_atki_uc', (0.12, -0.20, 0.42), 0.055, 0.26, M['atki'], govde_k, don=(0.25, 0.3, 0))

    # --- çanta (arkada) ---
    c = bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.30, 0.34))
    c = _ad(bpy.context.object, 'gz_canta', M['canta'], govde_k)
    c.scale = (0.42, 0.22, 0.48)
    bv = c.modifiers.new('b', 'BEVEL'); bv.width = 0.08; bv.segments = 6
    kapak = bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.33, 0.52))
    kapak = _ad(bpy.context.object, 'gz_canta_kapak', M['bot'], govde_k)
    kapak.scale = (0.44, 0.25, 0.12)
    bv = kapak.modifiers.new('b', 'BEVEL'); bv.width = 0.04; bv.segments = 4
    # çantadan çıkan rulo harita
    silindir('gz_harita', (0.0, 0.30, 0.72), 0.055, 0.5, M['harita'], govde_k, don=(0, math.radians(90), math.radians(10)))

    # --- kollar (omuz noktasından döner) ---
    kollar = {}
    for s, ad in ((1, 'sol'), (-1, 'sag')):
        omuz = bos(f'gz_omuz_{ad}', (0.31 * s, 0, 0.50), govde_k)
        kol = kapsul(f'gz_kol_{ad}', (0.04 * s, 0, -0.17), 0.085, 0.36, M['mont'], omuz, don=(0, math.radians(-12 * s), 0))
        el = kure(f'gz_el_{ad}', (0.08 * s, 0, -0.38), (0.085, 0.085, 0.085), M['ten'], omuz)
        kollar[ad] = omuz

    # --- bacaklar (kalça noktasından döner) ---
    bacaklar = {}
    for s, ad in ((1, 'sol'), (-1, 'sag')):
        kalca = bos(f'gz_kalca_{ad}', (0.13 * s, 0, 0.62), kok)
        bacak = kapsul(f'gz_bacak_{ad}', (0, 0, -0.24), 0.1, 0.48, M['pantolon'], kalca)
        bot = kure(f'gz_bot_{ad}', (0, -0.05, -0.52), (0.12, 0.17, 0.08), M['bot'], kalca)
        bacaklar[ad] = kalca

    # --- baş ---
    bas = kure('gz_kafa', (0, 0, 0.42), (0.40, 0.37, 0.38), M['ten'], bas_k, seg=64)
    for s in (1, -1):
        kure('gz_kulak', (0.38 * s, 0.02, 0.40), (0.06, 0.04, 0.08), M['ten'], bas_k)
    # saç (başın üst-arka kısmı) + perçem
    sac = kure('gz_sac', (0, 0.04, 0.50), (0.415, 0.39, 0.34), M['sac'], bas_k, seg=64)
    percem = kure('gz_percem', (0.10, -0.30, 0.62), (0.16, 0.08, 0.07), M['sac'], bas_k)
    percem.rotation_euler = (0, 0, math.radians(-20))
    # gözler (büyük, parlak)
    gozler = []
    for s, ad in ((1, 'sol'), (-1, 'sag')):
        gk = bos(f'gz_goz_{ad}', (0.135 * s, -0.315, 0.43), bas_k)
        g1 = kure(f'gz_gozbebek_{ad}', (0, 0, 0), (0.075, 0.035, 0.095), M['goz'], gk)
        kure(f'gz_parilti_{ad}', (0.022, -0.03, 0.035), (0.026, 0.012, 0.026), M['beyaz'], gk)
        kure(f'gz_parilti2_{ad}', (-0.015, -0.022, -0.025), (0.009, 0.006, 0.009), M['beyaz'], gk)
        gozler.append(gk)
        # yanak
        y = kure(f'gz_yanak_{ad}', (0.22 * s, -0.27, 0.31), (0.06, 0.02, 0.035), M['yanak'], bas_k)
        # kaş
        k = kapsul(f'gz_kas_{ad}', (0.135 * s, -0.33, 0.56), 0.012, 0.09, M['sac'], bas_k, don=(0, math.radians(90), math.radians(-8 * s)))
    # burun
    kure('gz_burun', (0, -0.37, 0.35), (0.035, 0.03, 0.03), M['ten'], bas_k)
    # ağız: iki şekil (kapalı gülümseme + açık), konuşurken açık olanın ölçeği değişir
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.011, location=(0, -0.345, 0.27),
                                     rotation=(math.radians(90), 0, 0))
    gul = _ad(bpy.context.object, 'gz_agiz_gulus', M['agiz'], bas_k)
    # alt yarısını bırak (gülümseme yayı)
    bpy.context.view_layer.objects.active = gul
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in gul.data.vertices:
        v.select = v.co.y > 0.005
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
    acik = kure('gz_agiz_acik', (0, -0.34, 0.255), (0.055, 0.02, 0.045), M['agiz'], bas_k)
    acik.scale = (0.055, 0.02, 0.001)  # başta kapalı

    # --- şapka (geniş kenarlı gezgin şapkası) ---
    sk = bos('gz_sapka_k', (0, 0, 0.66), bas_k)
    kenar = silindir('gz_sapka_kenar', (0, 0, 0), 0.52, 0.035, M['sapka'], sk, ver=64)
    bv = kenar.modifiers.new('b', 'BEVEL'); bv.width = 0.015; bv.segments = 3
    tepe = kure('gz_sapka_tepe', (0, 0, 0.08), (0.33, 0.31, 0.2), M['sapka'], sk, seg=64)
    bant = silindir('gz_sapka_bant', (0, 0, 0.045), 0.325, 0.055, M['bant'], sk, ver=64)
    sk.rotation_euler = (math.radians(-6), math.radians(4), 0)

    return dict(kok=kok, govde=govde_k, bas=bas_k, kollar=kollar, bacaklar=bacaklar,
                gozler=gozler, agiz_acik=acik, agiz_gulus=gul, sapka=sk)


def sahne_hazirla(w=1080, h=1080, ornek=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = ornek
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    # dünya: sıcak gökyüzü
    w_ = bpy.data.worlds.new('dunya'); s.world = w_; w_.use_nodes = True
    bg = w_.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.55, 0.70, 0.85, 1)
    bg.inputs['Strength'].default_value = 0.8
    # zemin
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    z = bpy.context.object
    z.data.materials.append(malzeme('zemin', (0.86, 0.76, 0.60), 0.9))
    # ışıklar
    bpy.ops.object.light_add(type='AREA', location=(-2.5, -3.5, 4.0))
    l = bpy.context.object; l.data.energy = 450; l.data.size = 6
    l.rotation_euler = (math.radians(50), 0, math.radians(-35))
    bpy.ops.object.light_add(type='AREA', location=(3, -1, 2.5))
    l2 = bpy.context.object; l2.data.energy = 200; l2.data.size = 3; l2.data.color = (0.8, 0.9, 1.0)
    l2.rotation_euler = (math.radians(60), 0, math.radians(70))
    bpy.ops.object.light_add(type='AREA', location=(0, 3, 3))
    l3 = bpy.context.object; l3.data.energy = 250; l3.data.size = 2
    l3.rotation_euler = (math.radians(-45), 0, 0)
    return s


def kamera(yer, hedef=(0, 0, 1.15), odak=50):
    bpy.ops.object.camera_add(location=yer)
    k = bpy.context.object
    k.data.lens = odak
    yon = Vector(hedef) - Vector(yer)
    k.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = k
    return k


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/karakter'
    ornek = int(sys.argv[2]) if len(sys.argv) > 2 else 32
    os.makedirs(out, exist_ok=True)
    s = sahne_hazirla(int(os.environ.get('BOY', 900)), int(os.environ.get('BOY', 900)), ornek)
    R = kur()
    R['bas'].rotation_euler = (0, 0, math.radians(8))
    R['kollar']['sol'].rotation_euler = (0, math.radians(8), 0)
    R['kollar']['sag'].rotation_euler = (math.radians(-10), math.radians(125), math.radians(-10))  # el sallama
    for ad, yer in (('on', (0, -4.2, 1.15)), ('ucdortte', (2.6, -3.3, 1.3)), ('yan', (4.2, 0.4, 1.1))):
        k = kamera(yer)
        s.render.filepath = os.path.join(out, f'{ad}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', ad, flush=True)
