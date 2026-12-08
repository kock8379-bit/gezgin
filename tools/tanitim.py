"""Gezgin tanıtım videosu (9:16, TR + EN).
1) Canlı siteyi telefon ekranı gibi açıp sahne sahne görüntü alır (Playwright, 360x640 @3x = 1080x1920).
2) Her görüntüyü marka arka planı + telefon çerçevesi + üst yazıyla birleştirir.
3) ses/tanitim-N(-en).wav seslendirmeleriyle sahne sürelerini eşleyip videoyu üretir.
Çıktı: cikti/gezgin-tanitim-{tr,en}.mp4 (1080x1920), web/… (720x1280) ve kapak .jpg
Kullanım: python3 tools/tanitim.py   (depo kökünden; ses/ klasörü hazır olmalı)"""
import base64, json, os, subprocess, sys, time, wave
from io import BytesIO
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from ses_temizle import temizle
from playwright.sync_api import sync_playwright

SITE = os.environ.get('SITE', 'https://gezginharita.com/')
OUT = 'cikti'; TMP = 'tanitim-tmp'; FPS = 30; W, H = 1080, 1920
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

TX = {
 'tr': {'cap': ['Gittiğin yerde<br>ne görülür?', 'Yakınındaki tarih,<br>haritada', 'Yaz,<br>hemen bulsun', 'Hikâyesi, fotoğrafı,<br>videosu', 'Gezgin AI ile<br>gezini planla', 'Pasaportunu<br>doldur'],
        'q': 'Yere batan', 'ai': 'İstanbul’da yarım günüm var, ne görmeliyim?',
        'end': ['Türkiye + 150 ülke · 14 dil · Ücretsiz', 'Instagram ve TikTok: @gezginharitacom'], 'locale': 'tr-TR'},
 'en': {'cap': ['What’s worth<br>seeing here?', 'History around you,<br>on a map', 'Type it,<br>find it', 'Its story, photos<br>and video', 'Plan your trip<br>with Gezgin AI', 'Fill your<br>passport'],
        'q': 'Basilica Cis', 'ai': 'I have half a day in Istanbul, what should I see?',
        'end': ['Türkiye + 150 countries · 14 languages · Free', 'Instagram & TikTok: @gezginharitacom'], 'locale': 'en-GB'},
}

def b64(png): return 'data:image/png;base64,' + base64.b64encode(png).decode()

# ---------------- 1) çekim ----------------
def shots(lang, pw):
    L = TX[lang]; S = {k: [] for k in range(1, 7)}
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True, locale=L['locale'],
                         geolocation={'latitude': 41.0079, 'longitude': 28.9790}, permissions=['geolocation'], color_scheme='light')
    ctx.add_init_script(f"try{{localStorage.setItem('gz-lang','{lang}');localStorage.removeItem('gz-sohbet')}}catch(e){{}}")
    if os.environ.get('HARNESS'):  # yerel deneme
        ns = {}; exec(open(os.environ['HARNESS']).read(), ns); ctx.route('**/*', ns['handle'])
    pg = ctx.new_page()
    snap = lambda k: S[k].append(pg.screenshot())
    def go(url):
        pg.goto(url, wait_until='networkidle', timeout=90000); pg.wait_for_timeout(2500)
    go(SITE + ('?v=tanitim' if lang == 'tr' else '?v=tanitim-en'))
    pg.add_style_tag(content='.gzai-fab{display:none!important}')  # ilk sahnelerde AI düğmesi görünmesin
    snap(1)
    pg.evaluate("document.getElementById('vitrin')?.scrollIntoView()"); pg.wait_for_timeout(1500); snap(1)
    # 2: konum ve harita
    try:
        pg.evaluate("scrollTo(0,0)"); pg.click('#heroLoc'); pg.wait_for_timeout(4000)
        try: pg.wait_for_function("document.querySelectorAll('.leaflet-marker-icon,.marker-cluster').length>4", timeout=60000)
        except Exception as e: print('harita işaretleri gelmedi:', e)
        pg.wait_for_timeout(3500)
        pg.evaluate("document.getElementById('map')?.scrollIntoView({block:'center',behavior:'instant'})"); pg.wait_for_timeout(2500); snap(2)
        pg.evaluate("scrollBy({top:420,behavior:'instant'})"); pg.wait_for_timeout(1200); snap(2)
    except Exception as e: print('harita sahnesi:', e)
    # 3: arama
    try:
        pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(600); pg.click('#heroQ'); pg.fill('#heroQ', '')
        q = L['q']
        for i in range(1, len(q) + 1):
            pg.fill('#heroQ', q[:i]); pg.dispatch_event('#heroQ', 'input'); pg.wait_for_timeout(120); snap(3)
        pg.wait_for_timeout(700); snap(3)
        pg.click('#heroSug li'); pg.wait_for_timeout(4500); snap(3)
        pg.evaluate('GZ.closeSheet()'); pg.wait_for_timeout(800)
    except Exception as e: print('arama sahnesi:', e)
    # 4: Ayasofya kartı (video ile)
    try:
        pg.evaluate("GZ.openItem('g-istanbul-0')"); pg.wait_for_timeout(5500); snap(4)
        pg.evaluate("(()=>{const s=document.getElementById('sheet'),v=s.querySelector('#vidBox,.gv,video');s.scrollTop=v?v.offsetTop-60:420})()"); pg.wait_for_timeout(1500); snap(4)
        pg.evaluate('GZ.closeSheet()'); pg.wait_for_timeout(800)
    except Exception as e: print('kart sahnesi:', e)
    # 5: Gezgin AI
    try:
        pg.add_style_tag(content='.gzai-fab{display:flex!important}'); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(500); snap(5)
        pg.click('#gzaiFab'); pg.wait_for_timeout(900); snap(5)
        a = L['ai']
        for i in range(4, len(a) + 1, 4):
            pg.fill('#gzaiIn', a[:i]); pg.wait_for_timeout(60); snap(5)
        pg.fill('#gzaiIn', a); snap(5)
        pg.click('#gzaiF button[type=submit]'); pg.wait_for_timeout(900); snap(5)
        pg.wait_for_selector('.gzai-pl', timeout=60000); pg.wait_for_timeout(800)
        pg.evaluate("(()=>{const m=document.getElementById('gzaiM'),b=[...m.querySelectorAll('.gz-me')].pop();if(b)m.scrollTop=b.offsetTop-12})()"); pg.wait_for_timeout(300); snap(5)
        pg.evaluate("document.getElementById('gzaiM').scrollTop=1e5"); pg.wait_for_timeout(500); snap(5)
    except Exception as e: print('AI sahnesi:', e)
    pg.evaluate("document.body.classList.remove('gzai-on')"); pg.add_style_tag(content='.gzai-fab{display:none!important}'); pg.wait_for_timeout(500)
    # 6: pasaport
    try:
        pg.evaluate("""(()=>{const ids=[];for(const g of GZ.GUIDES())if(['istanbul','kapadokya','efes','mardin','pamukkale','safranbolu','trabzon'].includes(g.id))ids.push(...GZ.GP(g).slice(0,4).map(i=>i.id));
          GZ.setVis(new Set(ids));const F=GZ.GP(GZ.GUIDES().find(g=>g.id==='istanbul')).slice(0,3).map(GZ.slim);GZ.setFavs(F);GZ.refreshViews()})()"""); pg.wait_for_timeout(1500)
        pg.evaluate("document.getElementById('gzPass').scrollIntoView({block:'start',behavior:'instant'})"); pg.evaluate("scrollBy({top:-62,behavior:'instant'})"); pg.wait_for_timeout(1500); snap(6)
        pg.evaluate("scrollBy({top:260,behavior:'instant'})"); pg.wait_for_timeout(900); snap(6)
    except Exception as e: print('pasaport sahnesi:', e)
    br.close()
    for k in S:
        if not S[k]: S[k] = [S[1][0]]
    return S

# ---------------- 2) çerçeve ----------------
TPL = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800&family=Figtree:wght@600;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;overflow:hidden;background:linear-gradient(170deg,#8a3420 0%,#4a2638 52%,#1d2a44 100%);color:#fbeee0;font-family:Figtree,sans-serif;position:relative}
.brand{position:absolute;top:58px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:14px;font:800 40px Fraunces,serif;opacity:.92}
.brand svg{width:40px;height:40px}
.cap{position:absolute;top:128px;left:40px;right:40px;height:240px;display:flex;align-items:center;justify-content:center;text-align:center;font:800 78px/1.06 Fraunces,serif;letter-spacing:-.5px;text-shadow:0 4px 20px rgba(0,0,0,.25)}
.ph{position:absolute;left:110px;top:392px;width:860px;height:1528px;border-radius:64px 64px 0 0;background:#120c0a;padding:12px 12px 0;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.ph img{display:block;width:836px;height:1486px;object-fit:cover;object-position:top;border-radius:54px 54px 0 0}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:26px}
.end .pin{width:170px;height:170px;border-radius:50%;background:#fbeee0;color:#7a2e1d;display:grid;place-items:center}.end .pin svg{width:96px;height:96px}
.end h1{margin:0;font:800 150px/1 Fraunces,serif}.end .url{font:800 66px Figtree,sans-serif;background:#fbeee0;color:#7a2e1d;padding:18px 44px;border-radius:60px}
.end p{margin:0;font:600 44px/1.35 Figtree,sans-serif;opacity:.92}
</style></head><body>__BODY__</body></html>"""
PIN = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z"/></svg>'

def compose(pg, cap, shot):
    body = f'<div class="brand">{PIN}<span>Gezgin</span></div><div class="cap">{cap}</div><div class="ph"><img src="{b64(shot)}"></div>'
    pg.set_content(TPL.replace('__BODY__', body), wait_until='networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
    return Image.open(BytesIO(pg.screenshot())).convert('RGB')

def endcard(pg, lang):
    e = TX[lang]['end']
    body = f'<div class="end"><div class="pin">{PIN}</div><h1>Gezgin</h1><div class="url">gezginharita.com</div><p>{e[0]}</p><p>{e[1]}</p></div>'
    pg.set_content(TPL.replace('__BODY__', body), wait_until='networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
    return Image.open(BytesIO(pg.screenshot())).convert('RGB')

# ---------------- 3) ses + video ----------------
def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def scene_video(steps, dur, prev, dst):
    """steps: [(PIL, sabit_süre|None)] — None olanlar kalan süreyi paylaşır; uzun karelerde hafif yakınlaşma, başta 8 karelik geçiş."""
    fixed = sum(d for _, d in steps if d); free = [s for s in steps if not s[1]]
    each = max(0.6, (dur - fixed) / max(1, len(free)))
    tmp = dst + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-f', 'mp4', tmp], stdin=subprocess.PIPE)
    total = round(dur * FPS); n = 0; last = None
    for img, d in steps:
        nf = max(1, round((d or each) * FPS))
        for f in range(nf):
            if n >= total: break
            fr = img
            if not d and nf > FPS:  # yavaş yakınlaşma
                z = 1 + 0.025 * f / nf; cw, ch = int(W / z), int(H / z)
                fr = img.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
            if prev is not None and n < 8: fr = Image.blend(prev, fr, (n + 1) / 9)
            p.stdin.write(fr.tobytes()); n += 1; last = fr
    while n < total: p.stdin.write(last.tobytes()); n += 1
    p.stdin.close(); assert p.wait() == 0
    os.replace(tmp, dst); return last

def build(lang, S, pw):
    sfx = '' if lang == 'tr' else '-en'
    br = pw.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    durs, auds = [], []
    for k in range(1, 8):
        src = f'ses/tanitim-{k}{sfx}.wav'; dst = f'{TMP}/a{k}{sfx}.wav'; temizle(src, dst)
        d = wav_len(dst) + (0.25 if k < 7 else 1.2); durs.append(d); auds.append(dst)
    files, prev = [], None
    for k in range(1, 8):
        if k == 7: steps = [(endcard(pg, lang), None)]
        else:
            ims = [compose(pg, TX[lang]['cap'][k - 1], s) for s in S[k]]
            if k == 3: steps = [(im, 0.12) for im in ims[:-2]] + [(im, None) for im in ims[-2:]]
            elif k == 5 and len(ims) > 4: steps = [(ims[0], 0.5), (ims[1], 0.6)] + [(im, 0.1) for im in ims[2:-3]] + [(im, None) for im in ims[-3:]]
            else: steps = [(im, None) for im in ims]
        f = f'{TMP}/s{k}{sfx}.mp4'; prev = scene_video(steps, durs[k - 1], prev, f); files.append(f)
        if k == 1: prev.save(f'{OUT}/gezgin-tanitim{sfx}-kapak.jpg', quality=88)
    br.close()
    with open(f'{TMP}/liste{sfx}.txt', 'w') as fh: fh.writelines(f"file '{os.path.abspath(f)}'\n" for f in files)
    # her sahnenin sesi sahne süresine kadar sessizlikle uzatılır
    fl = ''.join(f'[{i}:a]aresample=48000,apad=whole_dur={durs[i]:.3f}[a{i}];' for i in range(7)) + ''.join(f'[a{i}]' for i in range(7)) + 'concat=n=7:v=0:a=1[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *sum([['-i', a] for a in auds], []), '-filter_complex', fl, '-map', '[a]', '-c:a', 'pcm_s16le', f'{TMP}/ses{sfx}.wav'], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/liste{sfx}.txt', '-i', f'{TMP}/ses{sfx}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/gezgin-tanitim{sfx}.mp4'], check=True)
    os.makedirs(f'{OUT}/web', exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/gezgin-tanitim{sfx}.mp4', '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast',
                    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', f'{OUT}/web/gezgin-tanitim{sfx}.mp4'], check=True)
    print(lang, 'bitti:', round(sum(durs), 1), 'sn')

with sync_playwright() as pw:
    for lang in (os.environ.get('DILLER', 'tr,en')).split(','):
        S = shots(lang, pw)
        os.makedirs(f'{OUT}/cekim-{lang}', exist_ok=True)
        for k, l in S.items():
            for j, png in enumerate(l): open(f'{OUT}/cekim-{lang}/{k}-{j:02d}.png', 'wb').write(png) if j in (0, len(l) - 1) else None
        build(lang, S, pw)
