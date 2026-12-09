"""Gezgin video kalite kontrolü: bir video siteye ya da sosyal medyaya gitmeden önce otomatik kontrol edilir.
Kontroller:
  • dosya: video ve ses akışı var, süre 10–180 sn, beklenen boyut (isteğe bağlı)
  • ses: kırpılma/cızırtı (tepe ve kırpılmış örnek oranı), çok kısık ya da boş ses,
         konuşmanın sonundaki kısa hışırtı patlaması (yüksek frekans oranı), uzun sessizlik
  • görüntü: siyah ya da donmuş kare
Kullanım: python3 tools/kalite.py video1.mp4 [video2.mp4 ...]   → her dosya için TAMAM ya da SORUN: … yazar; sorun varsa çıkış kodu 1
Kod içinden: from kalite import kontrol; sorunlar = kontrol('a.mp4')  (boş liste = temiz)"""
import json, subprocess, sys
import numpy as np

SR = 24000


def _probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', f],
                       capture_output=True, text=True)
    if r.returncode: return None
    return json.loads(r.stdout)


def _ses(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def ses_sorunlari(a):
    s = []
    if len(a) < SR * 5: return ['ses çok kısa ya da yok']
    tepe = float(np.abs(a).max())
    kirp = float((np.abs(a) > 0.985).mean())
    if tepe >= 0.999 or kirp > 2e-4: s.append(f'ses kırpılıyor (tepe {tepe:.3f}, kırpılmış oran {kirp:.5f}) — cızırtı yapabilir')
    w = SR // 100; n = len(a) // w
    rms = np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1)); db = 20 * np.log10(rms + 1e-9)
    if float(np.median(db)) < -38: s.append(f'ses çok kısık (ortanca {np.median(db):.0f} dB)')
    sesli = db > -40
    if sesli.mean() < 0.4: s.append(f'videonun çoğu sessiz (%{sesli.mean() * 100:.0f} sesli)')
    # konuşma arasında 2 sn'den uzun sessizlik (videonun sonundaki kapanış kartı sessizliği hariç)
    ilk = int(np.argmax(sesli)); son = n - 1 - int(np.argmax(sesli[::-1]))
    en = cur = 0
    for v in sesli[ilk:son + 1]:
        cur = 0 if v else cur + 1; en = max(en, cur)
    if en > 200: s.append(f'konuşmanın ortasında {en / 100:.1f} sn sessizlik')
    if (n - 1 - son) > 1000: s.append(f'sonda {(n - 1 - son) / 100:.0f} sn sessizlik')
    # sondaki hışırtı patlaması: son sesli parça kısa (≤0,4 sn) ve yüksek frekanslı mı
    e = n - 1
    while e > 0 and not sesli[e]: e -= 1
    b = e
    while b > 0 and sesli[b]: b -= 1
    if 0 < e - b <= 40:
        x = a[(b + 1) * w:(e + 1) * w]
        sp = np.abs(np.fft.rfft(x)); fq = np.fft.rfftfreq(len(x), 1 / SR)
        hf = float(sp[fq > 4000].sum() / max(sp.sum(), 1e-9))
        if hf >= 0.35 and float(db[b + 1:e + 1].max()) > -30:
            s.append(f'sonda kısa bir hışırtı/patlama sesi var ({(e - b) / 100:.2f} sn, yüksek frekans oranı {hf:.2f})')
    # tık sesi: iki yanı sessiz, en fazla 30 ms süren, belirgin derecede yüksek ya da hışırtılı tek bir ses
    i, tik = 0, []
    while i < n:
        if sesli[i]:
            j = i
            while j < n and sesli[j]: j += 1
            if j - i <= 3 and not sesli[max(0, i - 15):i].any() and not sesli[j:j + 15].any():
                x = a[i * w:j * w]; sp = np.abs(np.fft.rfft(x)); fq = np.fft.rfftfreq(len(x), 1 / SR)
                hf = float(sp[fq > 4000].sum() / max(sp.sum(), 1e-9))
                if float(db[i:j].max()) > -25 or hf >= 0.35: tik.append(f'{i / 100:.1f}')
            i = j
        else: i += 1
    if tik: s.append('tık sesi: ' + ', '.join(tik[:5]) + '. saniye')
    return s


def goruntu_sorunlari(f, sure):
    s, onceki, ayni = [], None, 0
    for k in range(6):
        t = sure * (0.08 + 0.84 * k / 5)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=90:160,format=gray', '-f', 'rawvideo', '-'],
                             capture_output=True).stdout
        if len(raw) < 90 * 160: s.append(f'{t:.0f}. saniyede kare okunamadı'); continue
        g = np.frombuffer(raw[:90 * 160], np.uint8).astype(np.float32)
        if g.mean() < 12: s.append(f'{t:.0f}. saniyede kare simsiyah')
        if onceki is not None and np.abs(g - onceki).mean() < 0.5: ayni += 1
        onceki = g
    if ayni >= 4: s.append('görüntü donmuş gibi (kareler aynı)')
    return s


def kontrol(f, boy=None):
    p = _probe(f)
    if not p: return ['dosya açılamadı']
    tur = {x['codec_type'] for x in p.get('streams', [])}
    s = []
    if 'video' not in tur: s.append('görüntü akışı yok')
    if 'audio' not in tur: s.append('ses akışı yok')
    sure = float(p.get('format', {}).get('duration') or 0)
    if not 10 <= sure <= 180: s.append(f'süre beklenmedik ({sure:.1f} sn)')
    if boy:
        v = next((x for x in p['streams'] if x['codec_type'] == 'video'), {})
        if (v.get('width'), v.get('height')) != tuple(boy): s.append(f"boyut {v.get('width')}x{v.get('height')}, beklenen {boy[0]}x{boy[1]}")
    if s: return s
    return ses_sorunlari(_ses(f)) + goruntu_sorunlari(f, sure)


if __name__ == '__main__':
    kotu = 0
    for f in sys.argv[1:]:
        s = kontrol(f)
        print(('TAMAM  ' if not s else 'SORUN  ') + f + ('' if not s else '\n       - ' + '\n       - '.join(s)))
        kotu += bool(s)
    sys.exit(1 if kotu else 0)
