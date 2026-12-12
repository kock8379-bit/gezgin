import os, sys
from playwright.sync_api import sync_playwright
O='/home/claude/ea/ek'
P=([l.split('://',1)[1] for l in os.popen('env').read().splitlines() if l.lower().startswith('https_proxy=')] or [None])[0]
with sync_playwright() as p:
    b=p.chromium.launch(proxy={'server':'http://'+P} if P else None)
    c=b.new_context(viewport={'width':390,'height':774},device_scale_factor=2,ignore_https_errors=True,locale='tr-TR',is_mobile=True,has_touch=True)
    pg=c.new_page()
    pg.route('**/gezgin-api.gezginharita.workers.dev/**',lambda r:r.fulfill(status=200,body='{}',headers={'access-control-allow-origin':'*'}))
    pg.goto('https://gezginharita.com/',wait_until='domcontentloaded')
    pg.wait_for_function('window.GZ&&document.querySelector(".eaBtn")',timeout=90000);pg.wait_for_timeout(2500)
    pg.evaluate("localStorage.setItem('gz-eskiad','0')")
    # haritayı ekranın üstüne getir
    pg.evaluate("(()=>{const m=document.querySelector('.mapwrap');window.scrollTo(0,m.getBoundingClientRect().top+scrollY-70)})()")
    pg.wait_for_timeout(800)
    print(pg.evaluate("JSON.stringify(document.querySelector('.mapwrap').getBoundingClientRect())"),pg.evaluate("JSON.stringify(document.querySelector('.eaBtn').getBoundingClientRect())"))
    pg.evaluate("GZ.map.options.zoomSnap=0;GZ.map.setView([41.03,28.98],7.2,{animate:false})");pg.wait_for_timeout(3500)
    pg.screenshot(path=f'{O}/a0.jpg',type='jpeg',quality=92)
    pg.click('.eaBtn');pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelectorAll('.toast,#toast').forEach(e=>e.style.display='none')")
    pg.screenshot(path=f'{O}/a1.jpg',type='jpeg',quality=92)
    N=36
    for i in range(N+1):  # atlandı
        u=i/N; z=7.2-(7.2-5.35)*u; la=41.03+(40.75-41.03)*u; lo=28.98+(31.6-28.98)*u
        pg.evaluate(f"GZ.map.setView([{la},{lo}],{z},{{animate:false}})");pg.wait_for_timeout(450 if i<N else 3000)
        pg.screenshot(path=f'{O}/z_{i:03d}.jpg',type='jpeg',quality=90)
    print(pg.evaluate("JSON.stringify([...document.querySelectorAll('.ea')].filter(e=>e.textContent.includes('Ankyra')).map(e=>e.getBoundingClientRect()))"))
    pg.evaluate("GZ.map.setView([40.75,31.6],5.35,{animate:false})");pg.wait_for_timeout(2500)
    pg.screenshot(path=f'{O}/pre.jpg',type='jpeg',quality=92)
    print('ank',pg.evaluate("JSON.stringify([...document.querySelectorAll('.ea')].find(e=>e.textContent.includes('Ankyra')).getBoundingClientRect())"))
    pg.evaluate("[...document.querySelectorAll('.ea')].find(e=>e.textContent.includes('Ankyra')).click()");pg.wait_for_timeout(1500)
    pg.screenshot(path=f'{O}/pop.jpg',type='jpeg',quality=92)
    # arka plan: büyük ekran harita
    pg.set_viewport_size({'width':540,'height':960})
    pg.evaluate("GZ.map.closePopup();document.querySelector('header')?.style&&0");pg.wait_for_timeout(300)
    b.close()
