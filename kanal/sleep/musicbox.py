import numpy as np, sys, subprocess
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; rng=np.random.default_rng(3)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def hz(n,oct): return 261.63*2**((N[n]+12*(oct-4))/12)
def note(f,dur,kind):
    L=int((dur+2.5)*SR); t=np.arange(L)/SR
    if kind=="box":
        parts=[(1,1,1.6),(2.0,0.25,0.7),(3.01,0.12,0.45),(5.4,0.05,0.2)]
    else: # soft piano-ish
        parts=[(1,1,2.2),(2,0.35,1.3),(3,0.12,0.8),(4,0.06,0.5)]
    y=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/tau) for r,a,tau in parts)
    att=np.minimum(1,t/0.004); return y*att
BRAHMS=[("E4",1),("E4",1),("G4",4),("E4",1),("E4",1),("G4",4),("E4",1),("G4",1),("C5",2),("B4",3),("A4",1),
 ("A4",2),("G4",2),("D4",1),("E4",1),("F4",2),("D4",2),("D4",1),("E4",1),("F4",4),("D4",1),("F4",1),("B4",1),("A4",1),("G4",2),("B4",2),
 ("C5",4),("C4",1),("C4",1),("C5",4),("A4",1),("F4",1),("G4",4),("E4",1),("C4",1),("F4",2),("G4",2),("A4",2),("G4",4),("C4",1),("C4",1),
 ("C5",4),("A4",1),("F4",1),("G4",4),("E4",1),("C4",1),("F4",2),("E4",2),("D4",2),("C4",6)]
TW=[]
for ph in ["CCGGAAG","FFEEDDC","GGFFEED","GGFFEED","CCGGAAG","FFEEDDC"]:
    for i,c in enumerate(ph): TW.append((c+"4",4 if i==6 else 2))
def render(mel,eighth,shift,kind,vol):
    tot=sum(d for _,d in mel)*eighth; out=np.zeros(int((tot+3)*SR))
    pos=0.0
    for n,d in mel:
        f=hz(n[0],int(n[1])+shift)
        v=vol*rng.uniform(0.85,1.0)
        s=note(f,d*eighth,kind)*v; i=int(pos*SR); out[i:i+len(s)]+=s[:len(out)-i]; pos+=d*eighth
    return out,tot
def pad(dur,root="C"):
    t=np.arange(int(dur*SR))/SR
    y=sum(np.sin(2*np.pi*hz(n,o)*t+p) for n,o,p in [("C",3,0),("G",3,1),("E",4,2)])*0.05
    env=np.minimum(1,t/4)*np.minimum(1,(dur-t)/4); return y*env
def piece(name,minutes):
    mel=BRAHMS if name=="brahms" else TW
    segs=[]; total=0; i=0
    plan=[(0,"box",False),(1,"box",True),(0,"piano",True),(1,"box",False),(0,"box",True),(-1,"piano",True)]
    while total<minutes*60:
        sh,kind,usepad=plan[i%len(plan)]
        eighth=(0.36 if name=="brahms" else 0.30)*rng.uniform(0.97,1.03)
        m,dur=render(mel,eighth,sh,kind,0.22 if kind=="box" else 0.18)
        if usepad: m[:int((dur+2)*SR)]+=pad(dur+2)
        segs.append(m); segs.append(np.zeros(int(1.5*SR))); total+=len(m)/SR+1.5; i+=1
    x=np.concatenate(segs)
    # soft reverb
    ir_t=np.arange(int(2.2*SR))/SR; ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t/0.6)
    ir=sosfilt(butter(2,3000,'low',fs=SR,output='sos'),ir); ir/=np.abs(ir).sum()/6
    wetL=fftconvolve(x,ir)[:len(x)]; wetR=fftconvolve(x,np.roll(ir,331))[:len(x)]
    st=np.stack([x*0.8+wetL*0.35,x*0.8+wetR*0.35],1)
    st*=10**(-1/20)/np.abs(st).max()*0.5
    return st
if __name__=="__main__":
    name,mins,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    st=piece(name,mins)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","aac","-b:a","160k",out],input=st.astype(np.float32).tobytes(),check=True)
    print(out,len(st)/SR)
