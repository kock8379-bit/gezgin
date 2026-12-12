#!/usr/bin/env python3
"""Rota adayları: data.js'teki yerlerden yürünebilir kümeler (en az 3 yer, komşular arası ≤900 m).
Kullanım: python3 tools/rota_aday.py [adet]   → henüz rotası olmayan en iyi kümeleri yazar."""
import json, math, os, subprocess, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = "global.window={};require('%s/data.js');try{require('%s/extra.js')}catch(e){};console.log(JSON.stringify(window.GUIDES.map(g=>({id:g.id,il:g.il,p:g.p.map(p=>[p[0],p[2],p[3],p[4],p[8]||''])}))))" % (KOK, KOK)
G = json.loads(subprocess.check_output(['node', '-e', js]))
def m(a, b):
    r = math.pi/180; x = (b[1]-a[1])*r*math.cos((a[0]+b[0])/2*r); y = (b[0]-a[0])*r
    return math.hypot(x, y)*6371000
L = json.load(open(os.path.join(KOK, 'rota', 'rotalar.json'), encoding='utf-8'))
var = [(r['lat'], r['lon']) for r in L]
ad = []
for g in G:
    P = [p for p in g['p'] if p[1] in ('hist', 'museum') and p[2] and p[3]]
    for i, p in enumerate(P):
        yak = [q for q in P if m((p[2], p[3]), (q[2], q[3])) <= 900]
        if len(yak) < 3:
            continue
        c = (sum(q[2] for q in yak)/len(yak), sum(q[3] for q in yak)/len(yak))
        if any(m(c, v) < 1200 for v in var):
            continue
        ad.append((len(yak), g['id'], g['il'], c, [q[0] for q in yak][:7]))
ad.sort(key=lambda x: -x[0])
sec = []
for a in ad:
    if all(m(a[3], b[3]) > 1500 for b in sec):
        sec.append(a)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
for k, gid, il, c, ad_ in sec[:n]:
    print(f'{il} ({gid}) · {k} yer · merkez {c[0]:.4f},{c[1]:.4f} · ' + ', '.join(ad_))
print(f'# toplam aday küme: {len(sec)}')
