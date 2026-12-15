"""Maskot Kadir'in konuştuğu kısa sahne (render3d.yml ile parça parça render edilir).

Kullanım: python tools/3d/kadir_sahne.py kare_klasoru P BITIS ORNEK
  P: render3d'nin parça başlangıcı (1, 31, 61 ... 181). Toplam kare sayısı 7 parçaya eşit bölünür,
  BITIS yok sayılır. Animasyon verisi: tools/3d/kadir_anim.json  {"fps":30,"agiz":[0..1, ...]}
Ortam: W, H (çözünürlük), KADIR_ANIM (başka bir anim dosyası)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import karakter as K  # noqa: E402

ANIM = json.load(open(os.environ.get('KADIR_ANIM', os.path.join(os.path.dirname(__file__), 'kadir_anim.json'))))
FPS = ANIM.get('fps', 30)
AGIZ = ANIM['agiz']
N = len(AGIZ)
PARCA = 7


def arka_plan():
    s = bpy.context.scene
    # gökyüzü: alttan sıcak, üstten mavi gradyan
    w = s.world
    nt = w.node_tree
    nt.nodes.clear()
    co = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.98 ** 2.2, 0.80 ** 2.2, 0.60 ** 2.2, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.45 ** 2.2, 0.66 ** 2.2, 0.88 ** 2.2, 1)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = 1.0
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(co.outputs['Window'], sep.inputs[0])
    nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs[0])
    # zemin rengi: yumuşak toprak
    z = bpy.data.objects.get('Plane')
    if z:
        z.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.80 ** 2.2, 0.68 ** 2.2, 0.50 ** 2.2, 1)
    # arka planda basit tepeler ve ağaçlar
    yesil = K.malzeme('agac', (0.30, 0.55, 0.38), 0.8)
    govde = K.malzeme('agac_govde', (0.45, 0.30, 0.18), 0.8)
    tepe = K.malzeme('tepe', (0.55, 0.72, 0.45), 0.9)
    for x, y, r in ((-6, 14, 7), (5, 16, 8), (14, 20, 9), (-15, 22, 10)):
        K.kure('tepe', (x, y, -r * 0.55), (r, r * 0.7, r), tepe)
    for x, y, h in ((-3.2, 6, 1.6), (3.4, 7, 1.9), (-6, 11, 2.2), (6.5, 12, 2.0), (1.5, 14, 2.3)):
        K.silindir('agac_govde', (x, y, h * 0.25), 0.07, h * 0.5, govde)
        K.kure('agac', (x, y, h * 0.65), (h * 0.33, h * 0.33, h * 0.42), yesil, seg=24)


def animasyon(R, kam):
    def k(o, kare, yol='rotation_euler'):
        o.keyframe_insert(yol, frame=kare)

    sallama_bitis = int(FPS * 2.2)
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        a = AGIZ[f - 1]
        # nefes ve hafif zıplama (konuşurken biraz daha canlı)
        R['govde'].location.z = 0.62 + 0.012 * math.sin(t * 2 * math.pi * 0.5) + 0.02 * a
        k(R['govde'], f, 'location')
        R['govde'].rotation_euler = (0, math.radians(1.5 * math.sin(t * 1.3)), 0)
        k(R['govde'], f)
        # baş: konuşmaya göre hafif sallanma
        R['bas'].rotation_euler = (math.radians(4 * math.sin(t * 2.1) * (0.4 + a)),
                                   math.radians(3 * math.sin(t * 1.4)),
                                   math.radians(6 * math.sin(t * 0.9)))
        k(R['bas'], f)
        # sağ kol: başta el sallar, sonra iner ve konuşurken jest yapar
        if f <= sallama_bitis:
            yuk = min(1, f / (FPS * 0.35))
            R['kollar']['sag'].rotation_euler = (math.radians(-10), math.radians(125 * yuk), math.radians(-10 + 22 * math.sin(t * 2 * math.pi * 1.6) * yuk))
        else:
            ind = min(1, (f - sallama_bitis) / (FPS * 0.4))
            R['kollar']['sag'].rotation_euler = (math.radians(-25 * (1 - ind) - 10 * a), math.radians(125 * (1 - ind) + 20 * ind + 10 * math.sin(t * 2.5)), 0)
        k(R['kollar']['sag'], f)
        R['kollar']['sol'].rotation_euler = (math.radians(-8 * a), math.radians(8 + 6 * math.sin(t * 1.7)), 0)
        k(R['kollar']['sol'], f)
        # ağız
        R['agiz_acik'].scale = (0.055 + 0.01 * a, 0.02, max(0.001, 0.05 * a))
        k(R['agiz_acik'], f, 'scale')
        R['agiz_gulus'].scale = (1, 1, 1) if a < 0.15 else (0.001, 0.001, 0.001)
        k(R['agiz_gulus'], f, 'scale')
        # göz kırpma (yaklaşık her 3 saniyede bir)
        kirp = ((f + 20) % int(FPS * 3.1)) < 4
        for g in R['gozler']:
            g.scale = (1, 1, 0.12 if kirp else 1)
            k(g, f, 'scale')
        # kamera yavaşça yaklaşır
        kam.location = Vector((0.0, -4.3 + 0.5 * (f / N), 1.45))
        k(kam, f, 'location')
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'


def main():
    out = sys.argv[1]
    p = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    ornek = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    os.makedirs(out, exist_ok=True)
    w, h = int(os.environ.get('W', 1080)), int(os.environ.get('H', 1920))
    s = K.sahne_hazirla(w, h, ornek)
    s.render.fps = FPS
    s.cycles.use_adaptive_sampling = True
    s.render.use_persistent_data = True
    arka_plan()
    R = K.kur()
    kam = K.kamera((0, -4.3, 1.45), hedef=(0, 0, 1.3), odak=40)
    kam.rotation_euler = (math.radians(88.5), 0, 0)
    animasyon(R, kam)
    # bu parçanın kareleri: N kare 7 parçaya bölünür
    i = (p - 1) // 30
    adim = math.ceil(N / PARCA)
    bas, son = i * adim + 1, min(N, (i + 1) * adim)
    if os.environ.get('KARELER'):
        bas, son = [int(x) for x in os.environ['KARELER'].split('-')]
    for f in range(bas, son + 1):
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('kare', f, flush=True)


if __name__ == '__main__':
    main()
