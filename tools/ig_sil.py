"""Sen Olsan: kullanıcının açıkça istediği TEK bir gönderiyi siler (SIL_LINK ile eşleşen)."""
import json, os, sys, urllib.parse, urllib.request, urllib.error
TOK=os.environ["IG_TOKEN"].strip(); IG=os.environ["IG_ID"]; LINK=os.environ["SIL_LINK"].strip().rstrip("/")
def req(method, path, **p):
    p["access_token"]=TOK; u=f"https://graph.facebook.com/v21.0/{path}?"+urllib.parse.urlencode(p)
    r=urllib.request.Request(u, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as x: return json.load(x)
    except urllib.error.HTTPError as e: return {"_hata":e.code,"_govde":e.read().decode(errors="replace").replace(TOK,"***")[:300]}
m=req("GET", f"{IG}/media", fields="id,permalink", limit=5)
hit=[x for x in m.get("data",[]) if x.get("permalink","").rstrip("/")==LINK]
if not hit: sys.exit("Gönderi bulunamadı: "+LINK)
r=req("DELETE", hit[0]["id"]); print("SIL SONUC:", r)
