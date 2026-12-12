"""GitHub Actions'ta çalışır (tanitim.yml, betik=tools/zp_commons.py): "Aynı noktadan çek" için
Wikimedia Commons/Vikiveri bilgisini toplar; sandbox'tan Commons'a erişim 429 verdiği için.
İstek: tools/zp-istek.json
{"yerler": [{"qid": "Q12506" (bilinmiyorsa yerine "ara": "Galata Kulesi"), "aramalar": ["Hagia Sophia 1890", "Hagia Sophia photochrom"], "dosyalar": ["File:...jpg"]}]}
Çıktı: cikti/cekim-veri/zp-<qid>.json  (yerin koordinatı + aday dosyalar: tarih, yazar, lisans, boyut,
kamera konumu, 1280/500 px adresleri) ve cikti/cekim-veri/zp-<qid>-<n>.jpg (500 px önizleme, gözle bakmak için).
Wikimedia'ya nazik: istekler arası 1,2 sn, User-Agent, en fazla 12 aday/yer."""
import json, os, re, time, html, urllib.parse, urllib.request
UA = {'User-Agent': 'gezginharita.com zp (kock8379-bit@users.noreply.github.com)'}
O = 'cikti/cekim-veri'; os.makedirs(O, exist_ok=True)
def al(u, ikili=False):
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read(); time.sleep(1.2)
            return r if ikili else json.loads(r)
        except Exception as e:
            print('  hata', e); time.sleep(6 * (k + 1))
    return None
def duz(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()
API = 'https://commons.wikimedia.org/w/api.php?'
for y in json.load(open('tools/zp-istek.json', encoding='utf-8'))['yerler']:
    q = y.get('qid')
    if not q and y.get('ara'):
        j = al('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode({'action': 'wbsearchentities', 'search': y['ara'], 'language': 'tr', 'uselang': 'tr', 'limit': 3, 'format': 'json'}))
        bul = (j or {}).get('search', [])
        print('ara', y['ara'], [(b['id'], b.get('label'), b.get('description')) for b in bul])
        if not bul: continue
        q = bul[0]['id']
    print('yer', q)
    w = al('https://www.wikidata.org/wiki/Special:EntityData/%s.json' % q)
    ent = w and w['entities'].get(q, {})
    c = (ent or {}).get('claims', {}).get('P625', [{}])[0].get('mainsnak', {}).get('datavalue', {}).get('value', {})
    yer = {'qid': q, 'ad': (ent or {}).get('labels', {}).get('tr', {}).get('value') or (ent or {}).get('labels', {}).get('en', {}).get('value'),
           'lat': c.get('latitude'), 'lon': c.get('longitude'), 'commonscat': ((ent or {}).get('claims', {}).get('P373', [{}])[0].get('mainsnak', {}).get('datavalue', {}) or {}).get('value'), 'adaylar': []}
    adlar = list(y.get('dosyalar', []))
    for s in y.get('aramalar', []):
        j = al(API + urllib.parse.urlencode({'action': 'query', 'list': 'search', 'srsearch': s + ' filetype:bitmap', 'srnamespace': 6, 'srlimit': 8, 'format': 'json'}))
        for h in (j or {}).get('query', {}).get('search', []):
            if h['title'] not in adlar: adlar.append(h['title'])
    for i, ad in enumerate(adlar[:12]):
        j = al(API + urllib.parse.urlencode({'action': 'query', 'titles': ad, 'prop': 'imageinfo|coordinates', 'coprop': 'type|name', 'coprimary': 'all',
                                            'iiprop': 'url|size|extmetadata', 'iiurlwidth': 1280, 'format': 'json'}))
        if not j: continue
        p = next(iter(j['query']['pages'].values())); ii = (p.get('imageinfo') or [None])[0]
        if not ii: continue
        m = ii.get('extmetadata', {})
        kam = [x for x in p.get('coordinates', []) if x.get('type') == 'camera' or not x.get('primary') is None]
        thumb500 = re.sub(r'/\d+px-', '/500px-', ii['thumburl']) if '/thumb/' in ii.get('thumburl', '') else ii['url']
        a = {'dosya': ad, 'sayfa': ii.get('descriptionurl'), 'genislik': ii.get('width'), 'yukseklik': ii.get('height'),
             'url': ii['url'], 'url1280': ii.get('thumburl'), 'url500': thumb500,
             'tarih': duz(m.get('DateTimeOriginal', {}).get('value'))[:60], 'yazar': duz(m.get('Artist', {}).get('value'))[:100],
             'lisans': duz(m.get('LicenseShortName', {}).get('value')), 'aciklama': duz(m.get('ImageDescription', {}).get('value'))[:300],
             'kurum': duz(m.get('Credit', {}).get('value'))[:150], 'kamera': [{'lat': x['lat'], 'lon': x['lon'], 'tur': x.get('type', '')} for x in p.get('coordinates', [])],
             'onizleme': f'zp-{q}-{i}.jpg'}
        b = al(thumb500, ikili=True)
        if b: open(f'{O}/zp-{q}-{i}.jpg', 'wb').write(b)
        yer['adaylar'].append(a)
    json.dump(yer, open(f'{O}/zp-{q}.json', 'w'), ensure_ascii=False, indent=1)
    print('  aday', len(yer['adaylar']))
