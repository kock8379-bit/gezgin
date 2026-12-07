"""Mağaza ekran görüntüleri: canlı siteden telefon boyutunda 6 sahne çeker.
Kullanım: python tools/magaza-gorselleri.py <tr|en> <genişlik> <yükseklik> <ön-ek>
Çıktı: out/<ön-ek>-<dil>-<sıra>.png  (3x çözünürlük)"""
import sys
from playwright.sync_api import sync_playwright
lang,W,H,tag=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
URL='https://gezginharita.com/'
def snap(pg,n): pg.screenshot(path=f'out/{tag}-{lang}-{n}.png')
def step(name,fn):
    try: fn(); print('ok',tag,lang,name)
    except Exception as e: print('HATA',tag,lang,name,str(e)[:200])
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':W,'height':H},device_scale_factor=3,locale={'tr':'tr-TR','en':'en-GB'}[lang],
        geolocation={'latitude':41.0079,'longitude':28.9781},permissions=['geolocation'],is_mobile=True,has_touch=True)
    ctx.add_init_script(f"try{{localStorage.setItem('gz-lang','{lang}')}}catch(e){{}}")
    pg=ctx.new_page()
    pg.goto(URL,wait_until='networkidle',timeout=90000); pg.wait_for_timeout(2500)
    step('giris',lambda:snap(pg,1))
    def vitrin():
        pg.evaluate("document.getElementById('vitrin').scrollIntoView()"); pg.wait_for_timeout(4000); snap(pg,4)
    step('vitrin',vitrin)
    def rehber():
        pg.evaluate("document.getElementById('rehberler').scrollIntoView()"); pg.wait_for_timeout(500)
        pg.click('[data-guide=istanbul]'); pg.wait_for_timeout(5000); snap(pg,5)
        pg.click('#sheet [data-close]'); pg.wait_for_timeout(500)
    step('rehber',rehber)
    def kesfet():
        # Harita servisi (Overpass) bazen yanıt vermiyor: liste eksik kalırsa sayfayı yenileyip yeniden dene
        for deneme in range(4):
            pg.evaluate("scrollTo(0,0)"); pg.click('#heroLoc')
            pg.wait_for_selector('#list .item',timeout=90000); pg.wait_for_timeout(8000)
            eksik=pg.evaluate("[...document.querySelectorAll('#list li.note')].some(e=>/Overpass|Harita servis|Map service/i.test(e.textContent))||document.querySelectorAll('#list .item').length<15")
            if not eksik: break
            print('eksik liste, yeniden',deneme+1); pg.wait_for_timeout(20000)
            pg.reload(wait_until='networkidle'); pg.wait_for_timeout(2500)
        for _ in range(2):
            pg.evaluate("document.getElementById('map').scrollIntoView({block:'start',behavior:'instant'});scrollBy({top:-70,behavior:'instant'})"); pg.wait_for_timeout(2500)
        snap(pg,2)
    step('kesfet',kesfet)
    def yer():
        pg.click('#list .item >> nth=0'); pg.wait_for_timeout(6000); snap(pg,3)
        pg.click('#sheet [data-close]'); pg.wait_for_timeout(500)
    step('yer',yer)
    def rota():
        pg.click('#routeBtn'); pg.wait_for_selector('.rbox',timeout=15000); pg.wait_for_timeout(3000)
        for _ in range(2):
            pg.evaluate("document.getElementById('map').scrollIntoView({block:'start',behavior:'instant'});scrollBy({top:-70,behavior:'instant'})"); pg.wait_for_timeout(2500)
        snap(pg,6)
    step('rota',rota)
    b.close()
