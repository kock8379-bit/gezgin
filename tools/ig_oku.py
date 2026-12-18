"""Sen Olsan: son 8 Reels'in sayıları ve yorum metinleri (A/B sayımı). SADECE OKUR. Kullanıcı adı yazdırmaz."""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
TOK = os.environ.get("IG_TOKEN", "").strip(); IG = os.environ["IG_ID"]
def get(path, **p):
    p["access_token"] = TOK
    u = f"https://graph.facebook.com/v21.0/{path}?" + urllib.parse.urlencode(p)
    try:
        with urllib.request.urlopen(u, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_hata": e.code, "_govde": e.read().decode(errors="replace").replace(TOK, "***")[:300]}
acc = get(IG, fields="followers_count,media_count")
print("HESAP:", acc if "_hata" not in acc else acc.get("_govde","")[:200])
m = get(f"{IG}/media", fields="id,caption,timestamp,permalink,comments_count,like_count", limit=8)
if "_hata" in m: sys.exit(f"Medya okunamadi: {m}")
for it in m.get("data", []):
    ad = (it.get("caption") or "").split("\n")[0][:50]
    v = {}
    for met in ["views","plays","ig_reels_aggregated_all_plays_count","reach","saved","shares","total_interactions","ig_reels_avg_watch_time"]:
        ins = get(f"{it['id']}/insights", metric=met)
        if "_hata" in ins: v[met] = "x:" + ins.get("_govde", "")[60:150]; continue
        for d in ins.get("data", []):
            v[d["name"]] = (d.get("values") or [{}])[0].get("value", (d.get("total_value") or {}).get("value"))
    print(f"\n=== {it.get('timestamp','')[:10]} | {ad} | begeni {it.get('like_count')} | yorum {it.get('comments_count')} | {v}")
    c = get(f"{it['id']}/comments", fields="text,replies{text}", limit=100)
    a = b = 0
    for y in c.get("data", []):
        ts = [y.get("text", "")] + [r.get("text", "") for r in (y.get("replies") or {}).get("data", [])]
        for t in ts:
            print("   YORUM:", t.replace("\n", " ")[:160])
            s = t.strip().upper()
            ha = bool(re.search(r"(^|[^A-ZÇĞİÖŞÜ])A([^A-ZÇĞİÖŞÜ]|$)|🅰", s)); hb = bool(re.search(r"(^|[^A-ZÇĞİÖŞÜ])B([^A-ZÇĞİÖŞÜ]|$)|🅱", s))
            if ha and not hb: a += 1
            elif hb and not ha: b += 1
    print(f"   OY: A={a} B={b}")
