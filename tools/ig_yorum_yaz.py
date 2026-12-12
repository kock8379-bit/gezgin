"""Sen Olsan: hesabın en son Reels'ine tek bir yorum yazar (ACIKLAMA = yorum metni).
Güvenlik: en son gönderinin açıklamasında HEDEF metni (varsayılan 'Bölüm 2') yoksa hiçbir şey yazmaz."""
import json, os, sys, urllib.parse, urllib.request, urllib.error
TOK = os.environ.get("IG_TOKEN", "").strip(); IG = os.environ["IG_ID"]
METIN = os.environ.get("ACIKLAMA", "").strip(); HEDEF = os.environ.get("HEDEF", "").strip() or "Bölüm"
def call(method, path, **p):
    p["access_token"] = TOK
    q = urllib.parse.urlencode(p)
    u = f"https://graph.facebook.com/v21.0/{path}"
    req = urllib.request.Request(u + "?" + q) if method == "GET" else urllib.request.Request(u, data=q.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_hata": e.code, "_govde": e.read().decode(errors="replace").replace(TOK, "***")[:400]}
if not METIN: sys.exit("Yorum metni boş.")
m = call("GET", f"{IG}/media", fields="id,caption,permalink", limit=1)
if "_hata" in m or not m.get("data"): sys.exit(f"Medya okunamadi: {m}")
son = m["data"][0]
if HEDEF not in (son.get("caption") or ""):
    sys.exit(f"En son gönderi beklenen bölüm değil, yorum YAZILMADI: {son.get('permalink')}")
r = call("POST", f"{son['id']}/comments", message=METIN)
if "_hata" in r: sys.exit(f"Yorum yazilamadi: {r}")
print("YORUM YAZILDI:", son.get("permalink"))
