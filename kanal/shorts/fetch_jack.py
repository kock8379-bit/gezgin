import json, subprocess, re
from commons import api
from PIL import Image
T={"j10":"File:Dorset-street-1902.jpg","j11":"File:Druitt2.jpg","j12":"File:Catherine Eddowes - Plan of Mitre Square.jpg","j13":"File:The Illustrated Police News - 13 October 1888 - Jack the Ripper.jpg"}
cred=json.load(open("crimearch/credits.json"))
for fn,title in T.items():
    import os
    if os.path.exists(f"crimearch/{fn}.jpg"): continue
    r=api({"action":"query","titles":title,"prop":"imageinfo","iiprop":"size|extmetadata"})
    p=list(r["query"]["pages"].values())[0]
    if "imageinfo" not in p: print("MISS",fn); continue
    ii=p["imageinfo"][0]; w=ii["width"]
    sw=max([x for x in [1280,960,640,500,330,250] if x<w] or [w])
    r=api({"action":"query","titles":title,"prop":"imageinfo","iiprop":"url","iiurlwidth":sw})
    url=list(r["query"]["pages"].values())[0]["imageinfo"][0].get("thumburl")
    subprocess.run(["curl","-sS","-L","--max-time","60","-A","TarihinDipnotuBot/1.0","-o","/tmp/dl",url])
    try: Image.open("/tmp/dl").convert("RGB").save(f"crimearch/{fn}.jpg",quality=92)
    except Exception: print("FAIL",fn); continue
    md=ii.get("extmetadata",{})
    cred[fn]={"title":title,"license":md.get("LicenseShortName",{}).get("value",""),"artist":re.sub("<[^>]+>","",md.get("Artist",{}).get("value",""))[:80]}
    print("OK",fn,sw)
json.dump(cred,open("crimearch/credits.json","w"),ensure_ascii=False,indent=1)
