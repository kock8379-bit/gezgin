import numpy as np, json, sys, subprocess
SR=44100
ev=json.load(open(sys.argv[1])); total=ev["total"]; game=ev["game"]
N=int((total+1)*SR); L=np.zeros(N); Rr=np.zeros(N)
rng=np.random.default_rng(1)
def pluck(f,dur=0.35,bright=1.0):
    t=np.arange(int(dur*SR))/SR
    y=np.sin(2*np.pi*f*t)+0.35*bright*np.sin(2*np.pi*2*f*t)*np.exp(-t*18)+0.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*30)
    return y*np.exp(-t*9)*np.minimum(1,t/0.002)
def pop():
    t=np.arange(int(0.08*SR))/SR
    return rng.standard_normal(len(t))*np.exp(-t*60)*0.5+np.sin(2*np.pi*(900-5000*t)*t)*np.exp(-t*40)
scale=[261.6,293.7,329.6,392.0,440.0]; notes=[f*m for m in (1,2,4) for f in scale]
seq=notes[:11]+notes[9:0:-1]
PAN=[0.3,0.7,0.45,0.55,0.35,0.65]
last=-1; idx=0
def put(y,t,pan,g):
    i=int(t*SR); n=min(len(y),N-i)
    if n<=0: return
    L[i:i+n]+=y[:n]*g*(1-pan); Rr[i:i+n]+=y[:n]*g*pan
for t,kind,k,v in ev["events"]:
    if t>game: continue
    if kind=="b":
        if t-last<0.045: continue
        last=t; f=seq[idx%len(seq)]; idx+=1
        put(pluck(f,0.4,v),t,PAN[k],0.22*(0.5+0.5*v))
    else:
        put(pop(),t,PAN[k],0.25)
        put(pluck(scale[k%5]*4,0.6,1.0)+0.5*pluck(scale[k%5]*6,0.6),t,PAN[k],0.12)
# winner fanfare
for j,f in enumerate([523.3,659.3,784,1046.5]):
    put(pluck(f,1.2)+0.4*pluck(f*2,1.2),game+0.05+j*0.12,0.5,0.35)
# soft pad bed
t=np.arange(N)/SR
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in [(130.8,0),(196,1),(261.6,2)])*0.02*np.minimum(1,t/2)
L+=pad; Rr+=pad
x=np.stack([L,Rr],1); x/=np.abs(x).max()*1.05
subprocess.run(["ffmpeg","-v","error","-y","-f","f64le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-14:TP=-1.5","-ar","44100",sys.argv[2]],input=x.tobytes(),check=True)
print("audio ok")
