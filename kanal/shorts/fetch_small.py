import json, subprocess, os, re
from commons import api
from PIL import Image
T={"sm1":"File:Somerton laundry tag.jpg","lz4":"File:LizzieBorden.jpg","j3":"File:FromHellLetter.jpg","j6":"File:Michael Ostrogg.jpg",
   "j4":None,"j0":None}
cred=json.load(open("crimearch/credits.json"))
# resolve full titles for j0/j4 via prefix search
r=api({"action":"query","list":"allimages","aifrom":"Police Notice to the Occupier","ailimit":2}); T["j4"]=r["query"]["allimages"][0]["title"] if r.get("query") else None
r=api({"action":"query","list":"allimages","aifrom":"The Penny Illustrated Paper - Scenes of the Aldgate","ailimit":2}); T["j0"]=r["query"]["allimages"][0]["title"] if r.get("query") else None
for fn,title in T.items():
    if not title: continue
    title=title if title.startswith("File:") else "File:"+title
    r=api({"action":"query","titles":title,"prop":"imageinfo","iiprop":"size|extmetadata"})
    p=list(r["query"]["pages"].values())[0]; ii=p["imageinfo"][0]; w=ii["width"]
    sw=max([x for x in [1280,960,640,500,330,250] if x<w] or [w])
    r=api({"action":"query","titles":title,"prop":"imageinfo","iiprop":"url","iiurlwidth":sw})
    url=list(r["query"]["pages"].values())[0]["imageinfo"][0].get("thumburl")
    subprocess.run(["curl","-sS","-L","--max-time","60","-A","TarihinDipnotuBot/1.0","-o","/tmp/dl",url])
    try: Image.open("/tmp/dl").convert("RGB").save(f"crimearch/{fn}.jpg",quality=92)
    except Exception: print("FAIL",fn,sw); continue
    md=ii.get("extmetadata",{})
    cred[fn]={"title":title,"license":md.get("LicenseShortName",{}).get("value",""),"artist":re.sub("<[^>]+>","",md.get("Artist",{}).get("value",""))[:80]}
    print("OK",fn,title[:60],sw)
json.dump(cred,open("crimearch/credits.json","w"),ensure_ascii=False,indent=1)
