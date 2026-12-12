"""Sen Olsan: herkese açık bir görsel adresini (VIDEO_URL) hesabın hikâyesine (STORIES) koyar."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
TOK = os.environ.get("IG_TOKEN", "").strip(); IG = os.environ["IG_ID"]; URL = os.environ.get("VIDEO_URL", "").strip()
def call(method, path, **p):
    p["access_token"] = TOK; q = urllib.parse.urlencode(p); u = f"https://graph.facebook.com/v21.0/{path}"
    req = urllib.request.Request(u + "?" + q) if method == "GET" else urllib.request.Request(u, data=q.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_hata": e.code, "_govde": e.read().decode(errors="replace").replace(TOK, "***")[:400]}
if not URL.startswith("https://"): sys.exit("Görsel adresi https ile başlamalı.")
kind = "video_url" if URL.lower().endswith(".mp4") else "image_url"
c = call("POST", f"{IG}/media", media_type="STORIES", **{kind: URL})
if "_hata" in c: sys.exit(f"Kapsayici olusturulamadi: {c}")
cid = c["id"]
for _ in range(40):
    s = call("GET", cid, fields="status_code")
    if s.get("status_code") == "FINISHED": break
    if s.get("status_code") == "ERROR": sys.exit(f"Islenemedi: {s}")
    time.sleep(5)
r = call("POST", f"{IG}/media_publish", creation_id=cid)
if "_hata" in r: sys.exit(f"Yayinlanamadi: {r}")
print("HIKAYE YAYINLANDI:", r.get("id"))
