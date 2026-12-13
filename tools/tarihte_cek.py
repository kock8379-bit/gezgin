# GitHub Actions işi: Vikipedi "tarihte bugün" verisini 366 gün için indirir.
# Çalıştırma: tanitim.yml betik=tools/tarihte_cek.py
# Çıktı: cikti/cekim-tarih/MM-DD.json  {"tr": {...feed...}, "en": {events, births}}
# Nazik: istekler arası 0.6 sn, 429/5xx'te bekleyip tekrar dener; hız sınırını aşmaz.
import json, os, time, urllib.request, urllib.error

UA = "GezginHarita/1.0 (https://gezginharita.com; kock8379-bit@users.noreply.github.com)"
OUT = "cikti/cekim-tarih"
os.makedirs(OUT, exist_ok=True)
GUN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def al(url):
    for d in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40)
            return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
            bek = int(e.headers.get("Retry-After") or 0) or 10 * (d + 1)
            print("bekle", e.code, bek, url, flush=True)
            time.sleep(bek)
        except Exception as e:
            print("hata", e, url, flush=True)
            time.sleep(10 * (d + 1))
    return None


def sade(lst, n):
    o = []
    for x in (lst or [])[:n]:
        p = [q.get("titles", {}).get("normalized") or q.get("title") for q in x.get("pages", [])[:3]]
        o.append({"y": x.get("year"), "t": x.get("text", ""), "p": [q for q in p if q]})
    return o


eksik = []
for a in range(12):
    for g in range(1, GUN[a] + 1):
        k = f"{a + 1:02d}-{g:02d}"
        dos = f"{OUT}/{k}.json"
        if os.path.exists(dos):
            continue
        tr = al(f"https://tr.wikipedia.org/api/rest_v1/feed/onthisday/all/{a + 1:02d}/{g:02d}")
        time.sleep(0.6)
        en = al(f"https://en.wikipedia.org/api/rest_v1/feed/onthisday/all/{a + 1:02d}/{g:02d}")
        time.sleep(0.6)
        if tr is None and en is None:
            eksik.append(k)
            continue
        tr = tr or {}
        en = en or {}
        v = {
            "tr": {
                "selected": sade(tr.get("selected"), 40),
                "events": sade(tr.get("events"), 120),
                "births": sade(tr.get("births"), 200),
                "holidays": sade(tr.get("holidays"), 20),
            },
            "en": {
                "selected": sade(en.get("selected"), 40),
                "events": sade(en.get("events"), 80),
                "births": sade(en.get("births"), 120),
            },
        }
        json.dump(v, open(dos, "w"), ensure_ascii=False)
        print(k, len(v["tr"]["events"]), len(v["tr"]["births"]), flush=True)

print("bitti; eksik:", eksik)
