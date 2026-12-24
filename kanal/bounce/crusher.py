import numpy as np, math, sys, json
from engine import *
import os
R=440; BR=13; SPEED=520; ARMS=int(os.environ.get("ARMS","3")); ARML0=130; ARMG=7.5; ARMW=16; HUB=46; GAME=42.0; TAIL=2.5
PAL=["RED","BLUE","GREEN","YELLOW","PURPLE","ORANGE","PINK","CYAN"]
class Sim:
    def __init__(s,seed,psplit,w0,wacc):
        s.rng=np.random.default_rng(seed); s.crng=np.random.default_rng(seed+99); s.ps=psplit; s.w0=w0; s.wacc=wacc
        s.p=np.zeros((0,2)); s.v=np.zeros((0,2)); s.c=np.zeros(0,int); s.t=0; s.ang=0
        s.ev=[]; s.parts=[]; s.over=None; s.hist=[]
        for _ in range(4): s.add(CX+s.rng.uniform(-300,300),CY-320+s.rng.uniform(-40,40),s.rng.uniform(0,6.28),int(s.rng.integers(8)))
    def add(s,x,y,a,c):
        if len(s.p)>=320: return
        s.p=np.vstack([s.p,[x,y]]); s.v=np.vstack([s.v,[SPEED*math.cos(a),SPEED*math.sin(a)]]); s.c=np.append(s.c,c)
    def step(s,dt):
        s.t+=dt; t=s.t; w=s.w0+s.wacc*t; s.ang+=w*dt
        s.p+=s.v*dt
        d=s.p-[CX,CY]; dist=np.hypot(d[:,0],d[:,1]); kill=set()
        for i in np.nonzero(dist>R-BR)[0]:
            n=d[i]/dist[i]; vn=s.v[i]@n
            if vn>0:
                s.v[i]-=2*vn*n; s.ev.append((t,"b",int(s.c[i]),1.0))
                if s.rng.random()<s.ps*max(0.0,1-len(s.p)/170):
                    a=math.atan2(s.v[i,1],s.v[i,0])+s.rng.choice([-0.5,0.5])
                    s.add(*(s.p[i]-n*4),a,int(s.crng.integers(8))); s.ev.append((t,"s",int(s.c[i]),1.0))
            s.p[i]=[CX,CY]+n*(R-BR)
        # blades
        for k in range(ARMS):
            a=s.ang+k*2*math.pi/ARMS; ux,uy=math.cos(a),math.sin(a)
            arml=min(R-BR-10,ARML0+ARMG*t); proj=np.clip(d[:,0]*ux+d[:,1]*uy,0,arml); px=d[:,0]-proj*ux; py=d[:,1]-proj*uy
            hit=np.nonzero(np.hypot(px,py)<BR+ARMW/2)[0]; kill.update(hit.tolist())
        kill.update(np.nonzero(dist<HUB+BR)[0].tolist())
        if kill:
            for i in kill: s.parts.append([*s.p[i],t,int(s.c[i])]); s.ev.append((t,"k",int(s.c[i]),1.0))
            keep=np.ones(len(s.p),bool); keep[list(kill)]=False; s.p,s.v,s.c=s.p[keep],s.v[keep],s.c[keep]
        if len(s.p)>1:
            dx=s.p[:,None,:]-s.p[None,:,:]; dd=np.hypot(dx[...,0],dx[...,1])
            for i,j in zip(*np.nonzero(np.triu(dd<2*BR,1))):
                n=dx[i,j]/max(dd[i,j],1e-6); rel=(s.v[i]-s.v[j])@n; ov=2*BR-dd[i,j]; s.p[i]+=n*ov/2; s.p[j]-=n*ov/2
                if rel<0: s.v[i]-=rel*n; s.v[j]+=rel*n
        s.parts=[q for q in s.parts if t-q[2]<0.5]
        if s.over is None and (len(s.p)==0 or t>=GAME): s.over=t
def simulate(seed,ps,w0,wacc,record=False):
    s=Sim(seed,ps,w0,wacc); fr=[]
    for f in range(int((GAME+TAIL)*FPS)):
        if s.over is not None and s.t>s.over+TAIL: break
        for _ in range(2): s.step(1/(FPS*2))
        s.hist.append(len(s.p))
        if record: fr.append((s.p.copy(),s.c.copy(),[q[:] for q in s.parts],s.ang,s.t,len(s.p),s.over))
    return s,fr
if __name__=="__main__" and sys.argv[1]=="search":
    for seed in range(int(sys.argv[2]),int(sys.argv[3])):
        for ps,w0,wacc in [(0.35,1.0,0.02),(0.45,1.0,0.02)]:
            s,_=simulate(seed,ps,w0,wacc)
            h=np.array(s.hist); print(seed,ps,"max",h.max(),"at",round(h.argmax()/FPS,1),"n@30",h[min(len(h)-1,1800)],"end",h[min(len(h)-1,int(GAME*FPS)-1)],"over",round(s.over,1),flush=True)
if __name__=="__main__" and sys.argv[1]=="render":
    seed=int(sys.argv[2]); ps=float(sys.argv[3]); out=sys.argv[4]
    s,frames=simulate(seed,ps,1.0,0.02,record=True); BG=make_bg()
    wr=Writer(out+".v.mp4"); peak=0
    for fi,(P,C,PA,ang,t,n,over) in enumerate(frames):
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA"); peak=max(peak,n)
        ring(d,CX,CY,R+6,[],0,hue(t,0.3))
        arml=min(R-BR-10,ARML0+ARMG*t); bc=(240,240,255)
        for k in range(ARMS):
            a=ang+k*2*math.pi/ARMS; x2,y2=CX+arml*math.cos(a),CY+arml*math.sin(a)
            d.line([CX,CY,x2,y2],fill=(255,80,90,60),width=ARMW+16); d.line([CX,CY,x2,y2],fill=bc,width=ARMW)
            d.ellipse([x2-ARMW/2,y2-ARMW/2,x2+ARMW/2,y2+ARMW/2],fill=bc)
        d.ellipse([CX-HUB,CY-HUB,CX+HUB,CY+HUB],fill=(255,80,90)); d.ellipse([CX-HUB+12,CY-HUB+12,CX+HUB-12,CY+HUB-12],fill=(30,18,40))
        for (x,y),c in zip(P,C): ball(fr,x,y,COL[PAL[c]],BR)
        for x,y,t0,c in PA: burst(d,x,y,(t-t0)/0.5,COL[PAL[int(c)]],n=8,spread=90,size=6)
        d.text((W/2,150),"EVERY BOUNCE CAN SPLIT A BALL",font=font(FA,74),anchor="mm",fill=(255,255,255))
        d.text((W/2,232),"BUT THE CRUSHER KEEPS GROWING",font=F_S,anchor="mm",fill=(255,120,130))
        d.text((W/2,390),str(n),font=F_B,anchor="mm",fill=(255,255,255))
        d.text((W/2,505),"BALLS ALIVE",font=F_C,anchor="mm",fill=(200,190,255))
        tl=max(0,GAME-t) if over is None else max(0,GAME-over)
        d.text((W/2,1600),f"0:{int(math.ceil(tl)):02d}",font=F_N,anchor="mm",fill=(255,255,255,210))
        if over is not None:
            a=min(1,(t-over)/0.3)
            d.rounded_rectangle([120,930,960,1190],40,fill=(10,8,24,int(225*a)))
            if n==0:
                d.text((W/2,1020),"CRUSHED!",font=F_W,anchor="mm",fill=(255,80,90,int(255*a)))
                d.text((W/2,1135),f"they lasted {over:.1f} seconds",font=F_S,anchor="mm",fill=(255,255,255,int(255*a)))
            else:
                d.text((W/2,1020),"SURVIVED!",font=F_W,anchor="mm",fill=(70,230,120,int(255*a)))
                d.text((W/2,1135),f"{n} balls made it",font=F_S,anchor="mm",fill=(255,255,255,int(255*a)))
        wr.write(fr)
    wr.close(); total=frames[-1][4]
    m=Mixer(total); last={"b":-1,"k":-1,"s":-1}; idx=0
    for t,kind,c,v in s.ev:
        if t>total: continue
        if kind=="b":
            if t-last["b"]<0.05: continue
            last["b"]=t; m.put(pluck(NOTES[idx%10],0.35),t,0.3+0.4*(idx%3)/2,0.18); idx+=1
        elif kind=="s":
            if t-last["s"]<0.06: continue
            last["s"]=t; m.put(pluck(NOTES[10+(idx%5)],0.3),t,0.5,0.12)
        else:
            if t-last["k"]<0.03: continue
            last["k"]=t; m.put(pop(700),t,0.5,0.22)
    if s.over is not None:
        if len(s.p)==0: m.put(boom(),s.over,0.5,0.7)
        else: fanfare(m,s.over)
    m.pad(); m.save(out+".a.wav"); mux(out+".v.mp4",out+".a.wav",out); print("DONE",out,s.over,len(s.p),"peak",peak)
