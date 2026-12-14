"""Rota durakları için koordinat ve Vikipedi başlığı toplar (GitHub Actions'ta çalışır).
Girdi : tools/koord_istek.json  -> [{"k": "rota-id|Durak adı", "wiki": "en:Başlık", "q": "arama", "sehir": "Şehir"}]
Çıktı : cikti/cekim-koord/sonuc.json -> {k: {"lat","lon","kaynak","wiki","foto"}}
Vikipedi'ye toplu (50'lik) ve yavaş istek atar; Nominatim'e saniyede en fazla 1 istek.
"""
import json, os, time, urllib.request, urllib.parse

UA = {'User-Agent': 'GezginRota/1.0 (https://gezginharita.com; kock8379-bit@users.noreply.github.com)'}
OUT = 'cikti/cekim-koord'
os.makedirs(OUT, exist_ok=True)
istek = json.load(open('tools/koord_istek.json'))


def al(u, n=4):
    for i in range(n):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except Exception as e:
            print('tekrar', i, e)
            time.sleep(5 * (i + 1))
    return {}


def wiki_toplu(lang, basliklar):
    """{istenen: {title, lat, lon, foto}}"""
    sonuc = {}
    for i in range(0, len(basliklar), 40):
        parca = basliklar[i:i + 40]
        u = (f'https://{lang}.wikipedia.org/w/api.php?action=query&format=json&redirects=1'
             f'&prop=coordinates|pageimages&piprop=name&pilimit=50&colimit=50&titles=' + urllib.parse.quote('|'.join(parca)))
        r = al(u).get('query', {})
        harita = {t: t for t in parca}
        for n in r.get('normalized', []):
            for k, v in list(harita.items()):
                if v == n['from']:
                    harita[k] = n['to']
        for n in r.get('redirects', []):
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
    u = 'https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=tr&q=' + urllib.parse.quote(q)
    r = al(u, 2)
    time.sleep(1.2)
    if r:
        return dict(lat=float(r[0]['lat']), lon=float(r[0]['lon']), ad=r[0]['display_name'][:80])
    return None


# 1) Verilen Vikipedi başlıkları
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
    w = wbilgi.get(x.get('wiki', ''))
    kayit = {}
    if w:
        kayit['wiki'] = x['wiki'].split(':')[0] + ':' + w['title']
        kayit['foto'] = w['foto']
        if w['lat']:
            kayit.update(lat=w['lat'], lon=w['lon'], kaynak='wiki')
    else:
        kayit['wiki_yok'] = True
    # 2) Koordinat yoksa: trwiki/enwiki arama
    if 'lat' not in kayit:
        for lang in ('tr', 'en'):
            a = wiki_ara(lang, x['q'])
            time.sleep(1.0)
            if a:
                kayit.update(lat=a['lat'], lon=a['lon'], kaynak=f'ara-{lang}:{a["title"]}')
                if not kayit.get('foto') and a['foto']:
                    kayit['oneri'] = f'{lang}:{a["title"]}'
                break
    # 3) Nominatim (her durumda kontrol için)
    n = nominatim(x['q'])
    if n:
        kayit['nom'] = [n['lat'], n['lon'], n['ad']]
    sonuc[k] = kayit
    print(k, kayit)

json.dump(sonuc, open(f'{OUT}/sonuc.json', 'w'), ensure_ascii=False, indent=1)
print('bitti', len(sonuc))
