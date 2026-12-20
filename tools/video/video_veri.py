"""GitHub Actions'ta çalışır (tanitim.yml, betik=tools/video/video_veri.py): haftalık videolar için
fotoğrafları (Wikipedia/Commons, yazar+lisansla) ve OSM bina verisini indirir.
İstek dosyası: tools/video/istek.json
{
 "fotolar": [ {"ad": "sultanahmet-1", "wiki": "en:Hagia Sophia"},            # sayfanın ana görseli
              {"ad": "zaman-eski", "dosya": "File:Hagia Sophia 1890s.jpg"},  # belirli Commons dosyası
              {"ad": "x", "url": "https://upload.wikimedia.org/..."} ],        # doğrudan Commons adresi
 "binalar": [ {"ad": "sultanahmet", "bbox": "güney,batı,kuzey,doğu"} ]
}
Çıktı: cikti/cekim-veri/<ad>.jpg + <ad>.json (yazar, lisans, sayfa) ve bina-<ad>.json. Wikimedia'ya nazik: istekler arası 1,5 sn."""
import json, os, re, time, html, urllib.parse, urllib.request
UA = {'User-Agent': 'gezginharita.com video (kock8379-bit@users.noreply.github.com)'}
O = 'cikti/cekim-veri'; os.makedirs(O, exist_ok=True)
I = json.load(open('tools/video/istek.json', encoding='utf-8'))
def al(u, ikili=False, dene=4):
    for k in range(dene):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
            time.sleep(1.5); return r if ikili else json.loads(r)
        except Exception as e:
            print('  hata', e); time.sleep(8 * (k + 1))
    return None
def duz(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()
def commons(dosya):
    j = al('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'titles': dosya, 'prop': 'imageinfo',
            'iiprop': 'url|extmetadata', 'iiurlwidth': 2000, 'format': 'json'}))
    if not j: return None
    p = next(iter(j['query']['pages'].values())); ii = (p.get('imageinfo') or [None])[0]
    if not ii: return None
    m = ii.get('extmetadata', {})
    return {'url': ii.get('thumburl') or ii['url'], 'sayfa': ii.get('descriptionurl'), 'dosya': dosya,
            'yazar': duz(m.get('Artist', {}).get('value'))[:80] or 'Wikimedia Commons', 'lisans': duz(m.get('LicenseShortName', {}).get('value')),
            'tarih': duz(m.get('DateTimeOriginal', {}).get('value'))[:40]}
for f in I.get('fotolar', []):
    print('foto', f['ad'])
    bilgi = None
    if f.get('wiki'):
        lg, bas = f['wiki'].split(':', 1)
        j = al(f'https://{lg}.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'titles': bas, 'prop': 'pageimages', 'piprop': 'name', 'redirects': 1, 'format': 'json'}))
        ad = j and next(iter(j['query']['pages'].values())).get('pageimage')
        if ad: bilgi = commons('File:' + ad)
    elif f.get('dosya'):
        bilgi = commons(f['dosya'])
    elif f.get('ara'):   # Commons araması: geniş, renkli ilk sonuç (ör. {"ad": "x", "ara": "Moda Kadıköy coast"})
        j = al('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'generator': 'search', 'gsrsearch': f['ara'] + ' filetype:bitmap',
                'gsrnamespace': 6, 'gsrlimit': 15, 'prop': 'imageinfo', 'iiprop': 'size|mime', 'format': 'json'}))
        adaylar = sorted((j or {}).get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
        for p in adaylar:
            ii = (p.get('imageinfo') or [{}])[0]
            if ii.get('mime') == 'image/jpeg' and ii.get('width', 0) >= 1600 and ii.get('width', 0) >= ii.get('height', 1) and not re.search(r'(?i)postcard|kartpostal|18\d\d|19[0-5]\d|map|harita', p['title']):
                print('  seçilen', p['title']); bilgi = commons(p['title']); break
    elif f.get('url'):
        ad = urllib.parse.unquote(f['url'].split('/')[-1]); ad = re.sub(r'^\d+px-', '', ad)
        bilgi = commons('File:' + ad) or {'url': f['url'], 'yazar': 'Wikimedia Commons', 'lisans': '', 'sayfa': f['url']}
    if not bilgi: print('  bulunamadı'); continue
    b = al(bilgi['url'], ikili=True)
    if not b: print('  indirilemedi'); continue
    open(f"{O}/{f['ad']}.jpg", 'wb').write(b); json.dump(bilgi, open(f"{O}/{f['ad']}.json", 'w'), ensure_ascii=False, indent=1)
    print('  tamam', bilgi['yazar'], bilgi['lisans'])
for b in I.get('binalar', []):
    bb = b["bbox"]
    yesil = (f'node["natural"="tree"]({bb});way["leisure"~"^(park|garden)$"]({bb});way["landuse"~"^(forest|grass|meadow|recreation_ground|village_green|orchard)$"]({bb});way["natural"~"^(wood|scrub)$"]({bb});') if b.get('agac', True) else ''
    q = f'[out:json][timeout:90];(way["building"]({bb});relation["building"]({bb});{yesil});out geom;'
    for i, ep in enumerate(['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter'] * 2):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers=UA), timeout=120)); break
        except Exception as e:
            print('bina hata', ep, e); time.sleep(10 + 10 * i); d = None
    if d:
        json.dump(d, open(f"{O}/bina-{b['ad']}.json", 'w')); print('bina', b['ad'], len(d.get('elements', [])))
    # kendi çizdiğimiz harita için zemin: yollar, su, yeşil alan, meydan, demiryolu (harita_ciz.py)
    q = (f'[out:json][timeout:120];(way["highway"]({bb});way["railway"~"^(rail|tram|light_rail|subway)$"]({bb});'
         f'way["natural"~"^(water|coastline|beach|sand)$"]({bb});relation["natural"="water"]({bb});way["waterway"]({bb});'
         f'way["leisure"]({bb});relation["leisure"]({bb});way["landuse"]({bb});relation["landuse"]({bb});'
         f'way["place"="square"]({bb});way["amenity"~"^(place_of_worship|parking)$"]({bb});way["man_made"="pier"]({bb}););out geom;')
    for i, ep in enumerate(['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter'] * 2):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers=UA), timeout=150)); break
        except Exception as e:
            print('zemin hata', ep, e); time.sleep(10 + 10 * i); d = None
    if d:
        json.dump(d, open(f"{O}/zemin-{b['ad']}.json", 'w')); print('zemin', b['ad'], len(d.get('elements', [])))
# Aynı çalışmada seslendirilen reklam seslerini de indirilebilir yap (metin girdisindeki "# reklam-…" bölümleri)
import glob, shutil
os.makedirs('cikti/cekim-ses', exist_ok=True)
for f in glob.glob('ses/reklam-*.wav') + glob.glob('ses/kadir-*.wav'): shutil.copy(f, 'cikti/cekim-ses/')
print('ses', len(os.listdir('cikti/cekim-ses')))
