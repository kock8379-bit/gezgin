"""Sen Olsan: TEK bir Reels paylaşır (kullanıcı onayıyla elle tetiklenir). VIDEO_URL, KAPAK_URL, ACIKLAMA."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
TOK=os.environ["IG_TOKEN"].strip(); IG=os.environ["IG_ID"]
def call(path, params, post=False):
    params=dict(params, access_token=TOK); data=urllib.parse.urlencode(params).encode()
    u=f"https://graph.facebook.com/v21.0/{path}"
    req=urllib.request.Request(u, data=data if post else None) if post else urllib.request.Request(u+"?"+urllib.parse.urlencode(params))
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit("HATA "+str(e.code)+": "+e.read().decode(errors="replace").replace(TOK,"***")[:400])
if os.environ.get("TUR")=="hikaye":
    u=os.environ["VIDEO_URL"]
    p={"media_type":"STORIES","image_url":u} if u.lower().endswith((".jpg",".jpeg",".png")) else {"media_type":"STORIES","video_url":u}
else:
    p={"media_type":"REELS","video_url":os.environ["VIDEO_URL"],"caption":os.environ["ACIKLAMA"],"share_to_feed":"true"}
    if os.environ.get("KAPAK_URL"): p["cover_url"]=os.environ["KAPAK_URL"]
c=call(f"{IG}/media",p,post=True); cid=c["id"]; print("Kapsayici hazirlaniyor")
for _ in range(60):
    time.sleep(10); st=call(cid,{"fields":"status_code,status"})
    if st.get("status_code")=="FINISHED": break
    if st.get("status_code")=="ERROR": sys.exit("Video islenemedi: "+str(st.get("status")))
else: sys.exit("Zaman asimi")
m=call(f"{IG}/media_publish",{"creation_id":cid},post=True)
time.sleep(3); info=call(m["id"],{"fields":"permalink,timestamp"}) if os.environ.get("TUR")!="hikaye" else {"permalink":"(hikaye) id "+m["id"],"timestamp":""}
print("YAYINLANDI:",info.get("permalink"),info.get("timestamp"))
