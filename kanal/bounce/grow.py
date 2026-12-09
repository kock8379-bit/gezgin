import numpy as np, math, sys, colorsys
from engine import *
R=440; G=1500.0; TAIL=3.0
def simulate(seed,growth,record=False):
    rng=np.random.default_rng(seed); r=18.0; p=np.array([CX+rng.uniform(-80,80),CY-200.0]); a=rng.uniform(0,6.28); v=np.array([500*math.cos(a),300.0])
    t=0; ev=[]; over=None; fr=[]; trail=[]; bounces=0
    for f in range(int(80*FPS)):
        if over is not None and t>over+TAIL: break
        for _ in range(4):
            dt=1/(FPS*4); t+=dt
            if over is None:
                v[1]+=G*dt; p=p+v*dt
                d=p-[CX,CY]; dist=math.hypot(*d)
                if dist>R-r:
                    n=d/dist; vn=v@n
                    if vn>0:
                        v=v-2*vn*n; sp=math.hypot(*v)
                        if sp<900: v=v*900/sp
                        r=min(R-6,r+growth); bounces+=1; ev.append((t,"b",bounces,r))
                        if r>=R-6: over=t; ev.append((t,"end",bounces,r))
                    p=np.array([CX,CY])+n*(R-r)
        trail.append((p.copy(),r)); trail=trail[-14:]
        if record: fr.append((p.copy(),r,list(trail),t,over,bounces))
    return ev,fr,over,bounces
if __name__=="__main__" and sys.argv[1]=="search":
    for g in [2.5,3.0,3.5]:
        for seed in range(3):
            ev,_,over,b=simulate(seed,g); print(g,seed,"over",round(over,1) if over else None,"bounces",b)
if __name__=="__main__" and sys.argv[1]=="render":
    seed=int(sys.argv[2]); g=float(sys.argv[3]); out=sys.argv[4]
    ev,frames,over,nb=simulate(seed,g,record=True); BG=make_bg(); wr=Writer(out+".v.mp4")
    rng=np.random.default_rng(1); conf=[(rng.uniform(0,6.28),rng.uniform(300,1300),rng.choice(list(COL.keys())[:8]),rng.uniform(8,20)) for _ in range(140)]
    for p,r,trail,t,ov,b in frames:
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
        frac=(r-18)/(R-6-18); colr=tuple(int(255*c) for c in colorsys.hsv_to_rgb(0.6-0.6*frac,0.75,1))
        ring(d,CX,CY,R+6,[],0,hue(t,0.25))
        if ov is None or t<ov:
            for k,(tp,tr) in enumerate(trail[:-1]):
                al=int(70*(k+1)/len(trail)); d.ellipse([tp[0]-tr,tp[1]-tr,tp[0]+tr,tp[1]+tr],outline=colr+(al,),width=3)
            d.ellipse([p[0]-r*1.08,p[1]-r*1.08,p[0]+r*1.08,p[1]+r*1.08],fill=colr+(60,))
            d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=colr)
            d.ellipse([p[0]-r*0.55,p[1]-r*0.7,p[0]-r*0.05,p[1]-r*0.2],fill=(255,255,255,110))
        else:
            age=t-ov
            for a,sp,c,sz in conf:
                x=CX+math.cos(a)*sp*age; y=CY+math.sin(a)*sp*age+700*age*age
                d.ellipse([x-sz,y-sz,x+sz,y+sz],fill=COL[c]+(int(255*max(0,1-age/2.5)),))
            ar=min(1,age/0.3); d.text((W/2,1060),"POP!",font=font(FA,260),anchor="mm",fill=(255,255,255,int(255*ar)))
        d.text((W/2,150),"EVERY BOUNCE = BIGGER BALL",font=font(FA,84),anchor="mm",fill=(255,255,255))
        d.text((W/2,232),"WAIT FOR IT...",font=F_S,anchor="mm",fill=(200,190,255))
        d.text((W/2,390),f"{int(round(frac*100))}%",font=F_B,anchor="mm",fill=colr)
        d.text((W/2,505),f"{b} BOUNCES",font=F_C,anchor="mm",fill=(200,190,255))
        wr.write(fr)
    wr.close(); total=frames[-1][3]
    m=Mixer(total)
    MAJ=[261.6,293.7,329.6,349.2,392.0,440.0,493.9]
    for t,kind,b,r in ev:
        if kind=="b":
            k=int((b-1)*21/max(1,nb)); f=MAJ[k%7]*(2**(k//7))
            m.put(pluck(f,0.5),t,0.5,0.28)
        else:
            m.put(boom(),t,0.5,0.8); m.put(pop(1500),t,0.5,0.4); fanfare(m,t+0.2)
    m.pad(); m.save(out+".a.wav"); mux(out+".v.mp4",out+".a.wav",out); print("DONE",out,over,nb)
