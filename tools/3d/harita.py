"""Gezgin 3D harita girişi: gerçek yükseklik verisiyle bölgenin üstünden yere uçuş, iğne düşer.
Kullanım: LAT=.. LON=.. python harita.py <cikti> <ilk_kare> <son_kare> [ornek]
Yükseklik: AWS Terrain Tiles (Mapzen terrarium; SRTM, EU-DEM © Copernicus vb.)
"""
import bpy, bmesh, math, os, sys, io, json, urllib.request
import numpy as np
from mathutils import Vector

out = sys.argv[1]
FR = [int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(int(sys.argv[2]), int(sys.argv[3]) + 1))
SAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 16
LAT, LON = float(os.environ['LAT']), float(os.environ['LON'])
W, H = int(os.environ.get('W', 1080)), int(os.environ.get('H', 1920))
N, Z, T = int(os.environ.get('NK', 165)), 12, 6   # 5.5 sn, zoom 12, 6x6 karo
FR = [f for f in FR if f <= N]
EXAG = float(os.environ.get('EXAG', '1.8'))

# ---------- yükseklik verisi ----------
def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y

VERI = os.environ.get('VERI', '')
if VERI and os.path.exists(f'{VERI}/hm.npy'):
    meta = json.load(open(f'{VERI}/meta.json')); fx, fy, x0, y0 = meta['fx'], meta['fy'], meta['x0'], meta['y0']
    big = np.load(f'{VERI}/hm.npy')
    OSM = json.load(open(f'{VERI}/osm.json')) if os.path.exists(f'{VERI}/osm.json') else []
else:
    OSM = []
    fx, fy = tile_xy(LAT, LON, Z)
    x0, y0 = int(fx) - T // 2, int(fy) - T // 2
    from PIL import Image
    big = np.zeros((T * 256, T * 256), np.float32)
    for j in range(T):
        for i in range(T):
            u = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x0 + i}/{y0 + j}.png'
            im = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())).convert('RGB')).astype(np.float32)
            big[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
# metre/piksel
mpp = 156543.03 * math.cos(math.radians(LAT)) / 2 ** Z
S = 2  # örnekleme adımı
hm = big[::S, ::S]; G = hm.shape[0]; cell = mpp * S
SC = 1 / 100.0  # 1 blender birimi = 100 m
px, py = (fx - x0) * 256, (fy - y0) * 256           # hedefin piksel konumu
cx, cy = px / S, py / S

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.fps = 30
sc.view_settings.view_transform = os.environ.get('VT', 'Standard')
sc.view_settings.exposure = float(os.environ.get('EXP', '-2.4'))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92

# ---------- arazi ağı ----------
me = bpy.data.meshes.new('t'); bm = bmesh.new()
hz = np.where(hm < 0, hm * 0.15, hm)  # deniz tabanını yumuşat
vs = []
for j in range(G):
    row = []
    for i in range(G):
        row.append(bm.verts.new(((i - cx) * cell * SC, (cy - j) * cell * SC, hz[j, i] * SC * EXAG)))
    vs.append(row)
for j in range(G - 1):
    for i in range(G - 1):
        bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]))
uvl = bm.loops.layers.uv.new('UV')
for fc in bm.faces:
    for lp in fc.loops:
        co_ = lp.vert.co
        lp[uvl].uv = ((co_.x / (cell * SC) + cx) / (G - 1), 1 - (cy - co_.y / (cell * SC)) / (G - 1))
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
ter = bpy.data.objects.new('t', me); sc.collection.objects.link(ter)

# ---------- doku: yükseklik renkleri + OSM arazi kullanımı + yollar ----------
from PIL import Image, ImageDraw, ImageFilter
TEX = 4096; SPAN = (G - 1) * S           # dokunun kapsadığı hm pikseli
HCOL = [(-10, (0.20, 0.50, 0.66)), (0, (0.42, 0.62, 0.26)), (120, (0.50, 0.64, 0.24)), (350, (0.66, 0.62, 0.32)),
        (700, (0.70, 0.52, 0.32)), (1200, (0.60, 0.44, 0.32)), (2200, (0.90, 0.86, 0.80))]
def hcol(h):
    xs = np.array([a for a, _ in HCOL], np.float32); out_ = np.zeros(h.shape + (3,), np.float32)
    for c in range(3):
        out_[..., c] = np.interp(h, xs, [b[c] for _, b in HCOL])
    return out_
base = hcol(big[:SPAN, :SPAN])
img = Image.fromarray((np.clip(base, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((TEX, TEX), Image.BICUBIC)
dr = ImageDraw.Draw(img, 'RGBA')
def to_tex(lat, lon):
    gx, gy = tile_xy(lat, lon, Z)
    return ((gx - x0) * 256) / SPAN * TEX, ((gy - y0) * 256) / SPAN * TEX
def srgb(c, a=255): return tuple(int(255 * (v ** (1 / 2.2))) for v in c) + (a,)
LU = {'forest': (0.12, 0.34, 0.10), 'wood': (0.12, 0.34, 0.10), 'scrub': (0.30, 0.44, 0.16), 'heath': (0.40, 0.46, 0.20),
      'grassland': (0.46, 0.62, 0.20), 'meadow': (0.46, 0.62, 0.20), 'grass': (0.46, 0.62, 0.20), 'park': (0.30, 0.55, 0.20),
      'farmland': (0.62, 0.66, 0.26), 'orchard': (0.34, 0.52, 0.16), 'vineyard': (0.44, 0.50, 0.18), 'farmyard': (0.62, 0.54, 0.36),
      'residential': (0.80, 0.64, 0.52), 'commercial': (0.78, 0.62, 0.56), 'retail': (0.78, 0.62, 0.56), 'industrial': (0.66, 0.62, 0.60),
      'water': (0.14, 0.44, 0.64), 'reservoir': (0.14, 0.44, 0.64), 'basin': (0.14, 0.44, 0.64), 'wetland': (0.30, 0.50, 0.42),
      'beach': (0.90, 0.82, 0.60), 'sand': (0.90, 0.82, 0.60), 'bare_rock': (0.70, 0.64, 0.58), 'quarry': (0.74, 0.70, 0.64),
      'cemetery': (0.42, 0.52, 0.30), 'golf_course': (0.40, 0.64, 0.24), 'garden': (0.34, 0.56, 0.22)}
ARCH = (0.80, 0.58, 0.34)
def area_key(t):
    for k in ('landuse', 'natural', 'leisure'):
        if t.get(k) in LU: return t[k]
    return None
order = ['farmland', 'meadow', 'grassland', 'grass', 'orchard', 'vineyard', 'heath', 'scrub', 'forest', 'wood', 'park', 'garden', 'golf_course',
         'cemetery', 'farmyard', 'residential', 'commercial', 'retail', 'industrial', 'quarry', 'beach', 'sand', 'bare_rock', 'wetland', 'water', 'reservoir', 'basin']
areas = sorted([o for o in OSM if area_key(o['t']) and len(o['g']) > 2], key=lambda o: order.index(area_key(o['t'])))
for o in areas:
    dr.polygon([to_tex(a, b) for a, b in o['g']], fill=srgb(LU[area_key(o['t'])], 235))
for o in OSM:   # tarihi alanlar (ören yeri) vurgusu
    t = o['t']
    if (t.get('historic') in ('archaeological_site', 'ruins') or t.get('tourism') == 'attraction') and 'building' not in t and len(o['g']) > 2:
        dr.polygon([to_tex(a, b) for a, b in o['g']], fill=srgb(ARCH, 200))
for o in OSM:
    t = o['t']
    if t.get('waterway'):
        dr.line([to_tex(a, b) for a, b in o['g']], fill=srgb((0.18, 0.48, 0.68)), width=6 if t['waterway'] == 'river' else 3, joint='curve')
RW = {'motorway': 10, 'trunk': 9, 'primary': 8, 'secondary': 7, 'tertiary': 6, 'residential': 4, 'unclassified': 4, 'pedestrian': 4, 'service': 3, 'track': 2}
for o in sorted([o for o in OSM if o['t'].get('highway') in RW], key=lambda o: RW[o['t']['highway']]):
    w_ = RW[o['t']['highway']]
    pts = [to_tex(a, b) for a, b in o['g']]
    if w_ >= 6: dr.line(pts, fill=(150, 110, 80, 255), width=w_ + 3, joint='curve')
    dr.line(pts, fill=(255, 246, 228, 255) if w_ >= 4 else (232, 214, 180, 255), width=w_, joint='curve')
img = img.filter(ImageFilter.SMOOTH)
img.save('/tmp/harita_doku.png')


# malzeme: yüksekliğe göre harita renkleri + kontur çizgileri
m = bpy.data.materials.new('ter'); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
p = n['Principled BSDF']; p.inputs['Roughness'].default_value = 0.85
geo = n.new('ShaderNodeNewGeometry'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sep.inputs[0])
hmax = max(200.0, float(np.percentile(hm, 99.5)))
div = n.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = hmax * SC * EXAG
l.new(sep.outputs['Z'], div.inputs[0])
rp = n.new('ShaderNodeValToRGB'); cr = rp.color_ramp
stops = [(0.0, (0.30, 0.42, 0.18)), (0.15, (0.48, 0.52, 0.24)), (0.40, (0.70, 0.55, 0.32)), (0.70, (0.58, 0.38, 0.26)), (1.0, (0.90, 0.85, 0.78))]
cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
for pos, c in stops[1:-1]:
    e = cr.elements.new(pos); e.color = (*c, 1)
l.new(div.outputs[0], rp.inputs[0])
# kontur: her 100 m'de ince koyu çizgi
cm = n.new('ShaderNodeMath'); cm.operation = 'DIVIDE'; cm.inputs[1].default_value = 100 * SC * EXAG
l.new(sep.outputs['Z'], cm.inputs[0])
fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'; l.new(cm.outputs[0], fr.inputs[0])
d1 = n.new('ShaderNodeMath'); d1.operation = 'LESS_THAN'; d1.inputs[1].default_value = 0.06; l.new(fr.outputs[0], d1.inputs[0])
pos0 = n.new('ShaderNodeMath'); pos0.operation = 'GREATER_THAN'; pos0.inputs[1].default_value = 0.2; l.new(sep.outputs['Z'], pos0.inputs[0])
both = n.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; l.new(d1.outputs[0], both.inputs[0]); l.new(pos0.outputs[0], both.inputs[1])
fac = n.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.18; l.new(both.outputs[0], fac.inputs[0])
mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
l.new(fac.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (0.35, 0.18, 0.10, 1)
ti = n.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load('/tmp/harita_doku.png'); ti.interpolation = 'Cubic'
uvn = n.new('ShaderNodeUVMap'); uvn.uv_map = 'UV'; l.new(uvn.outputs[0], ti.inputs[0])
l.new(ti.outputs[0], mx.inputs[6])
l.new(mx.outputs[2], p.inputs['Base Color'])
me.materials.append(m)

# deniz
bpy.ops.mesh.primitive_plane_add(size=G * cell * SC * 3, location=(0, 0, 0.02))
sea = bpy.context.object; sm = bpy.data.materials.new('sea'); sm.use_nodes = True
sp = sm.node_tree.nodes['Principled BSDF']; sp.inputs['Base Color'].default_value = (0.10, 0.36, 0.48, 1)
sp.inputs['Roughness'].default_value = 0.25; sea.data.materials.append(sm)

# gökyüzü + güneş (öğleden sonra)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree.nodes; wn.clear()
sky = wn.new('ShaderNodeTexSky')
for a, v in (('sun_elevation', math.radians(28)), ('sun_rotation', math.radians(215)), ('altitude', 2000), ('air_density', 1.2), ('dust_density', 1.5)):
    if hasattr(sky, a): setattr(sky, a, v)
bg = wn.new('ShaderNodeBackground'); bg.inputs[1].default_value = 0.20; o = wn.new('ShaderNodeOutputWorld')
w.node_tree.links.new(sky.outputs[0], bg.inputs[0]); w.node_tree.links.new(bg.outputs[0], o.inputs[0])
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 4.0; sun.color = (1.0, 0.86, 0.70); sun.angle = math.radians(2)
so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(58), 0, math.radians(215))

# ---------- binalar (OSM) ----------
def to_xy(lat, lon):
    gx, gy = tile_xy(lat, lon, Z)
    pxx, pyy = (gx - x0) * 256, (gy - y0) * 256
    return (pxx / S - cx) * cell * SC, (cy - pyy / S) * cell * SC
def zat(x, y):
    i = int(round(x / (cell * SC) + cx)); j = int(round(cy - y / (cell * SC)))
    i = min(max(i, 0), G - 1); j = min(max(j, 0), G - 1); return float(hz[j, i]) * SC * EXAG
bm2 = bmesh.new(); nb = 0
for o in OSM:
    t = o['t']
    if 'building' not in t or len(o['g']) < 4: continue
    pts = [to_xy(a, b) for a, b in o['g'][:-1]]
    if len(pts) < 3: continue
    try:
        hgt = float(str(t.get('height', '')).replace('m', '').strip())
    except ValueError:
        lv = t.get('building:levels'); hgt = float(lv) * 3.2 if lv and str(lv).replace('.', '').isdigit() else (9.0 if t.get('historic') else 6.0)
    h_ = hgt * SC * 2.0
    zb = min(zat(x, y) for x, y in pts) - 0.02
    try:
        vb = [bm2.verts.new((x, y, zb)) for x, y in pts]; f = bm2.faces.new(vb)
    except ValueError:
        continue
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm2, geom=[f]); top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm2, verts=top, vec=(0, 0, h_ + (zat(*pts[0]) - zb))); nb += 1
bm2.normal_update()
if nb:
    me2 = bpy.data.meshes.new('b'); bm2.to_mesh(me2); bld = bpy.data.objects.new('b', me2); sc.collection.objects.link(bld)
    bmt = bpy.data.materials.new('bld'); bmt.use_nodes = True; bn = bmt.node_tree.nodes; bl = bmt.node_tree.links
    bp = bn['Principled BSDF']; bp.inputs['Roughness'].default_value = 0.7
    gg = bn.new('ShaderNodeNewGeometry'); sx = bn.new('ShaderNodeSeparateXYZ'); bl.new(gg.outputs['Normal'], sx.inputs[0])
    gt = bn.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.6; bl.new(sx.outputs['Z'], gt.inputs[0])
    mm = bn.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.inputs[6].default_value = (0.92, 0.86, 0.76, 1); mm.inputs[7].default_value = (0.70, 0.28, 0.16, 1)
    bl.new(gt.outputs[0], mm.inputs[0]); bl.new(mm.outputs[2], bp.inputs['Base Color']); me2.materials.append(bmt)
bm2.free(); print('bina', nb, flush=True)

# hedefteki yükseklik
gz = float(hz[int(round(cy)), int(round(cx))]) * SC * EXAG
gz = max(gz, 0.05)

# ---------- iğne (Gezgin kırmızısı) ----------
PIN = (0.75, 0.16, 0.08)
pm = bpy.data.materials.new('pin'); pm.use_nodes = True; pp = pm.node_tree.nodes['Principled BSDF']
pp.inputs['Base Color'].default_value = (*PIN, 1); pp.inputs['Roughness'].default_value = 0.3
pp.inputs['Emission Color'].default_value = (*PIN, 1); pp.inputs['Emission Strength'].default_value = 0.9
wm_ = bpy.data.materials.new('pw'); wm_.use_nodes = True
wm_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.98, 0.93, 0.87, 1)
PS = float(os.environ.get('PS', '1.8'))  # iğne boyu (birim)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=PS * 0.36, location=(0, 0, 0))
head = bpy.context.object; head.data.materials.append(pm); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=PS * 0.26, radius2=0.0, depth=PS * 0.95, location=(0, 0, -PS * 0.50), rotation=(math.pi, 0, 0))
tip = bpy.context.object; tip.data.materials.append(pm); bpy.ops.object.shade_smooth(); tip.parent = head
tip.location = (0, 0, -PS * 0.50)
pin_z = gz + PS * 0.97
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def bounce(t):
    t = min(1, max(0, t))
    if t < 0.6: return (t / 0.6) ** 2
    if t < 0.85: return 1 - 0.12 * math.sin((t - 0.6) / 0.25 * math.pi)
    return 1 - 0.03 * math.sin((t - 0.85) / 0.15 * math.pi)

for f in range(1, N + 1):
    t = (f - 1) / (N - 1)
    d = bounce((t - 0.62) / 0.30)              # 0.62–0.92 arası düşüş
    head.location = (0, 0, pin_z + (1 - d) * 40)
    head.scale = (1, 1, 1) if d > 0 else (0.001, 0.001, 0.001)
    head.keyframe_insert('location', frame=f); head.keyframe_insert('scale', frame=f)

# ---------- kamera ----------
cam = bpy.data.cameras.new('c'); cam.lens = 28; cam.clip_end = 5000
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
tg = bpy.data.objects.new('tg', None); sc.collection.objects.link(tg)
c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
R0, R1 = 260.0, 24.0   # başlangıç/bitiş mesafesi (x100 m)
for f in range(1, N + 1):
    t = (f - 1) / (N - 1)
    e = 1 - (1 - ease(min(1, t / 0.85))) ** 1.6
    dist = R0 * (R1 / R0) ** e
    pitch = math.radians(82 - 30 * e)          # tepeden -> eğik
    yaw = math.radians(float(os.environ.get('YAW', '290')) + 30 * e)           # hafif dönüş
    co.location = (gz * 0 + dist * math.cos(pitch) * math.sin(yaw), dist * math.cos(pitch) * math.cos(yaw), gz + dist * math.sin(pitch))
    tg.location = (0, 0, gz + PS * 0.5 * e)
    co.keyframe_insert('location', frame=f); tg.keyframe_insert('location', frame=f)

sc.frame_start, sc.frame_end = 1, N
for f in FR:
    sc.frame_set(f); sc.render.filepath = f'{out}/k_{f:04d}.jpg'
    bpy.ops.render.render(write_still=True); print('kare', f, flush=True)
