"""Gezgin gece görevi: her gece sıradaki yerler için Türkçe + İngilizce tanıtım videosu (Shorts) hazırlar.

Akış (yer başına):
  1. Vikidata/Vikipedi: yerin kimliği, Commons kategorisi ve Vikipedi metni (TR + EN)
  2. Commons: en iyi fotoğraflar (tools/video-kaynak.mjs)
  3. Gemini: yalnızca Vikipedi metnindeki bilgilerle 9 cümlelik anlatım + her cümleye uygun fotoğraf
  4. Gemini TTS: seslendirme (tools/tts.mjs, ses: Bodi)
  5. tools/shorts.py: 1080x1920 (sosyal medya) ve 720x1280 (site) video
  6. video/<ad>.mp4 + video/liste.json (site), cikti/paket/ (sabah paketi)

Ortam: GEMINI_API_KEY (zorunlu), GECE_SAYI (varsayılan 5), GECE_YERLER (isteğe bağlı: "Ad1|Ad2" — sıradan önce bunlar)
"""
import base64, io, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kalite  # noqa: E402
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cikti'); PAKET = os.path.join(OUT, 'paket'); KAYNAK = os.path.join(OUT, 'kaynak'); SES = os.path.join(OUT, 'ses')
for d in (PAKET, KAYNAK, SES): os.makedirs(d, exist_ok=True)
KEY = os.environ.get('GEMINI_API_KEY', '')
SAYI = int(os.environ.get('GECE_SAYI', '5'))
VOICE = os.environ.get('SES', 'Bodi')
UA = 'GezginRehber/1.0 (https://gezginharita.com/; promo videos)'
LISTE = os.path.join(ROOT, 'video', 'liste.json')
ATLA = os.path.join(ROOT, 'tools', 'gece-atla.json')
SITE_SINIR_MB = 850  # GitHub Pages sitesi en fazla 1 GB olabilir
API = 'https://generativelanguage.googleapis.com/v1beta'


def log(*a): print(*a, flush=True)


def http(url, data=None, headers=None, timeout=90, tries=4):
    h = {'User-Agent': UA, **(headers or {})}
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()
        except urllib.error.HTTPError as e:
            body = e.read()[:400].decode('utf8', 'ignore')
            if e.code in (429, 500, 502, 503, 504) and k < tries - 1: time.sleep(15 * (k + 1)); continue
            raise RuntimeError(f'HTTP {e.code}: {body}')
        except Exception:
            if k < tries - 1: time.sleep(5 * (k + 1)); continue
            raise


def jget(url): return json.loads(http(url))


def wd(params):
    return jget('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode({'format': 'json', **params}))


def wiki_text(lang, title):
    if not title: return ''
    d = jget(f'https://{lang}.wikipedia.org/w/api.php?' + urllib.parse.urlencode(
        {'format': 'json', 'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1, 'titles': title}))
    for p in d.get('query', {}).get('pages', {}).values(): return (p.get('extract') or '')[:9000]
    return ''


def dist(a, b, c, d):
    import math
    R = 6371000; p1, p2 = math.radians(a), math.radians(c); dp = p2 - p1; dl = math.radians(d - b)
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))


def slugify(s):
    s = unicodedata.normalize('NFKD', s.replace('ı', 'i').replace('İ', 'I')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] or 'yer'


# ---------------- aday yerler ----------------
def turkiye_yerleri():
    """data.js rehberlerindeki yerler (Türkiye). tools/gece-sira.txt'deki ünlü yerler önce gelir."""
    src = open(os.path.join(ROOT, 'data.js'), encoding='utf8').read()
    out = []
    for g in re.finditer(r"\{id:'([a-z0-9-]+)',il:'([^']+)'", src):
        gid, il = g.group(1), g.group(2)
        end = src.find("{id:'", g.end()); blok = src[g.end(): end if end > 0 else len(src)]
        for m in re.finditer(r"\['([^']+)','([^']+)','(hist|museum)',([\d.]+),([\d.]+)", blok):
            out.append({'tr': m.group(1), 'en': m.group(2), 'lat': float(m.group(4)), 'lon': float(m.group(5)), 'yer': il, 'ulke': 'Türkiye', 'country': 'Türkiye', 'kaynak': 'tr'})
    by = {o['tr']: o for o in out}; sira = []
    for l in open(os.path.join(ROOT, 'tools', 'gece-sira.txt'), encoding='utf8'):
        l = l.strip()
        if not l or l.startswith('#'): continue
        if '|' in l:
            tr, en, la, lo, il = [x.strip() for x in l.split('|')]
            sira.append({'tr': tr, 'en': en, 'lat': float(la), 'lon': float(lo), 'yer': il, 'ulke': 'Türkiye', 'country': 'Türkiye', 'kaynak': 'tr'})
        elif l in by: sira.append(by[l])
        else: log('sırada ama rehberde yok:', l)
    return sira


def dunya_yerleri():
    """world/<iso>.js: Vikidata'dan; site bağlantısı sayısına (ünlülük) göre sıralı."""
    wsrc = open(os.path.join(ROOT, 'world.js'), encoding='utf8').read()
    out = []
    for g in re.finditer(r'\{"id":"w-([a-z]+)","iso":"([A-Z]+)".*?"n":\["([^"]+)","([^"]+)"\]', wsrc):
        f = os.path.join(ROOT, 'world', g.group(1) + '.js')
        if not os.path.exists(f): continue
        for line in open(f, encoding='utf8'):
            line = line.strip().rstrip(',')
            if not line.startswith('["'): continue
            try: r = json.loads(line)
            except Exception: continue
            if r[2] not in ('hist', 'museum') or (r[10] or 0) < 60: continue
            if r[0] == g.group(3) or r[1] == g.group(4): continue
            if re.search(r'^(the )?(federal |former )?(capital|city|town|village|country|sovereign|city-state|municipality|commune|district)|capital of|city in|town in', r[6] or '', re.I): continue
            out.append({'tr': r[0], 'en': r[1], 'lat': r[3], 'lon': r[4], 'trw': r[7], 'enw': r[8], 'qid': r[11], 'sl': r[10],
                        'yer': g.group(3).upper(), 'ulke': g.group(3), 'country': g.group(4), 'kaynak': 'dunya'})
    return sorted(out, key=lambda o: -o['sl'])


def yapilanlar():
    l = json.load(open(LISTE, encoding='utf8')) if os.path.exists(LISTE) else []
    app = open(os.path.join(ROOT, 'app.js'), encoding='utf8').read()
    elle = re.findall(r"\[(-?[\d.]+),(-?[\d.]+),\d+,\[", app) + re.findall(r"'[a-z]+\|([^']+)'", app)
    return l, elle


def secilecekler():
    liste, elle = yapilanlar()
    atla = json.load(open(ATLA, encoding='utf8')) if os.path.exists(ATLA) else {}
    yapilmis_ad = {x for x in elle if isinstance(x, str)} | {v['t'][0] for v in liste}
    noktalar = [(v['at'][0], v['at'][1]) for v in liste] + [(float(a), float(b)) for a, b in (x for x in elle if isinstance(x, tuple))]
    def uygun(o):
        if o['tr'] in yapilmis_ad or o['en'] in yapilmis_ad or atla.get(o.get('qid') or o['tr'], 0) >= 2: return False
        return all(dist(o['lat'], o['lon'], a, b) > 200 for a, b in noktalar)
    ozel = [s.strip() for s in os.environ.get('GECE_YERLER', '').split('|') if s.strip()]
    yeni = [s.strip() for s in os.environ.get('GECE_YENIDEN', '').split('|') if s.strip()]
    tum = turkiye_yerleri() + dunya_yerleri()
    tr, dn = [o for o in tum if o['kaynak'] == 'tr' and uygun(o)], [o for o in tum if o['kaynak'] != 'tr' and uygun(o)]
    hepsi = tr + dn
    # yeniden: daha önce yapılmış bir yerin videosunu yeni biçimle baştan üret (aynı dosya adının üzerine yazar)
    sec = []
    for n in yeni:
        if ';' in n:   # listede olmayan yer: "TR adı;EN adı;enlem;boylam;il"
            a = [x.strip() for x in n.split(';')]
            sec.append({'tr': a[0], 'en': a[1], 'lat': float(a[2]), 'lon': float(a[3]), 'yer': a[4], 'ulke': 'Türkiye', 'country': 'Türkiye', 'kaynak': 'tr', 'yeniden': True})
        else: sec += [dict(o, yeniden=True) for o in tum if o['tr'] == n or o['en'] == n][:1]
    sec += [o for n in ozel for o in hepsi[:] if o['tr'] == n or o['en'] == n][:max(0, SAYI - len(sec))]
    # her gece: 3 Türkiye + 2 dünya (Türkiye listesi bitince hepsi dünyadan)
    while len(sec) < SAYI and (tr or dn):
        src = tr if (tr and (sum(1 for s in sec if s['kaynak'] == 'tr') < 3 or not dn)) else dn
        o = src.pop(0)
        if o not in sec and all(dist(o['lat'], o['lon'], s['lat'], s['lon']) > 200 for s in sec): sec.append(o)
    return sec, atla


# ---------------- Vikidata eşleştirme ----------------
def kimlik(o):
    """qid yoksa adla ara, koordinatı 3 km içinde olanı seç. Döner: qid, trw, enw, commons kategorisi."""
    qid = o.get('qid')
    if not qid:
        for ad, dil in ((o['tr'], 'tr'), (o['en'], 'en')):
            r = wd({'action': 'wbsearchentities', 'search': ad, 'language': dil, 'limit': 7, 'type': 'item'})
            ids = [x['id'] for x in r.get('search', [])]
            if not ids: continue
            e = wd({'action': 'wbgetentities', 'ids': '|'.join(ids), 'props': 'claims'})['entities']
            for i in ids:
                c = e[i].get('claims', {}).get('P625')
                if not c: continue
                v = c[0]['mainsnak'].get('datavalue', {}).get('value', {})
                if v and dist(o['lat'], o['lon'], v['latitude'], v['longitude']) < 3000: qid = i; break
            if qid: break
    if not qid: return None
    e = wd({'action': 'wbgetentities', 'ids': qid, 'props': 'claims|sitelinks'})['entities'][qid]
    sl = e.get('sitelinks', {})
    c = e.get('claims', {}).get('P625')
    v = c[0]['mainsnak'].get('datavalue', {}).get('value', {}) if c else {}
    if v and dist(o['lat'], o['lon'], v['latitude'], v['longitude']) < 5000: o['lat'], o['lon'] = v['latitude'], v['longitude']
    p373 = e.get('claims', {}).get('P373')
    kat = p373[0]['mainsnak']['datavalue']['value'] if p373 and 'datavalue' in p373[0]['mainsnak'] else ''
    return {'qid': qid, 'trw': sl.get('trwiki', {}).get('title') or o.get('trw'), 'enw': sl.get('enwiki', {}).get('title') or o.get('enw'), 'kat': kat}


def fotolar(slug, kat, ad):
    def calis(k):
        r = subprocess.run(['node', os.path.join(ROOT, 'tools', 'video-kaynak.mjs'), slug, k], env={**os.environ, 'KAYNAK_DIR': KAYNAK},
                           capture_output=True, text=True, timeout=900)
        log('   ', (r.stdout.strip().splitlines() or ['?'])[-1])
        mf = os.path.join(KAYNAK, slug, 'meta.json')
        return json.load(open(mf)) if os.path.exists(mf) else []
    m = calis(kat) if kat else []
    if len(m) < 10: m = calis('ara:' + ad) or m
    return m


# ---------------- Gemini ----------------
def gem(path, body, timeout=180):
    return json.loads(http(f'{API}/{path}', json.dumps(body).encode(), {'x-goog-api-key': KEY, 'content-type': 'application/json'}, timeout))


def metin_modeli():
    if os.environ.get('METIN_MODEL'): return os.environ['METIN_MODEL']
    d = json.loads(http(f'{API}/models?pageSize=200', headers={'x-goog-api-key': KEY}))
    ad = [m['name'].split('/')[-1] for m in d.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    ad = [n for n in ad if 'flash' in n and not re.search(r'tts|image|live|audio|embed|lite|thinking|exp', n)]
    ver = lambda n: float((re.search(r'gemini-([\d.]+)', n) or [0, 0])[1] or 0)
    ad.sort(key=lambda n: (-ver(n), 'preview' in n, len(n)))
    log('Metin modeli adayları:', ', '.join(ad[:5]))
    return ad[0] if ad else 'gemini-2.5-flash'


ISTEM = """Sen Gezgin adlı tarihi yerler uygulamasının kısa tanıtım videoları için metin yazarısın.
Yer: {tr} / {en} ({yer}, {country}).

KURALLAR:
- YALNIZCA aşağıdaki Vikipedi metinlerinde açıkça geçen bilgileri kullan. Metinde olmayan hiçbir tarih, sayı, isim, efsane ya da iddia ekleme. Emin olmadığın şeyi yazma.
- Tam 9 cümle yaz, her cümle en fazla 14 kelime (video 60 saniyeyi geçmesin).
- ANLATIM: Ansiklopedi gibi bilgi sıralama; izleyiciyi içine çeken bir HİKÂYE anlat. Kurallar:
  • İzleyiciye "sen" diye seslen, onu sahnenin içine koy ("Şu kapıdan geçtiğini düşün…", "Başını kaldır…").
  • Metindeki bilgilerden bir insan, bir olay ya da bir sır seç ve videoyu onun etrafında kur (kim yaptırdı, burada ne yaşandı, neden önemliydi).
  • Merak boşlukları bırak: bir cümle soruyu açsın, sonraki cevaplasın ("Ama asıl sır içerideydi." → "Harem: 400'den fazla oda…").
  • Mimari ayrıntı listesi YAPMA ("kapı birinci avluya açılır", "iki kuleli kapı geçiş sağlar" gibi kuru cümleler yok). Her cümle duygu ya da şaşkınlık uyandıran bir bilgi taşısın.
  • Rakamları çarpıcı karşılaştırmalarla ver ("bir şehir kadar insan", "400 yıl boyunca" gibi), ama yalnız metindeki rakamlarla.
  • Kısa, ritmik cümleler; arada çok kısa vurucu cümleler olabilir ("Ve bir gün her şey değişti.").
- 1. cümle bir KANCA: metindeki en şaşırtıcı bilgiyle izleyiciyi ilk 2 saniyede yakala (yerin adını söyleme; soru da olabilir).
- 2. cümle yerin nerede olduğunu söyleyip yerin adıyla bitsin (örnek biçim: "…, bir manastır var: Sümela.").
- 9. cümle merak bırakan, izleyiciyi oraya gitmeye çağıran bir kapanış olsun ("Oraya gittiğinde o avluda bir dakika dur ve dinle." gibi).
- KÖTÜ örnek (yazma): "Sarayın anıtsal girişi olan Saltanat Kapısı doğrudan birinci avluya açılır."
  İYİ örnek: "Bu duvarların ardında, 400 yıl boyunca bir imparatorluğun kaderi yazıldı." (yalnız metindeki bilgiyle)
- YALNIZCA Vikipedi metinlerinde açıkça geçen bilgileri kullan; hikâyeleştirirken bilgi uydurma, olmayan duygu ya da olay ekleme. Emin değilsen o cümleyi başka bir gerçek bilgiyle kur.
- SİYASET YOK: Cumhuriyet dönemi ve günümüz siyasetçilerinin, liderlerin, partilerin adını anma ("X'in emriyle", "X'in talimatıyla" gibi); olayı nötr anlat ("1924'te müzeye dönüştürüldü"). Din, etnik köken, savaş suçu, sınır anlaşmazlığı gibi tartışmalı konulara ve taraf tutan yorumlara girme. Tarihî hükümdarlar (ör. Fatih Sultan Mehmed, Justinianus) yapıyı yaptıran kişi olarak anılabilir.
- Türkçe ve İngilizce metin aynı bilgileri versin.
- Her cümlenin iki biçimi olsun: "yazi" (altyazı; sayılar rakamla, ör. 1985'te, 12.000) ve "soz" (seslendirme; Türkçede sayılar ve yıllar yazıyla, ör. "bin dokuz yüz seksen beşte"; İngilizcede rakam kalabilir).
- Fotoğraflar: her cümleye o cümleyi en iyi gösteren bir fotoğrafın numarasını seç. Yalnızca bu yeri gerçekten gösteren fotoğrafları kullan; harita, çizim, plan, tablo/gravür/heykel reprodüksiyonu (yerin kendisinde değilse), başka yer, yakın plan insan portresi, belge, çıplaklık ya da müstehcen içerik ve alakasız fotoğrafları KESİNLİKLE kullanma. Aynı fotoğraf en fazla 2 kez kullanılabilir. "son_foto" kapanış ekranının arka planı içindir (yerin genel görünümü).
- Bu yeri gösteren uygun fotoğraf 5'ten azsa ya da Vikipedi metni 9 cümleye yetmiyorsa sadece {{"yetersiz": true, "neden": "..."}} döndür.
- "kesfet_tr": yerin adının Türkçe belirtme hâli (ör. "Sümela'yı", "Efes'i", "Topkapı Sarayı'nı").
- "baslik": videonun başlığı, BÜYÜK HARFLE ve kısa (en fazla 18 karakter). "alt": il/şehir (TR) ya da ülke, BÜYÜK HARFLE.
- "aciklama": sosyal medya gönderisi için 1–2 cümlelik merak uyandıran açıklama + 5–7 uygun etiket (#gezgin dahil).

YALNIZCA şu JSON'u döndür:
{{"tr": {{"baslik": "...", "alt": "...", "kesfet_tr": "...", "cumleler": [{{"yazi": "...", "soz": "..."}}], "aciklama": "..."}},
 "en": {{"baslik": "...", "alt": "...", "cumleler": [{{"yazi": "...", "soz": "..."}}], "aciklama": "..."}},
 "fotolar": [9 adet fotoğraf numarası], "son_foto": numara}}

VİKİPEDİ (Türkçe):
{trtxt}

VİKİPEDİ (İngilizce):
{entxt}

FOTOĞRAFLAR (numara: Commons adı — açıklama; görselleri sırayla ekte):
{fliste}"""


def senaryo(model, o, trtxt, entxt, meta, kdir):
    parts = [{'text': ISTEM.format(tr=o['tr'], en=o['en'], yer=o['yer'], country=o['country'], trtxt=trtxt or '(yok)', entxt=entxt or '(yok)',
                                   fliste='\n'.join(f"{k + 1}: {m['baslik']} — {m.get('aciklama', '')[:120]}" for k, m in enumerate(meta)))}]
    for k, m in enumerate(meta):
        im = Image.open(os.path.join(kdir, m['dosya'])).convert('RGB'); im.thumbnail((448, 448))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=72)
        parts += [{'text': f'Fotoğraf {k + 1}:'}, {'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(b.getvalue()).decode()}}]
    d = gem(f'models/{model}:generateContent', {'contents': [{'role': 'user', 'parts': parts}],
                                                  'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.7}})
    txt = ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts'])
    return json.loads(txt)


def denetle(s, n):
    if s.get('yetersiz'): raise ValueError('yetersiz: ' + str(s.get('neden', ''))[:200])
    for l in ('tr', 'en'):
        c = s[l]['cumleler']
        if len(c) != 9 or any(not x.get('yazi') or not x.get('soz') or len(x['yazi'].split()) > 26 for x in c): raise ValueError(f'{l} cümleleri hatalı')
        if not s[l].get('baslik') or len(s[l]['baslik']) > 24: raise ValueError(f'{l} başlık hatalı')
    f = s['fotolar']
    if len(f) != 9 or any(not isinstance(x, int) or not 1 <= x <= n for x in f) or max(f.count(x) for x in f) > 2: raise ValueError('fotoğraf seçimi hatalı')
    if not isinstance(s.get('son_foto'), int) or not 1 <= s['son_foto'] <= n: s['son_foto'] = f[0]
    if not s['tr'].get('kesfet_tr'): raise ValueError('kesfet_tr yok')


# ---------------- ana akış ----------------
class KotaBitti(Exception): pass


def tts(ad, metin):
    f = os.path.join(SES, ad + '.txt'); open(f, 'w', encoding='utf8').write(f'# {ad}\n{metin}\n')
    r = subprocess.run(['node', os.path.join(ROOT, 'tools', 'tts.mjs')], cwd=SES, env={**os.environ, 'METIN': f, 'SES': VOICE},
                       capture_output=True, text=True, timeout=1200)
    log('   ', r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
    if r.returncode == 3: raise KotaBitti('Gemini ses kotası doldu')
    w = os.path.join(SES, 'ses', ad + '.wav')
    if not os.path.exists(w): raise RuntimeError('ses üretilemedi: ' + (r.stdout + r.stderr)[-300:])
    return w


def site_mb():
    return sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(ROOT) for f in fs
               if '.git' not in dp and 'node_modules' not in dp and 'cikti' not in dp and 'android' not in dp and 'mobile' not in dp) / 1e6


def kuyruk_hazirla(qid, kdir):
    """Yerin 'Aynı noktadan çek' noktası varsa videonun sonuna reklam kuyruğu için eski fotoğrafı indirir."""
    try:
        L = json.load(open(os.path.join(ROOT, 'zp-noktalar.json'), encoding='utf8')).get(qid)
        if not L: return None
        x = L[0]; f = os.path.join(kdir, 'zp-eski.jpg'); os.makedirs(kdir, exist_ok=True)
        for u in (x.get('src'), x.get('src2')):
            try: open(f, 'wb').write(http(u)); Image.open(f).verify(); break
            except Exception as e: log('    kuyruk fotoğrafı indirilemedi:', e); f = None
        return {'foto': f, 'yil': x.get('yil'), 'kredi': (x.get('kay') or '').split(' · Nokta')[0]}
    except Exception as e:
        log('    kuyruk atlandı:', e); return None


def yap(o, model):
    k = kimlik(o)
    if not k: raise RuntimeError('Vikidata kaydı bulunamadı')
    slug = slugify(o['en'])
    pj = os.path.join(ROOT, 'video', 'paylasim.json')
    eski = [v for v in (json.load(open(LISTE, encoding='utf8')) if os.path.exists(LISTE) else []) + (json.load(open(pj, encoding='utf8')) if os.path.exists(pj) else [])
            if o.get('yeniden') and o['tr'] in v.get('t', [])]
    if eski: slug = eski[0]['f']
    else:
        while os.path.exists(os.path.join(ROOT, 'video', slug + '.mp4')): slug += '-2'
    trtxt, entxt = wiki_text('tr', k['trw']), wiki_text('en', k['enw'])
    if len(trtxt) + len(entxt) < 1500: raise RuntimeError('Vikipedi metni çok kısa')
    meta = fotolar(slug, k['kat'], o['en'])
    if len(meta) < 6: raise RuntimeError(f'yeterli fotoğraf yok ({len(meta)})')
    kdir = os.path.join(KAYNAK, slug)
    s = None
    for t in range(2):
        try: s = senaryo(model, o, trtxt, entxt, meta, kdir); denetle(s, len(meta)); break
        except ValueError as e:
            if 'yetersiz' in str(e): raise RuntimeError(str(e))
            log('    senaryo yeniden:', e); s = None
    if not s: raise RuntimeError('senaryo üretilemedi')
    foto = [meta[i - 1]['dosya'] for i in s['fotolar']]; son_foto = meta[s['son_foto'] - 1]['dosya']
    adlar = {'tr': (s['tr']['kesfet_tr'], o['tr']), 'en': (o['en'], o['en'])}
    kuy = None  # 'Aynı noktadan çek' kuyruğu kullanıcı isteğiyle kaldırıldı (kuyruk_hazirla duruyor)
    sonuc, tasi = {}, []
    for l in ('tr', 'en'):
        L = s[l]
        if l == 'tr':
            bit_soz = f"Kaydet, birlikte gideceğin kişiye gönder. {L['kesfet_tr']} ve yakınındaki tarihi yerleri Gezgin'de keşfet: gezginharita nokta kom."
            son = f"{L['kesfet_tr']} ve yakınındaki<br>tarihi yerleri keşfet"
        else:
            bit_soz = f"Save this and send it to someone you'd go with. Discover {o['en']} and the historic places around it with Gezgin: gezginharita dot com."
            son = f"Discover {o['en']} and<br>the historic places around it"
        ses = tts(f'{slug}-{l}', '\n\n'.join([c['soz'] for c in L['cumleler']] + [bit_soz]))
        ayar = {'slug': slug, 'lang': l, 'ses': ses, 'kaynak': kdir, 'baslik': L['baslik'].upper(), 'alt': L['alt'].upper(), 'son': son,
                'son_foto': son_foto, 'cumleler': [c['yazi'] for c in L['cumleler']] + [bit_soz], 'fotolar': foto,
                'dosya': f'gezgin-{slug}' + ('' if l == 'tr' else '-en'), 'baslik_cumle': 1,
                'giris': {'lat': o['lat'], 'lon': o['lon'], 'ad': o['tr'] if l == 'tr' else o['en'], 'klasor': os.path.join(OUT, 'harita', slug)}}
        if kuy and os.path.exists(os.path.join(ROOT, 'tools', 'ses', f'kuyruk-{l}.wav')):
            ayar['kuyruk'] = {**kuy, 'ses': os.path.join(ROOT, 'tools', 'ses', f'kuyruk-{l}.wav')}
        af = os.path.join(OUT, f'{slug}-{l}.json'); json.dump(ayar, open(af, 'w', encoding='utf8'), ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'shorts.py'), af], env={**os.environ, 'SHORTS_OUT': os.path.join(OUT, 'video')},
                           capture_output=True, text=True, timeout=3600)
        if r.returncode: raise RuntimeError('video üretilemedi: ' + r.stderr[-500:])
        vd = os.path.join(OUT, 'video', f'{slug}-{l}'); ad = ayar['dosya']
        hedef = slug if l == 'tr' else slug + '-en'
        tasi.append((os.path.join(vd, ad + '-web.mp4'), os.path.join(ROOT, 'video', hedef + '.mp4'), (720, 1280)))
        tasi.append((os.path.join(vd, ad + '-poster.jpg'), os.path.join(ROOT, 'video', hedef + '.jpg'), None))
        tasi.append((os.path.join(vd, ad + '-shorts.mp4'), os.path.join(PAKET, ad + '.mp4'), (1080, 1920)))
        sonuc[l] = {'dosya': ad + '.mp4', 'baslik': L['baslik'], 'aciklama': L['aciklama']}
        log(f'    ✓ {l} videosu üretildi')
    # KALİTE KONTROLÜ: iki dildeki dört dosyanın hepsi temiz değilse hiçbiri siteye ya da pakete girmez
    sorun = []
    for kay, _, boy in tasi:
        if boy: sorun += [f'{os.path.basename(kay)}: {x}' for x in kalite.kontrol(kay, boy)]
    if sorun: raise RuntimeError('kalite kontrolünden geçmedi — ' + '; '.join(sorun)[:400])
    for kay, hed, _ in tasi: os.replace(kay, hed)
    log('    ✓ kalite kontrolü temiz, siteye eklendi')
    return {'id': k['qid'], 'f': slug, 'en': slug + '-en', 't': [o['tr'], o['en']], 'at': [round(o['lat'], 5), round(o['lon'], 5), 150, [o['tr'], o['en']]],
            'tarih': time.strftime('%Y-%m-%d'), 'paket': f"gece-{time.strftime('%Y-%m-%d')}-{os.environ.get('GITHUB_RUN_NUMBER', '')}", 'kalite': 'temiz',
            'paylas': {'tr': s['tr']['aciklama'], 'en': s['en']['aciklama'], 'konum': [o['tr'], o['en']]}}, sonuc


def main():
    if not KEY: sys.exit('GEMINI_API_KEY yok')
    if site_mb() > SITE_SINIR_MB:
        log(f'Site boyutu {site_mb():.0f} MB; 1 GB sınırına yaklaşıldı, yeni video eklenmedi.'); open(os.path.join(OUT, 'ozet.md'), 'w').write('Site boyut sınırına yaklaşıldı; bu gece video eklenmedi.\n'); return
    sec, atla = secilecekler()
    log('Bu gecenin yerleri:', ', '.join(o['tr'] for o in sec))
    model = metin_modeli(); log('Metin modeli:', model)
    liste = json.load(open(LISTE, encoding='utf8')) if os.path.exists(LISTE) else []
    rapor, basarili = [], 0
    for o in sec:
        log(f"\n▶ {o['tr']} ({o['yer']})")
        try:
            kayit, sonuc = yap(o, model)
            if o.get('yeniden'): liste = [v for v in liste if v.get('f') != kayit['f']]
            liste.append(kayit); json.dump(liste, open(LISTE, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
            basarili += 1
            rapor.append(f"## {o['tr']} / {o['en']}\n\n**Türkçe** — `{sonuc['tr']['dosya']}`\n\n{sonuc['tr']['aciklama']}\n\n**English** — `{sonuc['en']['dosya']}`\n\n{sonuc['en']['aciklama']}\n")
        except KotaBitti as e:
            log('   ⏸', e, '— kalan yerler sonraki geceye kaldı'); rapor.append(f"## ⏸ {o['tr']}\n\nGoogle ses kotası doldu; bu yer ve kalanlar sonraki geceye kaldı.\n"); break
        except Exception as e:
            log('   ✗', str(e)[:300]); key = o.get('qid') or o['tr']; atla[key] = atla.get(key, 0) + 1
            rapor.append(f"## ✗ {o['tr']}\n\nHazırlanamadı: {str(e)[:200]}\n")
    json.dump(atla, open(ATLA, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    open(os.path.join(OUT, 'ozet.md'), 'w', encoding='utf8').write(
        f"# Gezgin gece paketi — {time.strftime('%d.%m.%Y')}\n\n{basarili} yer hazırlandı (her biri Türkçe + İngilizce). Hepsi otomatik ses ve görüntü kontrolünden geçti ve siteye eklendi; kontrolden geçmeyenler eklenmedi. "
        "aşağıdaki dosyalar TikTok / Instagram / YouTube Shorts için 1080×1920.\n\n" + '\n'.join(rapor) +
        "\n---\nFotoğraflar: Wikimedia Commons (her videonun sonundaki jenerikte fotoğrafçılar yazılı). Bilgiler: Vikipedi.\n")
    log(f'\nBitti: {basarili}/{len(sec)}')


if __name__ == '__main__':
    main()
