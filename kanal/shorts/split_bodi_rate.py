import re, json, subprocess, sys, numpy as np, os
CHAIN=("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
       "highpass=f=80,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.2:g=1.5,"
       "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,aresample=44100")
def silences(wav):
    out=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=noise=-38dB:d=0.22","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
    return list(zip(st,en))
def split(wav,lines,slugs_idx,dur):
    sil=[(a,b) for a,b in silences(wav) if a>0.3 and b<dur-0.3]
    cand=[(a+b)/2 for a,b in sil]; w=[b-a for a,b in sil]
    N=len(lines); chars=np.array([len(re.sub(r"\d","xxx",l)) for l in lines],float)
    speech=dur-sum(w)*0.6; rate=speech/chars.sum()
    pts=[0.0]+cand+[dur]; wts=[9]+w+[9]; K=len(pts)
    INF=1e18; dp=np.full((N+1,K),INF); bk=np.zeros((N+1,K),int); dp[0][0]=0
    for n in range(1,N+1):
        for j in range(1,K):
            if n==N and j!=K-1: continue
            if n<N and j==K-1: continue
            best=INF;bi=0; exp=rate*chars[n-1]
            for i in range(j):
                if dp[n-1][i]>=INF: continue
                d=pts[j]-pts[i]; c=dp[n-1][i]+((d-exp)**2)/exp - 2.0*min(wts[j],1.2)
                if c<best: best=c;bi=i
            dp[n][j]=best; bk[n][j]=bi
    cuts=[K-1]; j=K-1
    for n in range(N,0,-1): j=bk[n][j]; cuts.append(j)
    cuts=cuts[::-1]; segs=[(pts[cuts[i]],pts[cuts[i+1]]) for i in range(N)]
    return segs,rate
if __name__=="__main__":
    wav,txt,prefix=sys.argv[1],sys.argv[2],sys.argv[3]
    slugs=sys.argv[4].split(",")
    lines=[l.replace("<short pause>","").strip() for l in open(txt) if l.strip()]
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav]))
    segs,rate=split(wav,lines,None,dur)
    per=len(lines)//len(slugs)
    durs=json.load(open("vo/durs.json")) if os.path.exists("vo/durs.json") else {}
    for k,(a,b) in enumerate(segs):
        slug=slugs[k//per]; i=k%per
        out=f"vo/{slug}_{i}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",wav,"-af",f"atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"+CHAIN,"-ac","1",out],check=True)
        r=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).strip()
        d=float(r) if r!=b"N/A" else 0.0
        durs.setdefault(slug,[None]*per); durs[slug][i]=round(d,3)
        exp=rate*len(re.sub(r"\d","xxx",lines[k])); flag="  <<" if abs(d-exp)>max(1.2,0.3*exp) else ""
        print(f"{slug} {i:2d} {a:7.2f}-{b:7.2f} d={d:5.2f} exp={exp:5.2f}{flag} | {lines[k][:50]}")
    json.dump(durs,open("vo/durs.json","w"),indent=1)
