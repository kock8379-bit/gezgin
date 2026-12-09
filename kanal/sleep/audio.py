import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt, sosfilt_zi
SR=44100
rng=np.random.default_rng(11)
class F:
    def __init__(s,sos,ch=2): s.sos=sos; s.z=np.repeat(sosfilt_zi(sos)[:,:,None],ch,axis=2)*0
    def __call__(s,x): y,s.z=sosfilt(s.sos,x,axis=0,zi=s.z); return y
def bp(lo,hi,o=2): return butter(o,[lo,hi],btype='band',fs=SR,output='sos')
def lp(f,o=2): return butter(o,f,btype='low',fs=SR,output='sos')
def hp(f,o=2): return butter(o,f,btype='high',fs=SR,output='sos')
def lfo(t,periods,depth):
    v=np.zeros_like(t)
    for p,ph in periods: v+=np.sin(2*np.pi*t/p+ph)
    return 1+depth*v/len(periods)
def stream(gen,seconds,out,chunk=10,gain=1.0):
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","2","-i","-","-c:a","aac","-b:a","160k",out],stdin=subprocess.PIPE)
    n=int(seconds/chunk)
    for i in range(n):
        x=gen(i*chunk,chunk)
        x=np.tanh(x*gain)  # soft safety
        p.stdin.write((np.clip(x,-1,1)*32000).astype(np.int16).tobytes())
        if i%60==0: print(out,i*chunk,"s",flush=True)
    p.stdin.close(); p.wait()

def rain_gen():
    hiss_hp=F(hp(250)); hiss_lp=F(lp(5500)); body=F(bp(500,2500)); rumble=F(lp(140,4)); drop_bp=F(bp(1800,6000))
    th_lp=F(lp(90,4)); thun={"next":240.0,"events":[]}
    def g(t0,dur):
        n=int(dur*SR); t=t0+np.arange(n)/SR
        w=rng.standard_normal((n,2)); w[:,1]=0.6*w[:,1]+0.8*w[:,0]*0.5
        hiss=hiss_lp(hiss_hp(w))*0.16
        bod=body(rng.standard_normal((n,2)))*0.10
        rum=rumble(rng.standard_normal((n,2)))*0.9
        inten=lfo(t,[(73,0.3),(151,1.7),(37,4.0)],0.18)[:,None]
        # droplets on glass
        imp=np.zeros((n,2)); k=rng.poisson(30*dur)
        pos=rng.integers(0,n,k); amp=rng.uniform(0.2,1.0,k)**2; pan=rng.uniform(0,1,k)
        imp[pos,0]+=amp*(1-pan); imp[pos,1]+=amp*pan
        drops=drop_bp(imp)*0.55
        # gentle distant thunder, slow swell
        while thun["next"]<t0+dur:
            thun["events"].append(thun["next"]); thun["next"]+=rng.uniform(300,600)
        env=np.zeros(n)
        for e in thun["events"]:
            a=(t-e); m=(a>0)&(a<16)
            env[m]+=np.where(a[m]<3,(a[m]/3)**2,np.exp(-(a[m]-3)/4))
        thun["events"]=[e for e in thun["events"] if e+16>t0]
        th=th_lp(rng.standard_normal((n,2)))*env[:,None]*2.2
        return (hiss+bod+drops)*inten+rum*0.35+th
    return g

def brown_gen():
    st={"y":np.zeros(2)}; h=F(hp(25)); l=F(lp(900,1))
    def g(t0,dur):
        n=int(dur*SR); t=t0+np.arange(n)/SR
        w=rng.standard_normal((n,2))*0.02
        y=np.empty_like(w); v=st["y"].copy()
        # leaky integrator via lfilter
        from scipy.signal import lfilter
        y,zf=lfilter([1],[1,-0.997],w,axis=0,zi=v[None,:]); st["y"]=zf[0]
        y=l(h(y))*1.1
        return y*lfo(t,[(97,0.1),(211,2.2)],0.06)[:,None]
    return g

if __name__=="__main__":
    kind,secs,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    stream(rain_gen() if kind=="rain" else brown_gen(),secs,out,gain=0.7 if kind=="rain" else 0.6)
