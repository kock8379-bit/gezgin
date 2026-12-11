"""Sen Olsan: son Reels'in yorumlarındaki A/B oylarını sayar. SADECE OKUR, hiçbir şey paylaşmaz/yazmaz.
Kullanıcı adlarını yazdırmaz; sadece yorum metinlerini ve sayımı yazar."""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
TOK = os.environ.get("IG_TOKEN", "").strip(); IG = os.environ["IG_ID"]
def get(path, **p):
    p["access_token"] = TOK
    u = f"https://graph.facebook.com/v21.0/{path}?" + urllib.parse.urlencode(p)
    try:
        with urllib.request.urlopen(u, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_hata": e.code, "_govde": e.read().decode(errors="replace").replace(TOK, "***")[:400]}
m = get(f"{IG}/media", fields="id,caption,timestamp,permalink,comments_count,like_count,media_type", limit=5)
if "_hata" in m: sys.exit(f"Medya okunamadi: {m}")
for it in m.get("data", []):
    print("MEDYA:", it.get("timestamp"), it.get("media_type"), it.get("permalink"), "yorum:", it.get("comments_count"), "begeni:", it.get("like_count"))
hedef = m["data"][0]
yorumlar, url = [], f"{hedef['id']}/comments"
c = get(url, fields="text,timestamp,replies{text}", limit=100)
if "_hata" in c: sys.exit(f"Yorumlar okunamadi: {c}")
for y in c.get("data", []):
    yorumlar.append(y.get("text", ""))
    for r in (y.get("replies") or {}).get("data", []): yorumlar.append(r.get("text", ""))
a = b = 0
for t in yorumlar:
    s = t.strip().upper()
    print("YORUM:", t.replace("\n", " ")[:200])
    ha = bool(re.search(r"(^|[^A-ZÇĞİÖŞÜ])A([^A-ZÇĞİÖŞÜ]|$)|🅰", s)); hb = bool(re.search(r"(^|[^A-ZÇĞİÖŞÜ])B([^A-ZÇĞİÖŞÜ]|$)|🅱", s))
    if ha and not hb: a += 1
    elif hb and not ha: b += 1
print(f"SONUC: A={a} B={b} (toplam yorum {len(yorumlar)})")
