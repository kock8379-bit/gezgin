import json, subprocess, os, sys
from commons import api, search
# (file, search term, title prefix)
PICK=[
("sm1","Somerton Man","File:Somerton laundry tag"),("sm2","Somerton Man","File:Actual-tamam-shud"),
("sm3","Rubaiyat Omar Khayyam illustration","File:MU KPB 041"),("sm4","Somerton Man","File:Somerton prints"),
("sm5","Somerton Man","File:SomertonManStone"),
("dy0","Dyatlov tent 1959","File:Dyatlov Pass incident 02"),("dy1","Dyatlov Pass","File:Dyatlov pass incident accurate fancy map 1"),
("ax0","Axeman of New Orleans","File:Cartoon-Axeman"),("ax1","Axeman of New Orleans","File:Axeman Map New Orleans March 1919"),
("ax2","Canal Street New Orleans 1910s","File:Ceremonies - Louisiana - A scene in Canal Street, New Orleans, LA., on Armi"),
("ax3","Original Dixieland Jass Band","File:Original Dixieland Jass Band - A Brass Band Gone Crazy"),
("ax4","Original Dixieland Jass Band","File:Original Dixieland Jazz Band from Talking Machine World"),
("li0","Charles Lindbergh 1927 portrait","File:Charles Lindbergh 3c11742u.jpg"),("li1","Lindbergh kidnapping","File:Lindbergh baby poster1"),
("li2","Lindbergh kidnapping","File:Lindbergh Kidnapping Note.jpg"),("li3","Bruno Richard Hauptmann","File:Bruno Richard Hauptmann 1934 by NEA"),
("li4","Lindbergh kidnapping","File:Charles Lindbergh testifying"),
("lz0","Lizzie Borden","File:Lizzie borden.jpg"),("lz1","Borden house Fall River","File:Borden House 92 Second St"),
("lz2","Lizzie Borden","File:Lizzie Borden 1890"),("lz3","Fall River Massachusetts 1890s","File:Fall River station showing porte cochere"),
("lz4","Lizzie Borden","File:LizzieBorden.jpg"),
("j0","Whitechapel 1888","File:The Penny Illustrated Paper - Scenes of the Aldgate"),("j1","Punch Nemesis of Neglect","File:John Tenniel - Punch - The Nemesis of Neglect"),
("j2","Dear Boss letter","File:DearBossletterJacktheRipper"),("j3","From Hell letter","File:FromHellLetter"),
("j4","Whitechapel 1888","File:Police Notice to the Occupier"),("j5","Macnaghten memorandum","File:Macnaghten memorandum"),
("j6","Macnaghten memorandum","File:Michael Ostrogg"),("j7","Jack the Ripper Illustrated Police News","File:The Illustrated Police News - 13 October 1888"),
("j8","Whitechapel 1888","File:JacktheRipper1888"),
]
cache={}; cred=json.load(open("crimearch/credits.json")) if os.path.exists("crimearch/credits.json") else {}
for fn,term,pre in PICK:
    if fn in cred and os.path.exists(f"crimearch/{fn}.jpg"): continue
    if term not in cache:
        r=api({"action":"query","generator":"search","gsrsearch":term,"gsrnamespace":6,"gsrlimit":12,"prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":960})
        cache[term]=list((r.get("query",{}).get("pages",{}) or {}).values())
    m=[p for p in cache[term] if p["title"].startswith(pre)]
    if not m: print("MISS",fn,pre); continue
    p=m[0]; ii=p["imageinfo"][0]; md=ii.get("extmetadata",{})
    url=ii["url"] if ii.get("width",9999)<=960 else (ii.get("thumburl") or ii["url"])
    subprocess.run(["curl","-sS","-L","--max-time","60","-A","TarihinDipnotuBot/1.0","-o",f"crimearch/{fn}.dl",url],check=True)
    from PIL import Image
    try: Image.open(f"crimearch/{fn}.dl").convert("RGB").save(f"crimearch/{fn}.jpg",quality=92)
    except Exception as e: print("FAIL",fn); os.remove(f"crimearch/{fn}.dl"); continue
    os.remove(f"crimearch/{fn}.dl")
    import re
    art=re.sub("<[^>]+>","",md.get("Artist",{}).get("value",""))[:80]
    cred[fn]={"title":p["title"],"license":md.get("LicenseShortName",{}).get("value",""),"artist":art}
    print("OK",fn,p["title"][:70],cred[fn]["license"])
    json.dump(cred,open("crimearch/credits.json","w"),ensure_ascii=False,indent=1)
