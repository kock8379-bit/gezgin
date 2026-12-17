#!/usr/bin/env python3
"""“Tarihte bugün” sayfaları: tools/tarihte/MM-DD.json → tarihte-bugun/<gün>-<ay>/index.html (366 sayfa),
tarihte-bugun/index.html ve sitemap.
Veri: Vikipedi “tarihte bugün” (tools/tarihte_cek.py ile Actions'ta indirilir). Metinler CC BY-SA 4.0; sayfada kaynak gösterilir.
Süzgeç: doğduğun gün sayfasındaki KOTU/KOTU_EN/POL kuralları (siyaset, şiddet, din, etnik konu yok)."""
import json, os, re, html, glob
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
AYS = ['ocak', 'subat', 'mart', 'nisan', 'mayis', 'haziran', 'temmuz', 'agustos', 'eylul', 'ekim', 'kasim', 'aralik']
GUN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# Süzgeçleri doğduğun gün sayfasından al (tek yerde tutulsun)
dg = open(f'{K}/dogdugun-gun/index.html', encoding='utf-8').read()
def rx(ad):
    m = re.search(r'const ' + ad + r'=/(.*?)/i;', dg)
    return re.compile(m.group(1), re.I)
KOTU, KOTU_EN, POL = rx('KOTU'), rx('KOTU_EN'), rx('POL')
# Bu sayfalara özel ek süzgeç: siyaset, ittifak, savaş/fetih, hanedan, din, salgın
EX = re.compile(r'nato|varşova|cento|paktı|parlamento|anlaşma|antlaşma|ittifak|itilaf|iltica|devlet|cumhuriyet|imparatorlu|krallı|kuvvetleri|ele geçir|batır|zırhlı|donanma|filo|muharebe|cephe|kuşat|fethet|fethi|teslim|zafer|padişah|saltanat|sultan|halife|tahta|hükümdar|papa|konsil|kardinal|vatikan|koronavirüs|salgın|pandemi|konferans|bakanlığı|bakanı|nazır|vezir|sadrazam|elçi|büyükelçi|sınır|toprak|bölge|eyalet|koloni|sömürge|referandum|oylama|yasa|lider|komünist|sovyet|faşist|ırk|köle|kriz|borsa çök|ekonomik depresyon|büyük buhran|istiklal|millî mücadele|tbmm|mebus|kasırga|yaralı|kayıp|çıkarma|müttefik|inönü|atatürk|menderes|özal|demirel|ecevit|erdoğan|celal bayar|gürsel|başkanvekil|grup başkan|atadı|atandı|islam|islâm|hristiyan|yahudi|budist|zorunlu|vatandaş|göç|ilan et|ilan edildi|bombard|hava saldır|soykırım|esir|politik|siyas|başkanlı|başkan yardımc|başkanlarından|imparator|taç giy|avrupa birliği|\bab\b|abd kongre|sefer|birleşmiş milletler|üye oldu|üyeliğ|başkan \w+ \w|ab üye|ab ilişki|bağımsız bir ulus|yargıtay|örgüt|özelleştirme|marksist|muhafazakâr|eylemci|aktivist|istihbarat|halefi|para birliği|katılım ortaklığı|schuman|avrupa günü|han,? moğol|şah,', re.I)
DIN = re.compile(r'imam|mezheb|şeyh|ruhban|rahip|piskopos|vaiz|aziz|evliya|tarikat|peygamber|devlet adamı|luftwaffe|wehrmacht|subay|komutan|paşa|nazi|ajan|casus|mafya|gangster', re.I)
ONEM = re.compile(r'nobel|akademi ödül|oscar|grammy|olimpiyat|dünya şampiyon', re.I)
MESLEK = re.compile(r'şarkıcı|oyuncu|aktör|aktris|yazar|şair|ressam|heykeltıraş|besteci|yönetmen|bilim|fizikçi|kimyager|matematikçi|astronom|mimar|mucit|mühendis|müzisyen|piyanist|filozof|komedyen|sunucu|fotoğrafçı|tasarımcı', re.I)
# Siyasi/tarihî olaylar artık var (kullanıcı kararı, 14 Ara). Yine de dışarıda kalanlar:
# ölüm/şiddet/afet/suç, etnik ve dinî hassas konular. Siyasi satır yalnızca kendi Vikipedi maddesine bağlıysa girer.
HASSAS = re.compile(r'öldürül|saldır|bomba|terör|katliam|suikast|idam|infaz|deprem|kaza|düştü|çarptı|batt|batır|yaralan|yaralı|rehine|intihar|soykırım|kıyım|pkk|tutukla|gözaltı|kaçırıl|sel |selde|felaket|yangın|tecavüz|taciz|istismar|uyuşturucu|skandal|lewinsky|cinayet|suç|kovalamaca|ölen|kasırga|bombard|mülteci|sürgün|kürt|ermeni|tunceli|dersim|şeriat|mezhep|cami|kilise|aziz|imam|şeyh|rahip|piskopos|papa |tarikat|nazi|hitler|luftwaffe|wehrmacht|mafya|gangster|islam|islâm|hristiyan|yahudi|din adamı|teolog|peygamber|kardinal|işgal|rehin|darbe|cunta|kenan evren|millî birlik komitesi|milli birlik komitesi|muhtıra|12 eylül|iadesi|azınlık|kanser|hastalı|teşhis|çarpışma|çatışma|yılmaz güney|ihanet|sıkıyönetim|idam|kaçır|firar|öcalan|devrimci|dev-genç|kurtuluş ordusu|kurtuluş partisi|komünist|marksist|kapatma|dava |davası|devlet güvenlik mahkemesi|söyledi|ayrılıkçı|kanlı|casus|ak parti|adalet ve kalkınma|chp|cumhuriyet halk|demokrat parti|anavatan|doğru yol|mhp|hdp|refah partisi|fazilet|saadet partisi|işçi partisi|işçi ve çiftçi|halk kurtuluş|siyasal hak|miting|protesto|hiv|olaylı|rejim|parti|\bdedi\b|ucube|bildirdi|erken seçim|genel seçim|milletvekil|azled|tahliye|buluştu|zina|sakıncalı|tepki', re.I)
OLUM = re.compile(r'ölü|öldü|ölüm|hayatını kaybet|yaşamını (yitir|kaybet)|can verdi|ölen', re.I)
# 14 Ara kullanıcı kararı: siyaset, din, hanedan, savaş/ittifak ve ölümlü olaylar da girer (doğru olanlar).
# Bu tür satırlar yalnız kendi Vikipedi maddesine bağlıysa girer. Hiç girmeyenler: etnik gerilim (Kürt/Ermeni/PKK/Dersim),
# soykırım iddiaları, cinsel suç, uyuşturucu/aşırı doz, intihar, magazin skandalı.
# 17 Ara denetimi: katliam/pogrom (etnik gerilim), kendini yakma (intihar), yolsuzluk/rüşvet (skandal),
# cinsel suç ve yetişkin içerik, derin devlet/kontrgerilla da kesin dışarıda.
SERT = re.compile(r'kürt|ermeni|pkk|öcalan|dersim|tunceli|soykırım|tecavüz|taciz|istismar|uyuşturucu|aşırı doz|intihar|lewinsky|skandal|mafya|gangster|kovalamaca|zina'
                  r'|katliam|katled|pogrom|kendini yak|yakarak intihar|yolsuzluk|rüşvet|zimmet|derin devlet|kontrgerilla|cinsel (ilişki|içerik|saldırı|suç|yaşam)|okul saldırısı|sabra|şatilla', re.I)
EK = re.compile(r'aziz|azize|şehit|bayram|kandil|oruç|noel|paskalya|ramazan|kurban|hicri|ulusal gün|zafer|kurtuluş|anma|işgal|bağımsızlık', re.I)

def slug(a, g): return f'{g}-{AYS[a]}'
def de(n):
    """1973'te, 1994'te, 2010'da, 1900'de"""
    s = str(n)
    if s.endswith('000'): return s + "'de"
    if s.endswith('00'): return s + "'de"
    if s[-1] == '0':
        return s + {'1': "'da", '2': "'de", '3': "'da", '4': "'ta", '5': "'de", '6': "'ta", '7': "'te", '8': "'de", '9': "'da"}[s[-2]]
    return s + {'1': "'de", '2': "'de", '3': "'te", '4': "'te", '5': "'te", '6': "'da", '7': "'de", '8': "'de", '9': "'da"}[s[-1]]

AYEK = {'Ocak': "'ta", 'Şubat': "'ta", 'Mart': "'ta", 'Nisan': "'da", 'Mayıs': "'ta", 'Haziran': "'da", 'Temmuz': "'da", 'Ağustos': "'ta", 'Eylül': "'de", 'Ekim': "'de", 'Kasım': "'da", 'Aralık': "'ta"}

def temiz(t):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t

def olay(v, a):
    tr = v.get('tr', {})
    seen, out = [], []
    for x in (tr.get('selected', []) + tr.get('events', [])):
        t, y = temiz(x['t']), x.get('y')
        if not y or len(t) < 15 or SERT.search(t):
            continue
        if (KOTU.search(t) or EX.search(t) or HASSAS.search(t) or OLUM.search(t)) and not x.get('p'):
            continue
        w = {z[:5] for z in re.findall(r'\w{5,}', t.lower())}
        if any(yy == y and len(w & ww) >= max(2, min(len(w), len(ww)) * .35) for yy, ww in seen):
            continue
        seen.append((y, w)); out.append((y, t, x.get('p', [])))
    out.sort(key=lambda z: -z[0])
    return out

def dogan(v):
    tr = v.get('tr', {})
    out, seen = [], set()
    for x in tr.get('births', []):
        t, y = temiz(x['t']), x.get('y')
        if not y or len(t) < 8 or SERT.search(t) or t in seen:
            continue
        seen.add(t)
        puan = (3 if re.search(r'\bTürk', t) else 0) + (2 if ONEM.search(t) else 0) + (1 if MESLEK.search(t) else 0) - (1 if 'futbolcu' in t and 'millî' not in t and 'Türk' not in t else 0)
        out.append((puan, y, t))
    out.sort(key=lambda z: -z[0])
    out = sorted(out[:40], key=lambda z: -z[1])
    return [(y, t) for _, y, t in out]

def ozel(v):
    out = []
    for x in v.get('tr', {}).get('holidays', []):
        t = temiz(x['t'])
        if t and not SERT.search(t):
            out.append(t)
    return out[:6]

def wl(p):
    return f'https://tr.wikipedia.org/wiki/{p.replace(" ", "_")}'

CSS = open(f'{K}/tools/ad_yap.py', encoding='utf-8').read().split("CSS = '''", 1)[1].split("'''", 1)[0]
CSS = CSS.replace('</style>', '''.ol{list-style:none;padding:0;margin:0}.ol li{display:flex;gap:14px;padding:11px 0;border-bottom:1px solid var(--line)}.ol b{font:800 18px Georgia,serif;color:var(--br);min-width:52px}
.ol a{color:inherit}.gz{display:flex;justify-content:space-between;gap:10px;margin:26px 0}.gz a{color:var(--br);font-weight:700;text-decoration:none}
.ay{display:grid;grid-template-columns:repeat(auto-fill,minmax(42px,1fr));gap:6px;margin:6px 0 18px}.ay a{display:block;text-align:center;padding:8px 0;border-radius:10px;background:var(--card);border:1px solid var(--line);color:inherit;text-decoration:none}.ay a.b{background:#7a2e1d;color:#fff}
.cev a{color:var(--br);font-weight:700}.dg{background:linear-gradient(135deg,#2b1d4e,#5b3c8f);color:#fff;border-radius:18px;padding:18px 20px;margin:22px 0}.dg p{margin:0 0 10px}.dg a{background:#fff;color:#2b1d4e}</style>''')

def bas(t, d, url, ek=''):
    return f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1d"><title>{E(t)}</title><meta name="description" content="{E(d)}"><link rel="canonical" href="https://gezginharita.com{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Gezgin"><meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(d)}"><meta property="og:url" content="https://gezginharita.com{url}"><meta property="og:image" content="https://gezginharita.com/icon-512.png"><meta property="og:locale" content="tr_TR">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/icon-192.png">{ek}{CSS}</head><body>
<nav><div class="wrap"><a class="l" href="/">Gezgin</a><a href="/tarihte-bugun/">Tarihte bugün</a></div></nav>'''

SON = '''<footer class="wrap">Gezgin · <a href="/gizlilik.html">Gizlilik</a> · Bu sayfa çerez ya da izleme kullanmaz. Olay ve doğum bilgileri <a href="https://tr.wikipedia.org" rel="nofollow">Vikipedi</a>'den derlendi (<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.tr" rel="nofollow">CC BY-SA 4.0</a>); siyasi, dinî ve ölümlü olaylar yalnızca kendi Vikipedi maddesine bağlıysa yer alır; etnik gerilim ve cinsel suç içeren satırlar alınmaz.</footer></body></html>\n'''

gunler = []
for a in range(12):
    for g in range(1, GUN[a] + 1):
        gunler.append((a, g))
veri = {}
for a, g in gunler:
    f = f'{K}/tools/tarihte/{a + 1:02d}-{g:02d}.json'
    if os.path.exists(f):
        veri[(a, g)] = json.load(open(f, encoding='utf-8'))

uret = 0
for i, (a, g) in enumerate(gunler):
    if (a, g) not in veri:
        continue
    v = veri[(a, g)]
    tarih = f'{g} {AY[a]}'
    O, D, Z = olay(v, a), dogan(v), ozel(v)
    if len(O) + len(D) < 5:
        print('az veri, atlandı:', tarih)
        continue
    url = f'/tarihte-bugun/{slug(a, g)}/'
    ek_ = AYEK[AY[a]]
    t = f"{tarih}{ek_} Ne Oldu? Tarihte Bugün Olaylar ve Doğanlar | Gezgin"
    def kis(x, n):
        x = x.rstrip('.')
        return x if len(x) <= n else x[:n].rsplit(' ', 1)[0] + '…'
    d = f"Tarihte {tarih}: {de(O[0][0])} {kis(O[0][1], 75)}. {tarih} doğumlu ünlüler ve o gün yaşanan {len(O[:40])} olay." if O else f"{tarih} doğumlu ünlüler ve tarihte {tarih}{ek_} yaşanan olaylar."
    d = d[:160]
    oncek = gunler[i - 1]; sonr = gunler[(i + 1) % len(gunler)]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Gezgin", "item": "https://gezginharita.com/"},
        {"@type": "ListItem", "position": 2, "name": "Tarihte bugün", "item": "https://gezginharita.com/tarihte-bugun/"},
        {"@type": "ListItem", "position": 3, "name": tarih, "item": f"https://gezginharita.com{url}"}]}
    h = bas(t, d, url, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    h += f'''<main class="wrap"><div class="k">TARİHTE BUGÜN</div>
<h1>{tarih}{ek_} ne oldu?</h1>
<p class="cev">{f'Tarihte {tarih}{ek_} yaşanan {len(O[:40])} olay ve bu tarihte doğan {len(D[:40])} ünlü.' if O else (f'{tarih} doğumlu {len(D[:40])} ünlü' + (' ve bu günün özel günleri.' if Z else '.'))}</p>
<div class="dg"><p><b>🎂 {tarih} doğumlu musun?</b><br>Doğduğun gece gökyüzünün, Ay'ın ve dünyanın nasıl göründüğünü gör.</p><a class="cta" href="/dogdugun-gun/?g={g}&amp;a={a + 1}">Doğduğun günü gör →</a></div>
''' + (f'''<h2>Tarihte {tarih}: olaylar</h2><ul class="ol">{''.join(f'<li><b>{y}</b><span>{E(tt)}' + (f' <a href="{E(wl(p[0]))}" rel="nofollow" aria-label="Vikipedi">↗</a>' if p else '') + '</span></li>' for y, tt, p in O[:40])}</ul>''' if O else '')
    if D:
        h += f'''<h2>{tarih} doğumlu ünlüler</h2><ul class="ol">{''.join(f'<li><b>{y}</b><span>{E(tt)}</span></li>' for y, tt in D[:40])}</ul>'''
    if Z:
        h += f'''<h2>{tarih} özel günleri</h2><ul class="ol">{''.join(f'<li><span>{E(tt)}</span></li>' for tt in Z)}</ul>'''
    h += f'''<div class="gz"><a href="/tarihte-bugun/{slug(*oncek)}/">← {oncek[1]} {AY[oncek[0]]}</a><a href="/tarihte-bugun/">Tüm günler</a><a href="/tarihte-bugun/{slug(*sonr)}/">{sonr[1]} {AY[sonr[0]]} →</a></div>
<p><a class="cta s" href="/">🗺️ Tarihi yerler haritası</a><button class="cta s" id="pay">🔗 Paylaş</button></p>
<p class="not">Kaynak: <a href="{E(wl(f"{g} {AY[a]}"))}" rel="nofollow">Vikipedi – {tarih}</a>.</p></main>
<script>document.getElementById('pay').onclick=async()=>{{const u=location.origin+location.pathname;try{{if(navigator.share)await navigator.share({{title:document.title,url:u}});else{{await navigator.clipboard.writeText(u);document.getElementById('pay').textContent='✓ Bağlantı kopyalandı'}}}}catch(e){{}}}};</script>''' + SON
    os.makedirs(f'{K}/tarihte-bugun/{slug(a, g)}', exist_ok=True)
    open(f'{K}/tarihte-bugun/{slug(a, g)}/index.html', 'w', encoding='utf-8').write(h)
    uret += 1

# Dizin sayfası: bugünü öne çıkarır
ay_html = ''
for a in range(12):
    ay_html += f'<h2>{AY[a]}</h2><div class="ay">' + ''.join(
        f'<a href="/tarihte-bugun/{slug(a, g)}/" data-t="{a + 1}-{g}">{g}</a>' for g in range(1, GUN[a] + 1)
        if os.path.exists(f'{K}/tarihte-bugun/{slug(a, g)}/index.html')) + '</div>'
ix = bas('Tarihte Bugün: Yılın Her Günü Ne Oldu? | Gezgin', 'Tarihte bugün ne oldu? Yılın 366 günü için o gün yaşanan olaylar ve o gün doğan ünlüler. Bir gün seç ya da doğum gününe bak.', '/tarihte-bugun/') + f'''<main class="wrap">
<h1>Tarihte bugün</h1><p class="cev" id="bg">Bir gün seç: o gün tarihte neler olduğunu ve kimlerin doğduğunu gör.</p>
<div class="dg"><p><b>🎂 Doğduğun gün ne oldu?</b><br>Doğum tarihini yaz; o gece gökyüzü, Ay ve dünyada olanlar.</p><a class="cta" href="/dogdugun-gun/">Doğduğun günü gör →</a></div>
{ay_html}</main>
<script>try{{const d=new Date(),k=(d.getMonth()+1)+'-'+d.getDate(),a=document.querySelector('[data-t="'+k+'"]');if(a){{a.classList.add('b');const b=document.getElementById('bg');b.innerHTML='Bugün <a href="'+a.getAttribute('href')+'">'+a.textContent+' '+a.closest('.ay').previousElementSibling.textContent+'</a>: tarihte bugün neler oldu? →'}}}}catch(e){{}}</script>''' + SON
open(f'{K}/tarihte-bugun/index.html', 'w', encoding='utf-8').write(ix)

sm = open(f'{K}/sitemap.xml', encoding='utf-8').read()
for u in ['https://gezginharita.com/tarihte-bugun/'] + [f'https://gezginharita.com/tarihte-bugun/{slug(a, g)}/' for a, g in gunler if os.path.exists(f'{K}/tarihte-bugun/{slug(a, g)}/index.html')]:
    if f'<loc>{u}</loc>' not in sm:
        sm = sm.replace('</urlset>', f'<url><loc>{u}</loc></url>\n</urlset>')
open(f'{K}/sitemap.xml', 'w', encoding='utf-8').write(sm)
print(uret, 'gün sayfası')
