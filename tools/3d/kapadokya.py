"""Kapadokya 3D açılış: prosedürel peri bacaları vadisi, gün batımı, balonlar.
Kullanım: python3 sahne.py <cikti_klasoru> <ilk_kare> <son_kare> [ornek]
"""
import bpy, math, random, sys
from mathutils import Vector, noise

out = sys.argv[1]
FRAMES = [int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(int(sys.argv[2]), int(sys.argv[3]) + 1))
SAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 24
W, H, FPS, N = int(__import__('os').environ.get('W', 720)), int(__import__('os').environ.get('H', 1280)), 30, 210
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMP
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.fps = FPS
sc.render.film_transparent = False
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.view_settings.exposure = float(__import__('os').environ.get('EXP', '0.7'))
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92

# ---------- Gökyüzü (gün batımı) ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
sky = nt.nodes.new('ShaderNodeTexSky')
try:
    sky.sky_type = 'NISHITA'
except Exception:
    pass
SUN_EL, SUN_AZ = math.radians(3.4), math.radians(float(__import__('os').environ.get('AZ','200')))
for a, v in (('sun_elevation', SUN_EL), ('sun_rotation', SUN_AZ), ('altitude', 400), ('air_density', 2.4), ('dust_density', 4.5), ('ozone_density', 2.5)):
    if hasattr(sky, a):
        setattr(sky, a, v)
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 0.32
o = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])

sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 8.5; sun.angle = math.radians(1.5)
sun.color = (1.0, 0.52, 0.26)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.pi / 2 - SUN_EL, 0, SUN_AZ)


# ---------- Malzemeler ----------
def tuff(name, base, dark, scale=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    p = n['Principled BSDF']; p.inputs['Roughness'].default_value = 0.92
    tc = n.new('ShaderNodeTexCoord')
    # yatay katmanlar (tüf tabakaları)
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 0.35; wv.inputs['Distortion'].default_value = 3.0; wv.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'FLOAT'; mix.inputs[0].default_value = 0.9
    l.new(wv.outputs['Fac'], mix.inputs[2]); l.new(nz.outputs['Fac'], mix.inputs[3])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*base, 1)
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[1].position = 0.75
    l.new(mix.outputs[0], ramp.inputs[0]); l.new(ramp.outputs[0], p.inputs['Base Color'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
    l.new(nz.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs[0], p.inputs['Normal'])
    return m


M_TUFF = tuff('tuff', (0.86, 0.55, 0.34), (0.66, 0.38, 0.24))
M_PINK = tuff('pink', (0.90, 0.50, 0.42), (0.70, 0.34, 0.30))
M_CAP = tuff('cap', (0.30, 0.25, 0.22), (0.14, 0.11, 0.10), 14)
M_GROUND = tuff('ground', (0.80, 0.56, 0.36), (0.62, 0.42, 0.27), 2)


def solid(name, col, rough=0.6, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    return m


# ---------- Arazi ----------
def height(x, y):
    h = 0.0
    h += 5.0 * noise.noise(Vector((x * 0.012, y * 0.012, 0.3)))
    h += 1.6 * noise.noise(Vector((x * 0.05, y * 0.05, 1.7)))
    # vadi: x≈0 çevresi alçak, kenarlar sırt
    ax = max(0.0, abs(x) - 38)
    h += min(26.0, 0.02 * ax * ax) * (0.75 + 0.5 * noise.noise(Vector((x * 0.03, y * 0.03, 4.0))))
    if y > 200: h += min(30.0, (y - 200) * 0.25)
    return h


import bmesh
bm = bmesh.new()
R, S = 700, 220
for j in range(S + 1):
    for i in range(S + 1):
        x = -R / 2 + R * i / S; y = -R / 2 + 200 + R * j / S
        bm.verts.new((x, y, height(x, y)))
bm.verts.ensure_lookup_table()
for j in range(S):
    for i in range(S):
        a = j * (S + 1) + i
        bm.faces.new((bm.verts[a], bm.verts[a + 1], bm.verts[a + S + 2], bm.verts[a + S + 1]))
me = bpy.data.meshes.new('terrain'); bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True
ter = bpy.data.objects.new('terrain', me); sc.collection.objects.link(ter); me.materials.append(M_GROUND)


# ---------- Peri bacaları ----------
def chimney(x, y, hgt, r, pink=False, cap=True):
    z0 = height(x, y) - 0.5
    bm = bmesh.new()
    rings, seg = 18, 20
    vs = []
    for k in range(rings + 1):
        t = k / rings
        # gövde: tabanda geniş, yukarı doğru incelen, hafif dalgalı
        rad = r * (0.38 + 0.72 * (1 - t) ** 1.35) * (1 + 0.06 * math.sin(t * 9 + x))
        ring = []
        for s in range(seg):
            a = 2 * math.pi * s / seg
            rr = rad * (1 + 0.09 * noise.noise(Vector((math.cos(a) * 2 + x, math.sin(a) * 2 + y, t * 4))))
            ring.append(bm.verts.new((x + rr * math.cos(a), y + rr * math.sin(a), z0 + hgt * t)))
        vs.append(ring)
    for k in range(rings):
        for s in range(seg):
            bm.faces.new((vs[k][s], vs[k][(s + 1) % seg], vs[k + 1][(s + 1) % seg], vs[k + 1][s]))
    top = bm.verts.new((x, y, z0 + hgt + r * 0.15))
    for s in range(seg):
        bm.faces.new((vs[-1][s], vs[-1][(s + 1) % seg], top))
    me = bpy.data.meshes.new('ch'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new('ch', me); sc.collection.objects.link(ob)
    me.materials.append(M_PINK if pink else M_TUFF)
    if cap:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r * 0.62,
                                             location=(x, y, z0 + hgt + r * 0.12))
        c = bpy.context.object; c.scale = (1.2, 1.1, 0.62); c.data.materials.append(M_CAP)
        bpy.ops.object.shade_smooth()


placed = []
centers = [(random.uniform(-34, 34), random.uniform(5, 170)) for _ in range(22)]
for _ in range(4000):
    if len(placed) >= 120:
        break
    cx, cy = random.choice(centers)
    x = cx + random.gauss(0, 6); y = cy + random.gauss(0, 6)
    if abs(x) > 40 or y < -15:
        continue
    if abs(x - 1.5 * math.sin(((y + 60) / 62) * 2.2)) < 6 and y < 75:
        continue
    r = random.uniform(1.3, 3.0)
    if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 0.3) ** 2 for a, b, c in placed):
        continue
    placed.append((x, y, r))
    hgt = r * random.uniform(3.5, 6.0)
    chimney(x, y, hgt, r, pink=random.random() < 0.3, cap=random.random() < 0.8)

# kümeler hâlinde küçük tepecikler (arka plan doluluğu)
for _ in range(90):
    x = random.choice([-1, 1]) * random.uniform(42, 120); y = random.uniform(0, 260)
    r = random.uniform(3, 7); chimney(x, y, r * random.uniform(1.6, 2.8), r, pink=random.random() < .4, cap=False)


# ---------- Balonlar ----------
def balloon(x, y, z, s, cols):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.0, location=(0, 0, 0))
    b = bpy.context.object
    for v in b.data.vertices:  # damla şekli: alt kısmı daralt
        if v.co.z < 0:
            k = 1 - 0.55 * (-v.co.z) ** 1.3
            v.co.x *= k; v.co.y *= k; v.co.z *= 1.25
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('bal'); m.use_nodes = True; nn = m.node_tree.nodes; ll = m.node_tree.links
    p = nn['Principled BSDF']; p.inputs['Roughness'].default_value = 0.4
    p.inputs['Subsurface Weight'].default_value = 0.0
    tc = nn.new('ShaderNodeTexCoord'); g = nn.new('ShaderNodeTexGradient'); g.gradient_type = 'RADIAL'
    ll.new(tc.outputs['Object'], g.inputs[0])
    mth = nn.new('ShaderNodeMath'); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = 6
    ll.new(g.outputs[0], mth.inputs[0])
    fr = nn.new('ShaderNodeMath'); fr.operation = 'FRACT'; ll.new(mth.outputs[0], fr.inputs[0])
    gt = nn.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    ll.new(fr.outputs[0], gt.inputs[0])
    mx = nn.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*cols[0], 1); mx.inputs[7].default_value = (*cols[1], 1)
    ll.new(gt.outputs[0], mx.inputs[0]); ll.new(mx.outputs[2], p.inputs['Base Color'])
    b.data.materials.append(m)
    bpy.ops.mesh.primitive_cube_add(size=0.32, location=(0, 0, -1.95)); bk = bpy.context.object
    bk.data.materials.append(solid('basket', (0.25, 0.15, 0.08), 0.9))
    bk.parent = b
    b.location = (x, y, z); b.scale = (s, s, s)
    return b


BCOLS = [((0.80, 0.02, 0.02), (0.95, 0.70, 0.0)), ((0.0, 0.12, 0.65), (0.95, 0.85, 0.0)),
         ((0.95, 0.25, 0.0), (0.55, 0.0, 0.30)), ((0.0, 0.45, 0.15), (0.95, 0.75, 0.0)),
         ((0.35, 0.0, 0.55), (0.95, 0.40, 0.0))]
balloons = []
for k, (x, y, z, s) in enumerate([(-14, 60, 30, 2.6), (10, 85, 38, 3.0), (-28, 110, 46, 3.4), (24, 125, 34, 3.2),
                                   (-6, 140, 55, 3.6), (36, 98, 52, 2.8), (-40, 150, 40, 3.0), (3, 42, 22, 2.0)]):
    b = balloon(x, y, z, s, BCOLS[k % len(BCOLS)])
    # yavaş süzülme
    b.keyframe_insert('location', frame=1)
    b.location.z += 1.6; b.location.x += 0.8
    b.keyframe_insert('location', frame=N)
    balloons.append(b)
for b in balloons:
    for fc in (b.animation_data.action.fcurves if hasattr(b.animation_data.action, 'fcurves') else []):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# ---------- Kamera: yukarıdan vadiye iniş ----------
cam = bpy.data.cameras.new('cam'); cam.lens = 24; cam.clip_end = 2000
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
tc = co.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'


def ease(t):
    return t * t * (3 - 2 * t)


for f in range(1, N + 1):
    t = ease(min(1.0, (f - 1) / 179)) + 0.04 * max(0, f - 180) / 30
    co.location = (0.0 + 1.5 * math.sin(t * 2.2), -60 + 62 * t, 95 - 85 * t)
    tgt.location = (0.0, 40 + 50 * t, 0 + 14 * t)
    co.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)

sc.frame_start, sc.frame_end = 1, N
sc.render.filepath = out + '/k_####'
for f in FRAMES:
    sc.frame_set(f)
    sc.render.filepath = f'{out}/k_{f:04d}.jpg'
    bpy.ops.render.render(write_still=True)
    print('kare', f, flush=True)
