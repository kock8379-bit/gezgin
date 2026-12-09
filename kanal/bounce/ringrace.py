import numpy as np, math, sys
from engine import *
RS=[130,190,250,310,370,430]; GAPW=math.radians(36); BR=13; G=1300.0; TAIL=3.0; MAXT=55.0
TEAMS=["RED","BLUE","GREEN","YELLOW"]
class Sim:
    def __init__(s,seed):
        s.rng=np.random.default_rng(seed)
        s.w=[(1 if i%2==0 else -1)*s.rng.uniform(0.7,1.5) for i in range(len(RS))]
        s.ph=[s.rng.uniform(0,6.28) for _ in RS]
        s.p=np.array([[CX+s.rng.uniform(-25,25),CY+s.rng.uniform(-25,25)] for _ in range(4)])
        a=s.rng.uniform(0,6.28,4); s.v=np.stack([600*np.cos(a),600*np.sin(a)],1)
        s.L=[0]*4; s.best=[0]*4; s.t=0; s.ev=[]; s.win=None; s.over=None; s.flash=[]; s.done=[False]*4; s.hist=[]
    def gap(s,k,t): return s.ph[k]+s.w[k]*t
    def ingap(s,k,ang,t):
        return abs((ang-s.gap(k,t)+math.pi)%(2*math.pi)-math.pi)<GAPW/2
    def step(s,dt):
        s.t+=dt; t=s.t
        s.v[:,1]+=G*dt; s.p+=s.v*dt
        for i in range(4):
            if s.done[i]: continue
            d=s.p[i]-[CX,CY]; r=math.hypot(*d); n=d/max(r,1e-6); ang=math.atan2(d[1],d[0]); L=s.L[i]
            if L<len(RS) and r>RS[L]-BR:
                if s.ingap(L,ang,t):
                    s.L[i]+=1; s.ev.append((t,"up",i,s.L[i])); s.flash.append((t,L,i))
                    if s.L[i]>s.best[i]: s.best[i]=s.L[i]
                    if s.L[i]==len(RS):
                        s.done[i]=True
                        if s.win is None: s.win=i; s.over=t
                else:
                    vn=s.v[i]@n
                    if vn>0:
                        s.v[i]-=2*vn*n; sp=math.hypot(*s.v[i])
                        if sp<700: s.v[i]*=700/sp
                        s.ev.append((t,"b",i,L))
                    s.p[i]=[CX,CY]+n*(RS[L]-BR)
            elif L>0 and r<RS[L-1]+BR:
                if s.ingap(L-1,ang,t):
                    s.L[i]-=1; s.ev.append((t,"down",i,s.L[i]))
                else:
                    vn=s.v[i]@n
                    if vn<0:
                        s.v[i]-=2*vn*n; s.ev.append((t,"b",i,L))
                    s.p[i]=[CX,CY]+n*(RS[L-1]+BR)
        for i in range(4):
            for j in range(i+1,4):
                if s.L[i]!=s.L[j] or s.done[i] or s.done[j]: continue
                dx=s.p[i]-s.p[j]; dd=math.hypot(*dx)
                if dd<2*BR:
                    n=dx/max(dd,1e-6); rel=(s.v[i]-s.v[j])@n; ov=2*BR-dd; s.p[i]+=n*ov/2; s.p[j]-=n*ov/2
                    if rel<0: s.v[i]-=rel*n; s.v[j]+=rel*n
        s.flash=[f for f in s.flash if t-f[0]<0.6]
def simulate(seed,record=False):
    s=Sim(seed); fr=[]
    for f in range(int((MAXT+TAIL)*FPS)):
        if s.over is not None and s.t>s.over+TAIL: break
        for _ in range(3): s.step(1/(FPS*3))
        s.hist.append(list(s.L))
        if record: fr.append((s.p.copy(),list(s.L),list(s.done),list(s.flash),s.t,s.over,list(s.best)))
    return s,fr
if __name__=="__main__" and sys.argv[1]=="search":
    for seed in range(int(sys.argv[2]),int(sys.argv[3])):
        s,_=simulate(seed); h=np.array(s.hist); lead=h.max(1)
        leaders=[int(np.argmax(r)) for r in h]; ch=sum(1 for a,b in zip(leaders,leaders[1:]) if a!=b)
        fin=sorted(h[-1],reverse=True)
        print(seed,"win",s.win,"t",round(s.over,1) if s.over else None,"final",list(h[-1]),"leadchanges",ch,flush=True)
if __name__=="__main__" and sys.argv[1]=="render":
    seed=int(sys.argv[2]); out=sys.argv[3]
    s,frames=simulate(seed,record=True); BG=make_bg(); wr=Writer(out+".v.mp4")
    import colorsys
    RC=[tuple(int(255*c) for c in colorsys.hsv_to_rgb(h,0.45,1)) for h in [0.0,0.1,0.2,0.45,0.6,0.8]]
    finish=[]
    for P,Ls,done,fl,t,over,best in frames:
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
        for k,r in enumerate(RS):
            col=RC[k]
            for ft,fk,fi in fl:
                if fk==k: col=tuple(min(255,c+int(120*(1-(t-ft)/0.6))) for c in col)
            ring(d,CX,CY,r,[s.ph[k]+s.w[k]*t],GAPW,col,w=8)
        for i,(x,y) in enumerate(P): ball(fr,x,y,COL[TEAMS[i]],BR)
        for ft,fk,fi in fl:
            age=(t-ft)/0.6; burst(d,*P[fi],age,COL[TEAMS[fi]],n=12,spread=110,size=6)
        d.text((W/2,150),"FIRST TO ESCAPE ALL 6 RINGS",font=font(FA,80),anchor="mm",fill=(255,255,255))
        d.text((W/2,232),"WHICH BALL WINS?",font=F_S,anchor="mm",fill=(200,190,255))
        for i,name in enumerate(TEAMS):
            y=310+i*70; c=COL[name]
            d.text((150,y+25),name,font=F_C,anchor="lm",fill=c)
            for k in range(6):
                x=520+k*72; on=k<Ls[i]
                d.rounded_rectangle([x,y+8,x+56,y+42],10,fill=c+(255,) if on else (255,255,255,30))
            if done[i]:
                if i not in finish: finish.append(i)
                d.text((990,y+25),f"#{finish.index(i)+1}",font=F_C,anchor="rm",fill=(255,255,255))
        d.text((W/2,1600),f"{t:4.1f}s",font=F_N,anchor="mm",fill=(255,255,255,210))
        if over is not None and t>=over:
            a=min(1,(t-over)/0.3); nm=TEAMS[s.win]
            d.rounded_rectangle([140,1690,940,1880],40,fill=(10,8,24,int(225*a)))
            d.text((W/2,1745),"WINNER",font=F_S,anchor="mm",fill=(255,255,255,int(255*a)))
            d.text((W/2,1815),nm,font=font(FA,96),anchor="mm",fill=COL[nm]+(int(255*a),))
        wr.write(fr)
    wr.close(); total=frames[-1][4]
    m=Mixer(total); lastb=-1; idx=0
    for t,kind,i,L in s.ev:
        if t>total: continue
        pan=[0.3,0.7,0.45,0.55][i]
        if kind=="b":
            if t-lastb<0.05: continue
            lastb=t; m.put(pluck(NOTES[min(14,L*2+(idx%3))],0.35),t,pan,0.2); idx+=1
        elif kind=="up":
            for j in range(3): m.put(pluck(NOTES[min(14,L*2+j*2)],0.5),t+j*0.06,pan,0.2)
            m.put(pop(1200),t,pan,0.15)
        else: m.put(pluck(130.8,0.4),t,pan,0.25)
    fanfare(m,s.over); m.pad(); m.save(out+".a.wav"); mux(out+".v.mp4",out+".a.wav",out); print("DONE",out,TEAMS[s.win],s.over)
