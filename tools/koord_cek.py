"""Rota durakları için koordinat ve Vikipedi başlığı toplar (GitHub Actions'ta çalışır).
Girdi : tools/koord_istek.json  -> [{"k": "rota-id|Durak adı", "ad": "Durak adı", "wiki": "en:Başlık",
                                     "q": "arama", "merkez": "Şehir/semt"}]
Çıktı : cikti/cekim-koord/sonuc.json -> {k: {...}}
Vikipedi'ye toplu ve yavaş, Nominatim'e saniyede en fazla 1, Overpass'a birkaç saniyede 1 istek atar.
"""
import json, os, re, time, math, urllib.request, urllib.parse

UA = {'User-Agent': 'GezginRota/1.0 (https://gezginharita.com; kock8379-bit@users.noreply.github.com)'}
OUT = 'cikti/cekim-koord'
os.makedirs(OUT, exist_ok=True)
istek = json.load(open('tools/koord_istek.json'))

GENEL = r'\b(camii|cami|kalesi|müzesi|kilisesi|tiyatrosu|antik|tapınağı|medresesi|konağı|köprüsü|türbesi|kümbeti|hamamı|çarşısı|meydanı|sarayı|parkı|kapısı|evi|evleri|kenti|külliyesi|kulesi|sokağı|caddesi|girişi)\b'


def al(u, n=4, data=None, zaman=40):
    for i in range(n):
        try:
            req = urllib.request.Request(u, headers=UA, data=data)
            return json.load(urllib.request.urlopen(req, timeout=zaman))
        except Exception as e:
            print('tekrar', i, str(e)[:80])
            time.sleep(6 * (i + 1))
    return {}


def mesafe(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def wiki_toplu(lang, basliklar):
    sonuc = {}
    for i in range(0, len(basliklar), 40):
        parca = basliklar[i:i + 40]
        u = (f'https://{lang}.wikipedia.org/w/api.php?action=query&format=json&redirects=1'
             f'&prop=coordinates|pageimages&piprop=name&pilimit=50&colimit=50&titles=' + urllib.parse.quote('|'.join(parca)))
        r = al(u).get('query', {})
        harita = {t: t for t in parca}
        for n in r.get('normalized', []) + r.get('redirects', []):
            for k, v in list(harita.items()):
                if v == n['from']:
                    harita[k] = n['to']
        sayfa = {p['title']: p for p in r.get('pages', {}).values()}
        for k, v in harita.items():
            p = sayfa.get(v)
            if not p or 'missing' in p:
                continue
            c = (p.get('coordinates') or [{}])[0]
            sonuc[k] = dict(title=p['title'], lat=c.get('lat'), lon=c.get('lon'), foto=bool(p.get('pageimage')))
        time.sleep(1.5)
    return sonuc


def wiki_ara(lang, q):
    u = (f'https://{lang}.wikipedia.org/w/api.php?action=query&format=json&generator=search&gsrlimit=3'
         f'&prop=coordinates|pageimages&piprop=name&gsrsearch=' + urllib.parse.quote(q))
    r = al(u).get('query', {}).get('pages', {})
    for p in sorted(r.values(), key=lambda x: x.get('index', 9)):
        c = (p.get('coordinates') or [{}])[0]
        if c.get('lat'):
            return dict(title=p['title'], lat=c['lat'], lon=c['lon'], foto=bool(p.get('pageimage')))
    return None


def nominatim(q):
    u = 'https://nominatim.openstreetmap.org/search?format=json&limit=3&countrycodes=tr&q=' + urllib.parse.quote(q)
    r = al(u, 2)
    time.sleep(1.2)
    return [(float(x['lat']), float(x['lon']), x['display_name'][:80]) for x in (r or [])]


MERKEZ = {}


def merkez(m):
    if m not in MERKEZ:
        n = nominatim(m)
        MERKEZ[m] = n[0][:2] if n else None
    return MERKEZ[m]


OP = {'hata': 0, 'i': 0}
UCLAR = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']


def overpass(ad, m):
    if not m or OP['hata'] >= 8:
        return []
    adaylar = [ad]
    kisa = re.sub(GENEL, '', ad, flags=re.I).strip(' ,-')
    if len(kisa) >= 4 and kisa.lower() != ad.lower():
        adaylar.append(kisa)
    for a in adaylar:
        rx = re.escape(a).replace('\\ ', '.?')
        q = f'[out:json][timeout:20];nwr["name"~"{rx}",i](around:6000,{m[0]},{m[1]});out center 8;'
        r = al(UCLAR[OP['i'] % len(UCLAR)], 1, data=urllib.parse.urlencode({'data': q}).encode(), zaman=30)
        if 'elements' not in r:
            OP['hata'] += 1; OP['i'] += 1
            print('overpass hata', OP['hata'])
        else:
            OP['hata'] = 0
        time.sleep(2)
        bul = []
        for e in r.get('elements', []):
            la = e.get('lat') or e.get('center', {}).get('lat')
            lo = e.get('lon') or e.get('center', {}).get('lon')
            if la is None:
                continue
            t = e.get('tags', {})
            onem = 0 if (t.get('historic') or t.get('tourism') or t.get('amenity') in ('place_of_worship',) or t.get('building') in ('mosque', 'church')) else 1
            bul.append((onem, mesafe((la, lo), m), la, lo, t.get('name', ''), ','.join(f'{k}={v}' for k, v in t.items() if k in ('historic', 'tourism', 'amenity', 'building', 'leisure'))))
        if bul:
            bul.sort()
            return [b[2:] for b in bul[:3]]
    return []


diller = {}
for x in istek:
    if x.get('wiki') and ':' in x['wiki']:
        lang, t = x['wiki'].split(':', 1)
        diller.setdefault(lang, set()).add(t)
wbilgi = {}
for lang, ts in diller.items():
    for k, v in wiki_toplu(lang, sorted(ts)).items():
        wbilgi[f'{lang}:{k}'] = v

sonuc = {}
for x in istek:
    k = x['k']
    kayit = {}
    w = wbilgi.get(x.get('wiki', ''))
    if w:
        kayit['wiki'] = x['wiki'].split(':')[0] + ':' + w['title']
        kayit['foto'] = w['foto']
        if w['lat']:
            kayit.update(lat=w['lat'], lon=w['lon'], kaynak='wiki')
    else:
        kayit['wiki_yok'] = True
    if 'lat' not in kayit:
        for lang in ('tr', 'en'):
            a = wiki_ara(lang, x['q'])
            time.sleep(1.0)
            if a:
                kayit.update(lat=a['lat'], lon=a['lon'], kaynak=f'ara-{lang}:{a["title"]}')
                if not kayit.get('foto') and a['foto']:
                    kayit['oneri'] = f'{lang}:{a["title"]}'
                break
    m = merkez(x.get('merkez') or x['q'])
    kayit['merkez'] = m
    n = [y for y in nominatim(x['q']) if not m or mesafe(y[:2], m) < 8000]
    if n:
        kayit['nom'] = list(n[0])
    o = overpass(x.get('ad') or x['q'].split(',')[0], m)
    if o:
        kayit['osm'] = [list(y) for y in o]
    sonuc[k] = kayit
    print(k, json.dumps(kayit, ensure_ascii=False)[:300], flush=True)
    if len(sonuc) % 15 == 0:
        json.dump(sonuc, open(f'{OUT}/sonuc.json', 'w'), ensure_ascii=False, indent=1)

json.dump(sonuc, open(f'{OUT}/sonuc.json', 'w'), ensure_ascii=False, indent=1)
print('bitti', len(sonuc))
