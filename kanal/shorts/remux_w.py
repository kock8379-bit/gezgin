import json,subprocess,sys,copy
sys.argv=[sys.argv[0]]+sys.argv[1:]
from sound import build_audio
import contentW1214 as M
slugs=sys.argv[1].split(",")
durs=json.load(open("vo/durs.json"))
for v in M.V:
    if v["slug"] not in slugs: continue
    v=copy.deepcopy(v); od=f"work/{v['slug']}"
    for sc,d in zip(v["scenes"],durs[v["slug"]]): sc["dur"]=round(max(3.5,d+0.3+0.55),2)
    mix=build_audio(v["slug"],v["scenes"],v["root"],"/home/claude/shorts/vo",od)
    final=f"out/{v['slug']}.mp4"
    subprocess.run(["ffmpeg","-nostdin","-y","-loglevel","error","-i",f"{od}/silent.mp4","-i",mix,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",final+".tmp.mp4"],check=True)
    subprocess.run(["mv",final+".tmp.mp4",final]); print("remuxed",final,flush=True)
