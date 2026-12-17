#!/usr/bin/env python3
"""Yürüyüş rotası sayfası üretir.

Kullanım:  python3 tools/rota_yap.py rota/kaynak/<id>.json [--dene]
Kaynak JSON:
{
 "id": "sultanahmet",                 # url: /rota/<id>/  (küçük harf, a-z0-9-)
 "sehir": "İstanbul", "rehber": "istanbul",   # rehber: sitedeki il klasörü (yoksa boş)
 "ust": "SULTANAHMET · 5 DURAK",
 "baslik": "Sultanahmet'te 2000 yıl",          # sayfa başlığı (h1)
 "kisa": "Sultanahmet'te 2000 yıl",            # harita/rota listesindeki kısa ad
 "giris": "…", "aciklama": "… (meta, ≤160 karakter)",
 "sure": "yaklaşık 1,5 saat",
 "duraklar": [ {"ad": "…", "lat": 41.0, "lon": 28.9, "metin": "…", "wiki": "tr:Ayasofya", "foto": "1.jpg"} ],
 "kredi": "Fotoğraflar: … (yalnız yerel foto varsa)"
}
Yaya yolu routing.openstreetmap.de'den alınır. Sayfa, rotalar.json, rota/index.html ve sitemap.xml güncellenir.
Fotoğraf: 'foto' yerel dosya; yoksa 'wiki' başlığından ziyaretçinin tarayıcısında Wikipedia/Commons'tan
(özgür lisanslı görsel + yazar/lisans) yüklenir.
"""
import json, math, os, re, sys, html, urllib.request, urllib.parse

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape


def mesafe(a, b):
    r = math.pi / 180
    x = (b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r)
    y = (b[0] - a[0]) * r
    return math.hypot(x, y) * 6371000


def yaya_yolu(d):
    k = ';'.join(f"{p['lon']},{p['lat']}" for p in d)
    u = f"https://routing.openstreetmap.de/routed-foot/route/v1/driving/{k}?overview=full&geometries=geojson"
    req = urllib.request.Request(u, headers={'User-Agent': 'gezginharita.com rota üretici'})
    j = json.load(urllib.request.urlopen(req, timeout=60))
    if j.get('code') != 'Ok':
        raise SystemExit('Yaya rotası alınamadı: ' + str(j.get('code')))
    r = j['routes'][0]
    return [[round(y, 6), round(x, 6)] for x, y in r['geometry']['coordinates']], r['distance']


def km(m):
    return (f"{m/1000:.1f}".replace('.', ',')) + ' km'


def dogrula(s):
    hata = []
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,40}', s.get('id', '')):
        hata.append('id geçersiz')
    d = s.get('duraklar', [])
    if not 3 <= len(d) <= 6:
        hata.append('3–6 durak olmalı')
    for i, p in enumerate(d):
        for k in ('ad', 'lat', 'lon', 'metin'):
            if not p.get(k):
                hata.append(f'{i+1}. durakta {k} yok')
        if not (p.get('wiki') or p.get('foto')):
            hata.append(f'{i+1}. durakta wiki ya da foto yok')
    for i in range(len(d) - 1):
        m = mesafe((d[i]['lat'], d[i]['lon']), (d[i+1]['lat'], d[i+1]['lon']))
        if m > 1500:
            hata.append(f'{i+1}→{i+2} kuş uçuşu {int(m)} m (en fazla 1500)')
    for k in ('baslik', 'kisa', 'giris', 'aciklama', 'ust', 'sure', 'sehir'):
        if not s.get(k):
            hata.append(k + ' yok')
    if hata:
        raise SystemExit('Kaynak hatalı:\n - ' + '\n - '.join(hata))


SABLON = open(os.path.join(KOK, 'tools', 'rota_sablon.html'), encoding='utf-8').read()


def sayfa(s, R, uz):
    d = s['duraklar']
    li = []
    for i, p in enumerate(d):
        if p.get('foto'):
            img = f'<img src="{E(p["foto"])}" alt="{E(p["ad"])}" loading="lazy">'
        else:
            img = f'<figure class="wf" data-wiki="{E(p["wiki"])}"></figure>'
        li.append(f'<li>{img}<div class="in"><h2><span class="n">{i+1}</span>{E(p["ad"])}</h2><p>{E(p["metin"])}</p></div></li>')
    reh = s.get('rehber') or ''
    reh_var = reh and os.path.isdir(os.path.join(KOK, reh))
    nav = f'<a href="../../{reh}/">{E(s["sehir"])}</a>' if reh_var else ''
    alt_link = f'<p><a class="cta sec" href="../../{reh}/">Gezgin’de {E(s["sehir"])}’nın diğer yerleri →</a></p>' if reh_var else ''
    alt_link = alt_link.replace('’nın', '’' + ek(s['sehir']))
    foto0 = next((p['foto'] for p in d if p.get('foto')), None)
    og = f'https://gezginharita.com/rota/{s["id"]}/{foto0}' if foto0 else 'https://gezginharita.com/icon-512.png'
    kredi = s.get('kredi', '')
    v = {
        'TITLE': E(f'{s["baslik"]} – {len(d)} durak, {km(uz)} yürüyüş | Gezgin'),
        'DESC': E(s['aciklama']), 'ID': s['id'], 'OGTITLE': E(f'{s["baslik"]} · {len(d)} durak'),
        'OG': og, 'NAV': nav, 'UST': E(s['ust']), 'H1': E(s['baslik']),
        'GIRIS': E(s['giris'] + f' Toplam {km(uz)}; {s["sure"]}.'),
        'LISTE': '\n'.join(li), 'KREDI': E(kredi + (' ' if kredi else '')),
        'ALT': alt_link,
        'D': json.dumps([[p['ad'], p['lat'], p['lon']] for p in d], ensure_ascii=False),
        'R': json.dumps(R),
    }
    out = SABLON
    for k, val in v.items():
        out = out.replace('{{' + k + '}}', val)
    assert '{{' not in out, 'şablonda doldurulmamış alan var'
    return ld_ekle(out, s, uz)


def ld_ekle(out, s, uz):
    """Google için yapılandırılmış veri: TouristTrip (duraklar sırayla) + BreadcrumbList."""
    url = f'https://gezginharita.com/rota/{s["id"]}/'
    trip = {'@context': 'https://schema.org', '@type': 'TouristTrip', 'name': s['baslik'], 'description': s['aciklama'],
            'url': url, 'inLanguage': 'tr', 'touristType': ['Tarih meraklıları', 'Yürüyüş severler'],
            'provider': {'@type': 'Organization', 'name': 'Gezgin Harita', 'url': 'https://gezginharita.com/'},
            'itinerary': {'@type': 'ItemList', 'numberOfItems': len(s['duraklar']), 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'TouristAttraction', 'name': p['ad'], 'description': p['metin'],
                 'geo': {'@type': 'GeoCoordinates', 'latitude': p['lat'], 'longitude': p['lon']}}} for i, p in enumerate(s['duraklar'])]}}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Gezgin', 'item': 'https://gezginharita.com/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Yürüyüş rotaları', 'item': 'https://gezginharita.com/rota/'},
        {'@type': 'ListItem', 'position': 3, 'name': s['baslik'], 'item': url}]}
    js = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<\\/")}</script>' for x in (trip, bc))
    return out.replace('</head>', js + '</head>', 1) if 'application/ld+json' not in out else out


def ek(ad):
    """İstanbul’un, Bursa’nın … iyelik eki."""
    son = [c for c in ad.lower() if c in 'aeıioöuü'][-1]
    ekk = {'a': 'nın', 'ı': 'nın', 'e': 'nin', 'i': 'nin', 'o': 'nun', 'u': 'nun', 'ö': 'nün', 'ü': 'nün'}[son]
    return ekk[1:] if ad[-1].lower() not in 'aeıioöuü' else ekk


def liste_guncelle(s, uz):
    p = os.path.join(KOK, 'rota', 'rotalar.json')
    L = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    d = s['duraklar']
    foto0 = next((x['foto'] for x in d if x.get('foto')), None)
    e = {'id': s['id'], 'url': f'/rota/{s["id"]}/', 'ad': s['kisa'], 'sehir': s['sehir'],
         'alt': f'{len(d)} durak · {km(uz)} · {s["sure"].replace("yaklaşık ", "~")}',
         'lat': round(sum(x['lat'] for x in d) / len(d), 5), 'lon': round(sum(x['lon'] for x in d) / len(d), 5),
         'foto': f'/rota/{s["id"]}/{foto0}' if foto0 else '', 'wiki': '' if foto0 else d[0]['wiki']}
    L = [x for x in L if x['id'] != s['id']] + [e]
    json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return L


def merkez_sayfa(L):
    sehirler = {}
    for r in L:
        sehirler.setdefault(r['sehir'], []).append(r)
    def duraklar(r):
        try:
            return ' '.join(d['ad'] for d in json.load(open(os.path.join(KOK, 'rota', 'kaynak', r['id'] + '.json'), encoding='utf-8'))['duraklar'])
        except Exception:
            return ''
    bol = []
    for sh in sorted(sehirler, key=lambda x: x.replace('İ', 'I')):
        bol.append(f'<section><h2>{E(sh)}</h2><ul class="rl">' + ''.join(
            f'<li data-k="{E(sh + " " + r["ad"] + " " + duraklar(r))}"><a href="{E(r["url"])}"><b>{E(r["ad"])}</b><span>{E(r["alt"])}</span></a></li>' for r in sehirler[sh]) + '</ul></section>')
    h = f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1d"><title>Yürüyüş rotaları – {len(L)} tarihi rota | Gezgin</title>
<meta name="description" content="Türkiye’de tarihi yerleri birbirine bağlayan {len(L)} yürüyüş rotası: haritası, durakları ve yol tarifiyle, ücretsiz.">
<link rel="canonical" href="https://gezginharita.com/rota/"><link rel="icon" href="../icon.svg" type="image/svg+xml">
<style>:root{{color-scheme:light dark;--bg:light-dark(#f6efe4,#17120e);--card:light-dark(#fffaf2,#241b15);--ink:light-dark(#2a1a12,#f3e9dc);--mute:light-dark(#6b5b4e,#b3a291);--line:light-dark(#e3d6c4,#3a2d24)}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,-apple-system,sans-serif}}.wrap{{max-width:760px;margin:0 auto;padding:0 max(4vw,16px)}}
nav{{background:#7a2e1d}}nav a{{color:#fbeee0;font:800 22px Georgia,serif;text-decoration:none;display:inline-block;padding:14px 0}}
h1,h2{{font-family:Georgia,serif}}h1{{font-size:clamp(30px,6vw,44px);margin:26px 0 4px}}h2{{margin:26px 0 10px}}
.rl{{list-style:none;padding:0;margin:0;display:grid;gap:10px}}.rl a{{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;color:inherit;text-decoration:none}}
.rl b{{display:block;font-size:18px}}.rl span{{color:var(--mute);font-size:14px}}footer{{margin-top:36px;padding:24px 0;font-size:14px;color:var(--mute)}}
.ara{{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 0 8px}}.ara input{{width:100%;box-sizing:border-box;font:17px system-ui,sans-serif;padding:13px 16px 13px 44px;border-radius:14px;border:1px solid var(--line);background:var(--card) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' fill='none' stroke='%23998877' stroke-width='2.2'%3E%3Ccircle cx='8.5' cy='8.5' r='6'/%3E%3Cpath d='M13 13l5 5'/%3E%3C/svg%3E") no-repeat 15px center;color:var(--ink)}}
.ara small{{display:block;color:var(--mute);font-size:13px;margin:6px 2px 0}}#yok{{display:none;color:var(--mute);margin:24px 2px}}</style></head>
<body><nav><div class="wrap"><a href="../">Gezgin</a></div></nav><main class="wrap"><h1>Yürüyüş rotaları</h1>
<p>Tarihi yerleri birbirine bağlayan, haritası ve yol tarifi hazır kısa yürüyüşler.</p>
<div class="ara"><input id="q" type="search" placeholder="Şehir, semt ya da yer ara… (ör. Ayasofya)" aria-label="Rota ara" autocomplete="off"><small id="say">{len(L)} rota · {len(sehirler)} şehir</small></div>
{''.join(bol)}<p id="yok">Bu aramayla eşleşen rota bulunamadı.</p></main>
<script>(function(){{var q=document.getElementById('q'),say=document.getElementById('say'),yok=document.getElementById('yok'),t=say.textContent;
function n(x){{return x.toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,function(c){{return {{'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'}}[c]}})}}
var li=[].slice.call(document.querySelectorAll('.rl li'));li.forEach(function(e){{e._k=n(e.getAttribute('data-k'))}});
function f(){{var w=n(q.value.trim()).split(/\\s+/).filter(Boolean),c=0;li.forEach(function(e){{var ok=w.every(function(x){{return e._k.indexOf(x)>-1}});e.style.display=ok?'':'none';if(ok)c++}});
[].forEach.call(document.querySelectorAll('main section'),function(s){{s.style.display=s.querySelector('li:not([style*="none"])')?'':'none'}});
say.textContent=w.length?c+' rota bulundu':t;yok.style.display=c?'none':'block';try{{history.replaceState(null,'',w.length?'?q='+encodeURIComponent(q.value):location.pathname)}}catch(e){{}}}}
q.addEventListener('input',f);var p=new URLSearchParams(location.search).get('q');if(p){{q.value=p;f()}}}})();</script><footer class="wrap">Harita verisi © OpenStreetMap katkıcıları · <a href="../gizlilik.html">Gizlilik</a></footer></body></html>
'''
    open(os.path.join(KOK, 'rota', 'index.html'), 'w', encoding='utf-8').write(h)


def sitemap(ids):
    p = os.path.join(KOK, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    for u in [f'https://gezginharita.com/rota/{i}/' for i in ids] + ['https://gezginharita.com/rota/']:
        if f'<loc>{u}</loc>' not in s:
            s = s.replace('</urlset>', f'<url><loc>{u}</loc></url>\n</urlset>')
    open(p, 'w', encoding='utf-8').write(s)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    dene = '--dene' in sys.argv
    s = json.load(open(a[0], encoding='utf-8'))
    dogrula(s)
    R, uz = yaya_yolu(s['duraklar'])
    if uz > 5000:
        raise SystemExit(f'Rota çok uzun: {km(uz)} (en fazla 5 km)')
    kus = sum(mesafe((p['lat'], p['lon']), (q['lat'], q['lon'])) for p, q in zip(s['duraklar'], s['duraklar'][1:]))
    if uz > kus * 3 + 600:
        raise SystemExit(f'Yaya yolu kuş uçuşunun çok üstünde ({km(uz)} / {km(kus)}): koordinat hatalı olabilir')
    print(f'{s["id"]}: {len(s["duraklar"])} durak, {km(uz)}')
    if dene:
        return
    kl = os.path.join(KOK, 'rota', s['id'])
    os.makedirs(kl, exist_ok=True)
    for p in s['duraklar']:
        if p.get('foto') and not os.path.exists(os.path.join(kl, p['foto'])):
            raise SystemExit(f'Yerel foto yok: rota/{s["id"]}/{p["foto"]}')
    open(os.path.join(kl, 'index.html'), 'w', encoding='utf-8').write(sayfa(s, R, uz))
    L = liste_guncelle(s, uz)
    merkez_sayfa(L)
    sitemap([r['id'] for r in L])
    print('yazıldı: rota/%s/index.html · rotalar.json (%d rota)' % (s['id'], len(L)))


if __name__ == '__main__':
    main()
