#!/usr/bin/env python3
"""“Adı nereden geliyor?” sayfalarını üretir: ad/veri.json → ad/<id>/index.html, ad/index.html, ad/liste.json, sitemap.
Kayıt: {"id","ad","tur":"il|ilce","il"(ilçe ise),"lat","lon","kisa","metin":[paragraf],"rivayet":[...],"eski":[[ad,dönem]],"kaynak":[[ad,url]]}
Kural: "metin" yalnız doğrulanmış bilgi; efsane/halk yorumu "rivayet"e. Belirsizse "kesin bilinmiyor" de."""
import json, os, html
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
V = json.load(open(f'{K}/ad/veri.json', encoding='utf-8'))
CSS = '''<style>:root{color-scheme:light dark;--bg:light-dark(#f6efe4,#17120e);--card:light-dark(#fffaf2,#241b15);--ink:light-dark(#2a1a12,#f3e9dc);--mute:light-dark(#6b5b4e,#b3a291);--line:light-dark(#e3d6c4,#3a2d24);--br:light-dark(#7a2e1d,#e08a62)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{max-width:720px;margin:0 auto;padding:0 max(4vw,16px)}
nav{background:#7a2e1d}nav .wrap{display:flex;gap:18px;align-items:center;min-height:56px}nav a{color:#fbeee0;text-decoration:none;font-weight:700}nav a.l{font:800 22px Georgia,serif;margin-right:auto}
h1,h2{font-family:Georgia,"Times New Roman",serif;line-height:1.15}h1{font-size:clamp(30px,6vw,44px);margin:28px 0 10px}h2{font-size:23px;margin:30px 0 8px}
.k{font:800 12px system-ui;letter-spacing:2px;color:var(--mute);margin-top:26px}.cev{font-size:21px;background:var(--card);border:1px solid var(--line);border-left:5px solid var(--br);border-radius:14px;padding:16px 18px;margin:16px 0}
.es{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.es li{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:6px 14px}.es i{font-family:Georgia,serif;font-weight:700;color:var(--br)}.es small{color:var(--mute)}
.riv{background:var(--card);border:1px dashed var(--line);border-radius:14px;padding:4px 18px}.riv p:before{content:"“";font:800 26px Georgia;color:var(--br);margin-right:4px}
.cta{display:inline-flex;align-items:center;gap:6px;min-height:46px;padding:0 18px;border-radius:23px;background:#7a2e1d;color:#fff;text-decoration:none;font-weight:700;margin:6px 8px 6px 0;border:0;font-size:16px;cursor:pointer}.cta.s{background:var(--card);color:var(--ink);border:1.5px solid var(--line)}
.eak{display:grid;grid-template-columns:auto 1fr;column-gap:14px;align-items:center;background:linear-gradient(150deg,#6b4f2a,#3a2a14);color:#fbeee0;text-decoration:none;border-radius:16px;padding:14px 18px;margin:6px 0 18px}.eak span{grid-row:span 2;font-size:30px}.eak b{font:700 18px Georgia,serif}.eak i{font-style:normal;font-size:14px;opacity:.85}
.ara{width:100%;min-height:52px;border-radius:26px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);padding:0 20px;font-size:18px}
.lst{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}.lst a{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;color:inherit;text-decoration:none;height:100%}.lst b{display:block;font-size:19px}.lst span{color:var(--mute);font-size:14px;line-height:1.35;display:block}
footer{margin-top:40px;padding:24px 0;font-size:14px;color:var(--mute)}footer a{color:inherit}.not{font-size:14px;color:var(--mute)}</style>'''
def bas(t, d, url, og=''):
    return f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1d"><title>{E(t)}</title><meta name="description" content="{E(d)}"><link rel="canonical" href="https://gezginharita.com{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Gezgin"><meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(d)}"><meta property="og:url" content="https://gezginharita.com{url}"><meta property="og:image" content="https://gezginharita.com/icon-512.png"><meta property="og:locale" content="tr_TR">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-192.png">{og}{CSS}</head><body>
<nav><div class="wrap"><a class="l" href="/">Gezgin</a><a href="/ad/">Adların hikâyesi</a></div></nav>'''
SON = '''<footer class="wrap">Gezgin · <a href="/gizlilik.html">Gizlilik</a> · Bu sayfa çerez ya da izleme kullanmaz. Bilgiler ansiklopedi ve tarih kaynaklarından derlendi; efsaneler ayrıca belirtildi.</footer></body></html>\n'''
def ilg(ad):
    """İstanbul’un, Ankara’nın, İzmir’in, Bursa’nın…"""
    v = [c for c in ad.lower() if c in 'aeıioöuüâ'][-1]
    e = {'a': 'ın', 'â': 'ın', 'ı': 'ın', 'e': 'in', 'i': 'in', 'o': 'un', 'u': 'un', 'ö': 'ün', 'ü': 'ün'}[v]
    return ad + '’' + ('n' + e if ad[-1].lower() in 'aeıioöuüâ' else e)
liste = []
for r in V:
    url = f'/ad/{r["id"]}/'
    t = f'{r["ad"]} adı nereden geliyor? Anlamı ve hikâyesi | Gezgin'
    d = f'{r["ad"]} adının kökeni: {r["kisa"]}'[:158]
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f'{r["ad"]} adı nereden geliyor?', "acceptedAnswer": {"@type": "Answer", "text": r['kisa'] + ' ' + ' '.join(r['metin'])}}] +
        ([{"@type": "Question", "name": f'{ilg(r["ad"])} eski adı ne?', "acceptedAnswer": {"@type": "Answer", "text": ', '.join(f'{a} ({b})' for a, b in r['eski'])}}] if r['eski'] else [])}
    og = f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>'
    reh = f'<a class="cta s" href="/{r["id"]}/">📖 {E(r["ad"])} rehberi</a>' if os.path.isdir(f'{K}/{r["id"]}') else ''
    h = bas(t, d, url, og) + f'''<main class="wrap"><div class="k">ADIN HİKÂYESİ{' · ' + E(r["il"]).upper() if r.get("il") else ''}</div>
<h1>{E(r["ad"])} adı nereden geliyor?</h1><p class="cev">{E(r["kisa"])}</p>
{''.join(f'<p>{E(p)}</p>' for p in r["metin"])}
{('<h2>Eski adları</h2><ul class="es">' + ''.join(f'<li><i>{E(a)}</i> <small>· {E(b)}</small></li>' for a, b in r["eski"]) + '</ul>') if r["eski"] else ''}
{('<h2>Anlatılan hikâyeler</h2><div class="riv">' + ''.join(f'<p>{E(p)}</p>' for p in r["rivayet"]) + '</div><p class="not">Bunlar efsane ya da halk yorumu; tarihî bilgi olarak değil, anlatı olarak aktarıyoruz.</p>') if r["rivayet"] else ''}
<h2>{E(r["ad"])}’yı gez</h2><p><a class="cta" href="/?q={E(r["ad"])}">🗺️ Haritada tarihi yerleri</a>{reh}<button class="cta s" id="pay">🔗 Paylaş</button></p>
<p><a href="/ad/">← Diğer şehirlerin adlarının hikâyesi</a></p></main>
<script>document.getElementById('pay').onclick=async()=>{{const u=location.origin+location.pathname;try{{if(navigator.share)await navigator.share({{title:document.title,url:u}});else{{await navigator.clipboard.writeText(u);document.getElementById('pay').textContent='✓ Bağlantı kopyalandı'}}}}catch(e){{}}}};</script>''' + SON
    h = h.replace(f'{E(r["ad"])}’yı gez', 'Şehri gez')
    os.makedirs(f'{K}/ad/{r["id"]}', exist_ok=True)
    open(f'{K}/ad/{r["id"]}/index.html', 'w', encoding='utf-8').write(h)
    liste.append({'id': r['id'], 'ad': r['ad'], 'tur': r['tur'], 'il': r.get('il', ''), 'kisa': r['kisa'], 'lat': r['lat'], 'lon': r['lon']})
liste.sort(key=lambda x: x['ad'].replace('İ', 'I').replace('Ç', 'C').replace('Ş', 'S').replace('Ö', 'O').replace('Ü', 'U'))
json.dump(liste, open(f'{K}/ad/liste.json', 'w', encoding='utf-8'), ensure_ascii=False)
ix = bas(f'Memleketinin adı nereden geliyor? {len(liste)} şehrin adının hikâyesi | Gezgin', 'İstanbul, Ankara, İzmir ve daha fazlası: şehir adlarının anlamı, eski adları ve anlatılan hikâyeler. Memleketini ara.', '/ad/') + f'''<main class="wrap">
<h1>Memleketinin adı nereden geliyor?</h1><p>Şehrinin adını yaz; anlamını, eski adlarını ve anlatılan hikâyeleri gör.</p>
<a class="eak" href="/?eski=1"><span>📜</span><b>Eski adlar haritası</b><i>Konstantinopolis, Ankyra, Smyrna… Şehirlerin tarihteki adlarını haritada gör →</i></a>
<input class="ara" id="q" type="search" placeholder="Şehir ya da ilçe ara (ör. Trabzon)" autocomplete="off" aria-label="Şehir ara">
<ul class="lst" id="l">{''.join(f'<li data-a="{E(x["ad"].lower())}"><a href="/ad/{x["id"]}/"><b>{E(x["ad"])}</b><span>{E(x["kisa"])}</span></a></li>' for x in liste)}</ul>
<p class="not" id="yok" hidden>Bu yer henüz eklenmedi. Her gün yeni şehir ve ilçeler ekleniyor.</p>
<p class="not">Şu an {len(liste)} yer var; liste her gün büyüyor.</p></main>
<script>const n=s=>s.toLocaleLowerCase('tr').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/ı/g,'i');const q=document.getElementById('q'),L=[...document.querySelectorAll('#l li')];
q.oninput=()=>{{const v=n(q.value.trim());let k=0;L.forEach(li=>{{const g=!v||n(li.dataset.a).includes(v);li.hidden=!g;if(g)k++}});document.getElementById('yok').hidden=k>0}};</script>''' + SON
open(f'{K}/ad/index.html', 'w', encoding='utf-8').write(ix)
sm = open(f'{K}/sitemap.xml', encoding='utf-8').read()
for u in ['https://gezginharita.com/ad/'] + [f'https://gezginharita.com/ad/{x["id"]}/' for x in liste]:
    if f'<loc>{u}</loc>' not in sm:
        sm = sm.replace('</urlset>', f'<url><loc>{u}</loc></url>\n</urlset>')
open(f'{K}/sitemap.xml', 'w', encoding='utf-8').write(sm)
print(len(liste), 'sayfa')
