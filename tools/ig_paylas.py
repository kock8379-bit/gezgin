"""Instagram Reels paylaşımı (GitHub Actions'tan çalışır).

MOD=kontrol  -> sadece anahtarı dener, hiçbir şey paylaşmaz
MOD=paylas   -> VIDEO_URL + ACIKLAMA ile paylaşır
MOD=otomatik -> sıradaki, otomatik kontrolden 'temiz' geçmiş ve daha önce
                paylaşılmamış videoyu paylaşır, tools/ig-paylasilan.json'a yazar
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta

TOK = os.environ.get("IG_TOKEN", "").strip()
IG = os.environ.get("IG_ID", "17841479766132499")
MOD = os.environ.get("MOD", "kontrol")
KAYIT = "tools/ig-paylasilan.json"
REPO = "kock8379-bit/gezgin"


def call(host, path, params=None, post=False):
    p = dict(params or {}); p["access_token"] = TOK
    data = urllib.parse.urlencode(p).encode()
    url = f"https://{host}/v21.0/{path}"
    req = urllib.request.Request(url, data=data) if post else urllib.request.Request(url + "?" + data.decode())
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_hata": e.code, "_govde": e.read().decode(errors="replace").replace(TOK, "***")[:400]}


def hedef_bul():
    for h in ("graph.facebook.com", "graph.instagram.com"):
        r = call(h, IG, {"fields": "username,followers_count,media_count"})
        if "_hata" not in r:
            print(f"TAMAM ({h}): @{r.get('username')} · takipci {r.get('followers_count')} · gonderi {r.get('media_count')}")
            return h
        print(f"{h} olmadi: {r['_hata']} {r['_govde']}")
    sys.exit("Anahtar calismadi")


def yayinla(host, url, cap):
    c = call(host, f"{IG}/media", {"media_type": "REELS", "video_url": url, "caption": cap, "share_to_feed": "true", "thumb_offset": "1500"}, post=True)  # kapak: 1,5. saniye (ilk kare siyah)
    if "id" not in c:
        sys.exit(f"Kapsayici olusmadi: {c}")
    for _ in range(60):
        s = call(host, c["id"], {"fields": "status_code,status"})
        st = s.get("status_code"); print("durum:", st)
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"Video islenemedi: {s}")
        time.sleep(10)
    else:
        sys.exit("Video isleme zaman asimi")
    p = call(host, f"{IG}/media_publish", {"creation_id": c["id"]}, post=True)
    if "id" not in p:
        sys.exit(f"Yayinlanamadi: {p}")
    link = call(host, p["id"], {"fields": "permalink"}).get("permalink", p["id"])
    print("YAYINLANDI:", link)
    return link


def video_url(it):
    n = f"gezgin-{it['f']}.mp4"
    if it.get("hd") == "dal":
        u = f"https://raw.githubusercontent.com/{REPO}/paylasim-videolari/{n}"
    elif it.get("paket"):
        u = f"https://github.com/{REPO}/releases/download/{it['paket']}/{n}"
    else:
        u = f"https://gezginharita.com/video/{it['f']}.mp4"
    # Yönlendirmeyi çöz (release dosyaları başka adrese yönlenir)
    req = urllib.request.Request(u, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200:
            sys.exit(f"Video erisilemiyor: {u}")
        return r.geturl()


def sira():
    elle = json.load(open("video/paylasim.json"))
    gece = json.load(open("video/liste.json"))
    seen = {x["f"] for x in elle}
    gece = sorted([x for x in gece if x and x.get("f") and x["f"] not in seen and x.get("paylas") and x.get("kalite") != "sorunlu"],
                  key=lambda x: str(x.get("tarih")))
    return elle + gece


if not TOK:
    sys.exit("IG_TOKEN bulunamadi")
host = hedef_bul()

if MOD == "kontrol":
    print("Kontrol modu: hicbir sey paylasilmadi.")
elif MOD == "paylas":
    url = os.environ.get("VIDEO_URL", "").strip()
    if not url.startswith("https://"):
        sys.exit("video_url gerekli (https)")
    yayinla(host, url, os.environ.get("ACIKLAMA", ""))
elif MOD == "otomatik":
    kayit = json.load(open(KAYIT))
    bugun = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d")
    if any(k.get("tarih") == bugun and k.get("oto") for k in kayit):
        print("Bugun zaten otomatik paylasildi."); sys.exit(0)
    yapildi = {k["f"] for k in kayit}
    # Haftalık plan (İstanbul saati): Pzt–Per tanıtım videosu, Cuma rota, Cumartesi Gezgin Zaman,
    # Pazar diğer özellikler. O türde son 28 günde paylaşılmamış video yoksa o gün tanıtım paylaşılır.
    PLAN = {4: "rota", 5: "zaman", 6: "ozellik"}
    tur = PLAN.get(datetime.now(timezone(timedelta(hours=3))).weekday())
    if tur and os.path.exists("video/reklamlar.json"):
        son = {}
        for k in kayit:
            son[k["f"]] = max(son.get(k["f"], ""), k.get("tarih", ""))
        sinir = (datetime.now(timezone(timedelta(hours=3))) - timedelta(days=28)).strftime("%Y-%m-%d")
        rek = [r for r in json.load(open("video/reklamlar.json"))
               if r.get("kalite") == "temiz" and r.get("tur", "ozellik") == tur and son.get(r["f"], "") < sinir]
        if rek:
            it = min(rek, key=lambda r: son.get(r["f"], ""))
            print(f"Haftalik plan ({tur}):", it["f"])
            link = yayinla(host, video_url(it), it["paylas"]["tr"])
            kayit.append({"f": it["f"], "ad": it["t"][0], "tarih": bugun, "link": link, "oto": True, "reklam": True, "tur": tur})
            json.dump(kayit, open(KAYIT, "w"), ensure_ascii=False, indent=1)
            open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("degisti=1\n")
            sys.exit(0)
        print(f"{tur} turunde uygun video yok; tanitim paylasiliyor.")
    aday = [it for it in sira() if it["f"] not in yapildi and it.get("kalite") == "temiz" and (it.get("paylas") or {}).get("tr")]
    if not aday:
        print("Paylasilacak yeni video yok."); sys.exit(0)
    it = aday[0]
    print("Siradaki:", it["f"], "-", it["t"][0])
    link = yayinla(host, video_url(it), it["paylas"]["tr"])
    kayit.append({"f": it["f"], "ad": it["t"][0], "tarih": bugun, "link": link, "oto": True})
    json.dump(kayit, open(KAYIT, "w"), ensure_ascii=False, indent=1)
    open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("degisti=1\n")
else:
    sys.exit("Bilinmeyen mod")
