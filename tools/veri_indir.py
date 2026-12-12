"""Video çalışmaları için OpenStreetMap bina verisini indirir (Overpass). Çıktı: cikti/cekim-veri/bina.json
Kutu: BBOX ortam değişkeni (güney,batı,kuzey,doğu); yoksa Balat–Fener."""
import json, os, time, urllib.parse, urllib.request
B = os.environ.get('BBOX', '41.0262,28.9418,41.0352,28.9535')
q = f'[out:json][timeout:90];(way["building"]({B});relation["building"]({B}););out geom;'
os.makedirs('cikti/cekim-veri', exist_ok=True)
for i, ep in enumerate(['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter'] * 2):
    try:
        req = urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'gezginharita.com video'})
        d = json.load(urllib.request.urlopen(req, timeout=120)); break
    except Exception as e:
        print('hata', ep, e); time.sleep(10 + 10 * i)
json.dump(d, open('cikti/cekim-veri/bina.json', 'w'))
print('bina', len(d.get('elements', [])))
