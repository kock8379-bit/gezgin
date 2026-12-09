"""Gezgin özellik tanıtım videoları – "Bunu biliyor muydunuz?" ile açılan, uygulama tanıtımı tarzında 9:16 videolar.
Her video: 1) fotoğraf üstünde ilginç bir bilgi (kanca)  2) telefonda özelliğin kendisi (canlı siteden çekim)  3) kapanış kartı.
Seslendirme: ses/<video>-N(-en).wav (tools/ses/tanitim2.txt).  Çıktı: cikti/gezgin-<video>(-en).mp4 ve kapak .jpg
Kullanım: VIDEOLAR=zaman,gizli,ai DILLER=tr,en python3 tools/tanitim2.py"""
import base64, os, subprocess, sys, wave, urllib.request
from io import BytesIO
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from ses_temizle import temizle
from playwright.sync_api import sync_playwright

SITE = os.environ.get('SITE', 'https://gezginharita.com/')
OUT, TMP, FPS, W, H = 'cikti', 'tanitim2-tmp', 30, 1080, 1920
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

# telefon ekranı yerleşimi
PW_, PH_ = 760, 1351            # ekran
BZ = 16                         # çerçeve kalınlığı
PX, PY = (W - PW_) // 2 - BZ, 470  # çerçevenin sol üst köşesi

CFG = {
 'zaman': {'bg': '#f4e7d3', 'acc': '#7a2e1d', 'hook': '', 'tr': {
    'fact': 'Ayasofya, neredeyse <b>bin yıl</b> boyunca dünyanın en büyük katedraliydi.',
    'cap': ['Gezgin Zaman ile<br>geçmişe yolculuk', 'Yıl yıl eski<br>görüntüler', 'Dün ⇆ Bugün', 'Tarih çizelgesi<br>cebinde'], 'end': 'Gezgin Zaman'},
   'en': {'fact': 'Hagia Sophia was the world’s largest cathedral for nearly <b>a thousand years</b>.',
    'cap': ['Travel back in time<br>with Gezgin Time', 'Old images,<br>year by year', 'Then ⇆ Now', 'A timeline<br>in your pocket'], 'end': 'Gezgin Time'}},
 'gizli': {'bg': '#e3efe9', 'acc': '#2e6b5e', 'hook': 'wiki:Kayaköy', 'tr': {
    'fact': 'Fethiye’nin hemen yanında, yüzlerce taş evi <b>bomboş</b> duran bir hayalet köy var: <b>Kayaköy</b>.',
    'cap': ['💎 Gizli cennetler<br>tek listede', 'Doğrulanmış bilgi,<br>tek dokunuşta', 'Sen de öner!'], 'end': '💎 Gizli cennetler'},
   'en': {'fact': 'Right next to Fethiye lies a ghost village with hundreds of <b>empty</b> stone houses: <b>Kayaköy</b>.',
    'cap': ['💎 Hidden gems<br>in one list', 'Verified info,<br>one tap away', 'Suggest one too!'], 'end': '💎 Hidden gems'}},
 'ai': {'bg': '#ece6f6', 'acc': '#5b3f99', 'hook': 'wiki:Cappadocia', 'tr': {
    'fact': 'Gezgin’de <b>2.200’den fazla</b> tarihi yer ve müze var. Hepsinden plan çıkarmak saatler sürebilir.',
    'cap': ['Gezgin AI’a sor', 'Yalnızca gerçek<br>yerlerden öneri', 'Saat saat<br>gün planı'], 'end': '✨ Gezgin AI'},
   'en': {'fact': 'Gezgin has <b>more than 2,200</b> historic places and museums. Planning from all of them could take hours.',
    'cap': ['Ask Gezgin AI', 'Only real places,<br>never made up', 'An hour-by-hour<br>day plan'], 'end': '✨ Gezgin AI'}},
 'rehber': {'bg': '#f6e9dc', 'acc': '#9a4a1f', 'hook': 'wiki:Safranbolu', 'tr': {
    'fact': 'Safranbolu’nun tarihi kenti <b>1994’ten beri</b> UNESCO Dünya Mirası listesinde.',
    'cap': ['81 ilin hepsine<br>şehir rehberi', 'Görülecek yerler,<br>kısa hikâyeleriyle', 'Listene ekle,<br>rotanı aç'], 'end': 'Şehir rehberleri'},
   'en': {'fact': 'The historic town of Safranbolu has been a UNESCO World Heritage Site <b>since 1994</b>.',
    'cap': ['A city guide for all<br>81 provinces', 'Must-see places<br>with short stories', 'Save them, open<br>your route'], 'end': 'City guides'}},
 'pasaport': {'bg': '#e6ecf5', 'acc': '#1d2a44', 'hook': 'wiki:Ani', 'tr': {
    'fact': 'Türkiye’de UNESCO Dünya Mirası listesinde <b>20’den fazla</b> yer var. Sen kaçını gezdin?',
    'cap': ['Gezgin Pasaportu', 'Yerinde damga al,<br>rozet topla', 'Cihazların arasında<br>eşitle'], 'end': 'Gezgin Pasaportu'},
   'en': {'fact': 'Türkiye has <b>more than 20</b> UNESCO World Heritage Sites. How many have you visited?',
    'cap': ['Gezgin Passport', 'Get stamps on the spot,<br>collect badges', 'Sync across<br>your devices'], 'end': 'Gezgin Passport'}},
 'topluluk': {'bg': '#f7ecd9', 'acc': '#b9542f', 'hook': 'wiki:Göbekli_Tepe', 'tr': {
    'fact': 'Göbeklitepe, Stonehenge’den yaklaşık <b>6 bin yıl</b> daha eski.',
    'cap': ['Deneyimini paylaş', 'Yıldız, yorum<br>ve fotoğraf', 'Yerel hikâyeni<br>anlat'], 'end': 'Gezgin topluluğu'},
   'en': {'fact': 'Göbekli Tepe is about <b>6,000 years</b> older than Stonehenge.',
    'cap': ['Share your experience', 'Stars, reviews<br>and photos', 'Tell your<br>local story'], 'end': 'Gezgin community'}},
}
HOOK_LBL = {'tr': 'BUNU BİLİYOR MUYDUNUZ?', 'en': 'DID YOU KNOW?'}

# ---------------- çekim yardımcıları ----------------
TAP_JS = """(sel)=>{const e=typeof sel==='string'?document.querySelector(sel):sel;if(!e)return false;e.scrollIntoView({block:'center',behavior:'instant'});
 const r=e.getBoundingClientRect(),d=document.createElement('div');d.className='gz-tapdot';
 d.style.cssText=`position:fixed;left:${r.left+r.width/2-22}px;top:${r.top+r.height/2-22}px;width:44px;height:44px;border-radius:50%;background:rgba(255,255,255,.55);border:3px solid rgba(0,0,0,.35);z-index:99999;pointer-events:none;box-shadow:0 0 0 8px rgba(255,255,255,.25)`;
 document.body.appendChild(d);return true}"""

class Cam:
    def __init__(self, pg): self.pg = pg; self.S = {}; self.hook = ''
    def snap(self, k, d=None): self.S.setdefault(k, []).append((self.pg.screenshot(), d))
    def tap(self, k, sel, d=0.6):
        ok = self.pg.evaluate(TAP_JS, sel) if isinstance(sel, str) else None
        if ok:
            self.pg.wait_for_timeout(120); self.snap(k, d)
            self.pg.evaluate("document.querySelectorAll('.gz-tapdot').forEach(x=>x.remove())")
            self.pg.click(sel)
        return ok
    def ev(self, js, *a): return self.pg.evaluate(js, *a)
    def wait(self, ms): self.pg.wait_for_timeout(ms)

def sheet_to(c, sel, off=60):
    c.ev(f"""(()=>{{const s=document.getElementById('sheet'),e=s.querySelector({sel!r});if(e)s.scrollTop=e.offsetTop-{off}}})()""")

def cap_zaman(c, lang):
    c.ev("GZ.openItem('g-istanbul-0')"); c.wait(3000)
    c.pg.wait_for_selector('.gzt .cd img', timeout=90000); c.wait(4000)
    c.hook = c.ev("(document.querySelector('.gzt .cd:nth-child(6) img')||document.querySelector('.gzt .cd img')).src").replace('/640px-', '/1280px-')
    sheet_to(c, '.gzt', 70); c.wait(1500); c.snap(1)
    for k in range(1, 5):
        c.ev(f"document.querySelector('.gzt .rail').scrollLeft={k * 190}"); c.wait(700); c.snap(2, 0.8)
    c.tap(2, '.gzt .cd[data-k="6"]', 0.5); c.wait(900); c.snap(2)
    sheet_to(c, '.gzt .cmp', 140); c.wait(1200)
    for v in [50, 40, 28, 15, 8, 20, 38, 55, 72, 88, 95, 80, 62, 50]:
        c.ev(f"(()=>{{const r=document.querySelector('.gzt .cmp input');r.value={v};r.dispatchEvent(new Event('input',{{bubbles:true}}))}})()"); c.wait(60); c.snap(3, 0.22)
    sheet_to(c, '.gzt ol', 200); c.wait(800); c.snap(4)

def cap_gizli(c, lang):
    c.ev("document.getElementById('planla').scrollIntoView({behavior:'instant'})"); c.wait(800)
    c.tap(1, '[data-pltab=gizli]', 0.6); c.wait(1500); c.ev("scrollBy({top:60,behavior:'instant'})"); c.snap(1)
    c.ev("scrollBy({top:420,behavior:'instant'})"); c.wait(700); c.snap(1)
    card = c.ev("(()=>{const b=[...document.querySelectorAll('#planla .pl-card')].find(x=>/Kayaköy/.test(x.textContent));if(b){b.id='gzKaya';return true}return false})()")
    if card: c.tap(2, '#gzKaya', 0.6)
    c.wait(5000); c.snap(2)
    c.hook = c.ev("document.querySelector('#sheetBody .hero-img')?.src||''")
    c.ev("document.getElementById('sheet').scrollTop=380"); c.wait(800); c.snap(2)
    c.ev("GZ.closeSheet()"); c.wait(800)
    c.tap(3, '#plSug', 0.6); c.wait(1000); c.snap(3)
    txt = 'Köyün arkasından yirmi dakika yürüyünce…' if lang == 'tr' else 'A twenty-minute walk behind the village…'
    for i in range(4, len(txt) + 1, 4):
        c.ev(f"document.querySelector('#sugF textarea').value={txt[:i]!r}"); c.snap(3, 0.1)
    c.snap(3)

def cap_ai(c, lang):
    c.ev("document.querySelector('.gzai-fab').style.display='flex'"); c.wait(300)
    c.snap(1, 0.8); c.tap(1, '#gzaiFab', 0.5); c.wait(900); c.snap(1, 0.8)
    q = 'Kapadokya’da bir günüm var, nereleri görmeliyim?' if lang == 'tr' else 'I have one day in Cappadocia, what should I see?'
    for i in range(3, len(q) + 1, 3):
        c.pg.fill('#gzaiIn', q[:i]); c.snap(1, 0.08)
    c.pg.fill('#gzaiIn', q); c.snap(1, 0.5)
    c.tap(1, '#gzaiF button[type=submit]', 0.3); c.wait(800); c.snap(1, 1.0)
    c.pg.wait_for_selector('.gzai-pl', timeout=90000); c.wait(800)
    c.ev("(()=>{const m=document.getElementById('gzaiM'),b=[...m.querySelectorAll('.gz-me')].pop();if(b)m.scrollTop=b.offsetTop-12})()"); c.wait(300); c.snap(2)
    c.ev("document.getElementById('gzaiM').scrollTop=1e5"); c.wait(300); c.snap(2)
    c.ev("document.body.classList.remove('gzai-on')"); c.wait(500)
    c.ev("document.getElementById('planla').scrollIntoView({behavior:'instant'})"); c.wait(500)
    c.tap(3, '[data-pltab=ai]', 0.4); c.wait(600)
    c.pg.select_option('#plCityA', 'kapadokya')
    c.pg.fill('#plAsk', 'Ailemle bir gün, çok yürümek istemiyoruz' if lang == 'tr' else 'One day with my family, not too much walking')
    c.tap(3, '#plAiGo', 0.6); c.wait(1500)
    c.pg.wait_for_selector('#sheetBody .tl li', timeout=90000); c.wait(1200); c.snap(3)
    c.ev("document.getElementById('sheet').scrollTop=420"); c.wait(600); c.snap(3)

def cap_rehber(c, lang):
    c.ev("document.getElementById('rehberler').scrollIntoView({behavior:'instant'})"); c.wait(1500); c.snap(1)
    c.ev("scrollBy({top:420,behavior:'instant'})"); c.wait(1200); c.snap(1)
    ok = c.ev("(()=>{const b=[...document.querySelectorAll('#rehberler button')].find(x=>x.querySelector('h3')&&/Safranbolu/.test(x.querySelector('h3').textContent));if(b){b.id='gzSaf';return true}return false})()")
    if ok: c.tap(2, '#gzSaf', 0.6)
    c.wait(4500); c.snap(2)
    c.ev("document.getElementById('sheet').scrollTop=520"); c.wait(1200); c.snap(2)
    c.ev("GZ.closeSheet()"); c.wait(600)
    c.ev("(()=>{const g=GZ.GUIDES().find(x=>x.id==='safranbolu');GZ.setFavs(GZ.GP(g).slice(0,5).map(GZ.slim));GZ.refreshViews()})()"); c.wait(800)
    c.ev("document.getElementById('favBox').scrollIntoView({behavior:'instant'})"); c.ev("scrollBy({top:-70,behavior:'instant'})"); c.wait(1000); c.snap(3)
    c.ev("scrollBy({top:300,behavior:'instant'})"); c.wait(800); c.snap(3)

def cap_pasaport(c, lang):
    c.ev("""(()=>{const ids=[];for(const g of GZ.GUIDES())if(['istanbul','kapadokya','efes','mardin','pamukkale','safranbolu','trabzon','sanliurfa'].includes(g.id))ids.push(...GZ.GP(g).slice(0,3).map(i=>i.id));
      GZ.setVis(new Set(ids));localStorage.setItem('gz-damga',JSON.stringify(Object.fromEntries(ids.slice(0,6).map(i=>[i,Date.now()]))));
      GZ.setFavs(GZ.GP(GZ.GUIDES().find(g=>g.id==='istanbul')).slice(0,2).map(GZ.slim));GZ.refreshViews()})()"""); c.wait(1500)
    c.ev("document.getElementById('gzPass').scrollIntoView({behavior:'instant'})"); c.ev("scrollBy({top:-66,behavior:'instant'})"); c.wait(1000); c.snap(1)
    c.ev("scrollBy({top:330,behavior:'instant'})"); c.wait(700); c.snap(1)
    c.ev("GZ.openItem('g-istanbul-1')"); c.wait(4500); c.snap(2, 0.8)
    if c.tap(2, '#sheetBody .gz-stamp', 0.5): c.wait(1500); c.snap(2)
    c.ev("GZ.closeSheet()"); c.wait(600)
    c.ev("document.getElementById('gzSync').scrollIntoView({behavior:'instant'})"); c.ev("scrollBy({top:-200,behavior:'instant'})"); c.wait(600)
    c.tap(3, '#gzSync summary', 0.5); c.wait(600); c.snap(3, 0.8)
    if c.ev("!!document.getElementById('gzSyncMake')"):
        c.tap(3, '#gzSyncMake', 0.5); c.wait(3000)
    c.snap(3)

def cap_topluluk(c, lang):
    gid = c.ev("(()=>{const g=GZ.GUIDES().find(x=>x.id==='sanliurfa');const i=GZ.GP(g).find(i=>/Göbekli/i.test(i.name[0]));return i?i.id:GZ.GP(g)[0].id})()")
    c.ev(f"GZ.openItem({gid!r})"); c.wait(4500); c.snap(1, 1.2)
    c.pg.wait_for_selector('.gzs', timeout=30000); sheet_to(c, '.gzs', 120); c.wait(800); c.snap(1)
    c.tap(2, '.gzs .gzs-open', 0.5); c.wait(500); sheet_to(c, '.gzs', 60); c.wait(300)
    for n in range(1, 6):
        c.ev(f"document.querySelector('.gzs [data-s=\"{n}\"]').click()"); c.snap(2, 0.15)
    txt = 'Sabah erken gidin, rehberli tur çok iyiydi!' if lang == 'tr' else 'Go early in the morning, the guided tour was great!'
    for i in range(4, len(txt) + 1, 4):
        c.ev(f"document.querySelector('.gzs textarea').value={txt[:i]!r}"); c.snap(2, 0.08)
    if os.path.exists(f'{TMP}/ornek.jpg'):
        c.pg.set_input_files('.gzs input[type=file]', f'{TMP}/ornek.jpg'); c.wait(1500)
    sheet_to(c, '.gzs .th', 300); c.wait(300); c.snap(2)
    c.pg.select_option('.gzs select[name=tur]', 'efsane'); c.wait(200)
    sheet_to(c, '.gzs select[name=tur]', 200); c.wait(300); c.snap(3)

CAP = {'zaman': cap_zaman, 'gizli': cap_gizli, 'ai': cap_ai, 'rehber': cap_rehber, 'pasaport': cap_pasaport, 'topluluk': cap_topluluk}

def capture(name, lang, pw):
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True,
                         locale='tr-TR' if lang == 'tr' else 'en-GB', geolocation={'latitude': 41.0116, 'longitude': 28.9834}, permissions=['geolocation'], color_scheme='light')
    ctx.add_init_script(f"try{{localStorage.setItem('gz-lang','{lang}');localStorage.removeItem('gz-sohbet')}}catch(e){{}}")
    pg = ctx.new_page(); c = Cam(pg)
    pg.goto(SITE + f'?v=t2-{name}', wait_until='networkidle', timeout=90000); pg.wait_for_timeout(2500)
    pg.add_style_tag(content='.gzai-fab{display:none}')
    try: CAP[name](c, lang)
    except Exception as e: print(f'{name}/{lang} çekim hatası:', str(e)[:300])
    if not c.S: c.snap(1)
    h = CFG[name]['hook']
    if not c.hook and h.startswith('wiki:'):
        try:
            import json, urllib.parse
            rq = urllib.request.Request('https://en.wikipedia.org/api/rest_v1/page/summary/' + urllib.parse.quote(h[5:]), headers={'user-agent': 'GezginHarita/1.0 (gezginharita.com)'})
            d = json.load(urllib.request.urlopen(rq, timeout=30))
            src = (d.get('originalimage') or d.get('thumbnail') or {}).get('source', '').split('?')[0]
            if src and '/thumb/' not in src and (d.get('originalimage') or {}).get('width', 0) > 1600:
                fn = src.rsplit('/', 1)[1]; src = src.replace('/commons/', '/commons/thumb/') + f'/1600px-{fn}'
            c.hook = src
        except Exception as ex: print('kanca fotoğrafı alınamadı:', ex)
    elif not c.hook and h: c.hook = SITE + h
    br.close(); return c

# ---------------- çizim ----------------
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800&family=Figtree:wght@600;700;800&display=swap" rel="stylesheet">'
def html_shot(pg, body, css, transparent=False):
    pg.set_content(f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>*{{box-sizing:border-box}}body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:Figtree,sans-serif;{"background:transparent" if transparent else ""}}}{css}</style></head><body>{body}</body></html>', wait_until='networkidle')
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
    return Image.open(BytesIO(pg.screenshot(omit_background=transparent))).convert('RGBA' if transparent else 'RGB')

PIN = '<svg viewBox="0 0 24 24" fill="currentColor" width="46" height="46"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z"/></svg>'

def app_bg(pg, cfg, cap):
    acc = cfg['acc']
    css = f"""body{{background:{cfg['bg']}}}.b1,.b2{{position:absolute;border-radius:50%;filter:blur(4px);opacity:.55}}
    .b1{{width:760px;height:760px;left:-260px;top:-180px;background:radial-gradient(circle,{acc}44,transparent 70%)}}
    .b2{{width:900px;height:900px;right:-380px;bottom:-200px;background:radial-gradient(circle,{acc}33,transparent 70%)}}
    .top{{position:absolute;top:70px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:12px;color:{acc};font:800 40px Fraunces,serif}}
    .cap{{position:absolute;top:150px;left:50px;right:50px;height:290px;display:flex;align-items:center;justify-content:center;text-align:center;color:#2a1a12;font:800 84px/1.05 Fraunces,serif;letter-spacing:-1px}}
    .sh{{position:absolute;left:{PX}px;top:{PY + 30}px;width:{PW_ + 2 * BZ}px;height:{PH_ + 2 * BZ}px;border-radius:84px;box-shadow:0 50px 90px rgba(30,15,5,.35)}}"""
    return html_shot(pg, f'<div class="b1"></div><div class="b2"></div><div class="top">{PIN}<span>Gezgin</span></div><div class="cap">{cap}</div><div class="sh"></div>', css)

def hook_layers(pg, cfg, lang, src):
    L = CFG_L = cfg[lang]
    bg = html_shot(pg, f'<img src="{src}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">' if src else '', f"body{{background:{cfg['acc']}}}")
    css = f""".g{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 0%,rgba(0,0,0,.05) 35%,rgba(0,0,0,.78) 78%)}}
    .chip{{position:absolute;left:70px;top:1080px;background:#ffd23f;color:#1b1206;font:800 40px Figtree,sans-serif;padding:14px 26px;border-radius:40px;letter-spacing:1px}}
    .f{{position:absolute;left:70px;right:70px;top:1180px;color:#fff;font:800 74px/1.12 Fraunces,serif;text-shadow:0 4px 24px rgba(0,0,0,.45)}}.f b{{color:#ffd23f}}
    .top{{position:absolute;top:70px;left:0;right:0;display:flex;justify-content:center;gap:12px;color:#fff;font:800 40px Fraunces,serif;text-shadow:0 2px 12px rgba(0,0,0,.5)}}"""
    ov = html_shot(pg, f'<div class="g"></div><div class="top">{PIN}<span>Gezgin</span></div><div class="chip">🤔 {HOOK_LBL[lang]}</div><div class="f">{L["fact"]}</div>', css, transparent=True)
    return bg, ov

def end_card(pg, cfg, lang):
    acc = cfg['acc']; t = cfg[lang]['end']
    sub = 'Ücretsiz · 14 dil · Türkiye + 150 ülke' if lang == 'tr' else 'Free · 14 languages · Türkiye + 150 countries'
    css = f"""body{{background:linear-gradient(165deg,{acc},#1d2a44)}}.e{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px;color:#fff;text-align:center}}
    .ic{{width:190px;height:190px;border-radius:48px;background:#fbeee0;color:{acc};display:grid;place-items:center;box-shadow:0 20px 60px rgba(0,0,0,.35)}}.ic svg{{width:110px;height:110px}}
    h1{{margin:0;font:800 96px/1.05 Fraunces,serif;padding:0 60px}}.u{{font:800 64px Figtree,sans-serif;background:#fbeee0;color:{acc};padding:18px 46px;border-radius:60px}}
    p{{margin:0;font:700 42px Figtree,sans-serif;opacity:.92}}.s{{font:600 38px Figtree,sans-serif;opacity:.85}}"""
    return html_shot(pg, f'<div class="e"><div class="ic">{PIN}</div><h1>{t}</h1><div class="u">gezginharita.com</div><p>{sub}</p><p class="s">@gezginharitacom</p></div>', css)

_mask = None
def phone(png):
    global _mask
    scr = Image.open(BytesIO(png)).convert('RGB').resize((PW_, PH_), Image.LANCZOS)
    fw, fh = PW_ + 2 * BZ, PH_ + 2 * BZ
    if _mask is None:
        from PIL import ImageDraw
        m = Image.new('L', (fw, fh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), 84, fill=255)
        s = Image.new('L', (PW_, PH_), 0); ImageDraw.Draw(s).rounded_rectangle((0, 0, PW_ - 1, PH_ - 1), 68, fill=255)
        _mask = (m, s)
    m, s = _mask
    ph = Image.new('RGBA', (fw, fh), (0, 0, 0, 0)); ph.paste((18, 14, 12, 255), (0, 0), m)
    ph.paste(scr, (BZ, BZ), s)
    return ph

def ease(t): return 1 - (1 - t) ** 3

class Enc:
    def __init__(self, dst):
        self.dst = dst; self.tmp = dst + '.part.mp4'; self.n = 0; self.last = None
        self.p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-f', 'mp4', self.tmp], stdin=subprocess.PIPE)
    def put(self, im): self.p.stdin.write(im.convert('RGB').tobytes()); self.n += 1; self.last = im
    def close(self): self.p.stdin.close(); assert self.p.wait() == 0; os.replace(self.tmp, self.dst)

def zoom(im, z):
    cw, ch = int(W / z), int(H / z); x, y = (W - cw) // 2, (H - ch) // 2
    return im.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)

def scene_hook(e, bg, ov, dur, prev):
    n = round(dur * FPS)
    for f in range(n):
        fr = zoom(bg, 1.0 + 0.07 * f / n).convert('RGBA')
        a = min(1, f / 12)
        o = ov if a >= 1 else Image.blend(Image.new('RGBA', ov.size, (0, 0, 0, 0)), ov, a)
        fr.alpha_composite(o)
        if prev is not None and f < 8: fr = Image.blend(prev.convert('RGBA'), fr, (f + 1) / 9)
        e.put(fr)

def scene_app(e, bgimg, shots, dur, prev):
    phones = [(phone(p), d) for p, d in shots]
    fixed = sum(d for _, d in phones if d); free = [x for x in phones if not x[1]]
    each = max(0.7, (dur - fixed) / max(1, len(free)))
    total = round(dur * FPS); n = 0; last_ph = None
    base = bgimg.convert('RGBA')
    for ph, d in phones:
        nf = max(1, round((d or each) * FPS))
        for f in range(nf):
            if n >= total: break
            fr = base.copy()
            off = int(520 * (1 - ease(min(1, n / 14)))) if n < 14 else 0
            cur = ph
            if last_ph is not None and f < 5 and not d: cur = Image.blend(last_ph, ph, (f + 1) / 6)
            fr.alpha_composite(cur, (PX, PY + off))
            if prev is not None and n < 8: fr = Image.blend(prev.convert('RGBA'), fr, (n + 1) / 9)
            e.put(fr); n += 1
        last_ph = ph
    while n < total: e.put(e.last); n += 1

def scene_end(e, img, dur, prev):
    n = round(dur * FPS)
    for f in range(n):
        fr = zoom(img, 1.0 + 0.03 * f / n)
        if prev is not None and f < 8: fr = Image.blend(prev.convert('RGB'), fr, (f + 1) / 9)
        e.put(fr)

def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def build(name, lang, c, pw):
    cfg = CFG[name]; sfx = '' if lang == 'tr' else '-en'
    nscene = len(cfg[lang]['cap']) + 2
    durs, auds = [], []
    for k in range(1, nscene + 1):
        src = f'ses/{name}-{k}{sfx}.wav'; dst = f'{TMP}/{name}{k}{sfx}.wav'; temizle(src, dst)
        durs.append(wav_len(dst) + (0.3 if k < nscene else 1.3)); auds.append(dst)
    br = pw.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    out = f'{OUT}/gezgin-{name}{sfx}.mp4'; silent = f'{TMP}/v-{name}{sfx}.mp4'
    e = Enc(silent); prev = None
    bg, ov = hook_layers(pg, cfg, lang, c.hook)
    scene_hook(e, bg, ov, durs[0], None); prev = e.last
    kapak = bg.convert('RGBA'); kapak.alpha_composite(ov); kapak.convert('RGB').save(f'{OUT}/gezgin-{name}{sfx}-kapak.jpg', quality=88)
    for k in range(1, nscene - 1):
        shots = c.S.get(k) or c.S.get(max(c.S)) or []
        scene_app(e, app_bg(pg, cfg, cfg[lang]['cap'][k - 1]), shots, durs[k], prev); prev = e.last
    scene_end(e, end_card(pg, cfg, lang), durs[-1], prev)
    e.close(); br.close()
    fl = ''.join(f'[{i}:a]aresample=48000,apad=whole_dur={durs[i]:.3f}[a{i}];' for i in range(nscene)) + ''.join(f'[a{i}]' for i in range(nscene)) + f'concat=n={nscene}:v=0:a=1[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *sum([['-i', a] for a in auds], []), '-filter_complex', fl, '-map', '[a]', '-c:a', 'pcm_s16le', f'{TMP}/a-{name}{sfx}.wav'], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent, '-i', f'{TMP}/a-{name}{sfx}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', out], check=True)
    print(f'{name}/{lang} bitti: {sum(durs):.1f} sn')

if __name__ == '__main__':
    try:  # paylaşım sahnesi için örnek fotoğraf
        urllib.request.urlretrieve(SITE + 'video/kapadokya.jpg', f'{TMP}/ornek.jpg')
    except Exception as ex: print('örnek foto yok:', ex)
    with sync_playwright() as pw:
        for name in os.environ.get('VIDEOLAR', 'zaman,gizli,ai,rehber,pasaport,topluluk').split(','):
            for lang in os.environ.get('DILLER', 'tr,en').split(','):
                try:
                    c = capture(name, lang, pw)
                    os.makedirs(f'{OUT}/cekim', exist_ok=True)
                    for k, l in c.S.items(): open(f'{OUT}/cekim/{name}-{lang}-{k}.png', 'wb').write(l[-1][0])
                    build(name, lang, c, pw)
                except Exception as ex: print(f'{name}/{lang} HATA:', ex)
