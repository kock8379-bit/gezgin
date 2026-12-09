import json, subprocess, re, os, sys
from commons import api
from PIL import Image
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
TOPICS={
 "pig":["Pig War San Juan Island 1859","English Camp San Juan Island","George Pickett"],
 "summer1816":["Year Without a Summer 1816","Tambora caldera","Turner Chichester Canal"],
 "lagari":["Galata Tower Istanbul engraving","Murad IV portrait","Ottoman Istanbul 17th century"],
 "stink":["Great Stink 1858","Punch Father Thames","Joseph Bazalgette"],
 "laughter":["Tanganyika 1960s","Kashasha","Lake Victoria Bukoba"],
 "bucket":["Ghirlandina Modena","Secchia rapita","Modena Duomo","Bologna towers medieval"],
 "tulip":["Tulip mania","Semper Augustus tulip","Brueghel satire tulip mania"],
 "gardner":["Isabella Stewart Gardner Museum","Storm on the Sea of Galilee Rembrandt","The Concert Vermeer"],
 "maxheadroom":["WGN-TV Chicago","Chicago skyline 1987","television static"],
 "isdal":["Isdalen Bergen","Bergen 1970","Ulriken Bergen"],
 "flannan":["Flannan Isles lighthouse","Eilean Mor Flannan","Flannan Isles"],
 "leprince":["Louis Le Prince","Roundhay Garden Scene","Le Prince camera"],
 "jim":["Jim Thompson House Bangkok","Cameron Highlands forest","Thai silk weaving loom","Tanah Rata Cameron Highlands"],
 "cooper":["D. B. Cooper FBI sketch","Northwest Orient Boeing 727","D. B. Cooper money"],
}
OK=re.compile(r"public domain|pd|cc0|cc by",re.I)
cred=json.load(open(f"{OUT}/credits.json")) if os.path.exists(f"{OUT}/credits.json") else {}
ONLY=sys.argv[2].split(",") if len(sys.argv)>2 else None
for key,terms in TOPICS.items():
    if ONLY and key not in ONLY: continue
    n=0
    for term in terms:
        try: r=api({"action":"query","generator":"search","gsrsearch":term,"gsrnamespace":6,"gsrlimit":8,"prop":"imageinfo","iiprop":"url|size|extmetadata|mime"})
        except Exception: continue
        for p in (r.get("query",{}).get("pages",{}) or {}).values():
            if n>=5: break
            ii=p["imageinfo"][0]; md=ii.get("extmetadata",{}); lic=md.get("LicenseShortName",{}).get("value","")
            if not OK.search(lic) or ii.get("mime") not in ("image/jpeg","image/png") or ii["width"]<400: continue
            w=ii["width"]; sw=max([x for x in [1280,960,640,500] if x<w] or [w])
            try: r2=api({"action":"query","titles":p["title"],"prop":"imageinfo","iiprop":"url","iiurlwidth":sw})
            except Exception: continue
            try: url=list(r2["query"]["pages"].values())[0]["imageinfo"][0]["thumburl"]
            except Exception: continue
            fn=f"{key}_{n}.jpg"
            subprocess.run(["curl","-sS","-L","--max-time","60","-A","TarihinDipnotuBot/1.0","-o","/tmp/dlw",url])
            try: Image.open("/tmp/dlw").convert("RGB").save(f"{OUT}/{fn}",quality=90)
            except Exception: continue
            cred[fn]={"title":p["title"],"license":lic,"artist":re.sub("<[^>]+>","",md.get("Artist",{}).get("value",""))[:80],"term":term}
            print("OK",fn,p["title"][:60],lic,flush=True); n+=1
        json.dump(cred,open(f"{OUT}/credits.json","w"),ensure_ascii=False,indent=1)
print("DONE",len(cred))
