import numpy as np, math
W,H=1080,1920; CX,CY=540,1060; R=440; BR=13
G=1500.0; GAP=math.radians(30); OMEGA=1.1
TEAMS=[("RED",(255,64,88)),("BLUE",(64,150,255)),("GREEN",(70,230,120)),("YELLOW",(255,210,60)),("PURPLE",(185,100,255)),("ORANGE",(255,140,50))]
class Sim:
    def __init__(s,seed,dur=44,cap=240):
        s.rng=np.random.default_rng(seed); s.dur=dur; s.cap=cap
        s.p=np.zeros((0,2)); s.v=np.zeros((0,2)); s.team=np.zeros(0,int)
        s.out=[]  # escaped balls: [x,y,vx,vy,team]
        s.score=[0]*len(TEAMS); s.events=[]; s.parts=[]; s.t=0.0; s.hist=[]
        for k in range(len(TEAMS)): s.spawn(k,1)
    def spawn(s,k,n):
        for _ in range(n):
            if len(s.p)>=s.cap: return
            a=s.rng.uniform(0,2*math.pi); sp=s.rng.uniform(450,700)
            s.p=np.vstack([s.p,[CX+s.rng.uniform(-30,30),CY+s.rng.uniform(-30,30)]])
            s.v=np.vstack([s.v,[sp*math.cos(a),sp*math.sin(a)]]); s.team=np.append(s.team,k)
    def gap_angle(s,t): return (OMEGA*t)%(2*math.pi)
    def step(s,dt):
        s.t+=dt; t=s.t
        s.v[:,1]+=G*dt; s.p+=s.v*dt
        d=s.p-[CX,CY]; dist=np.hypot(d[:,0],d[:,1])
        hit=np.nonzero(dist>R-BR)[0]; esc=[]
        ga=s.gap_angle(t)
        for i in hit:
            ang=math.atan2(d[i,1],d[i,0])
            if any(abs((ang-g+math.pi)%(2*math.pi)-math.pi)<GAP/2 for g in (ga,ga+math.pi)): esc.append(i); continue
            n=d[i]/dist[i]; vn=s.v[i]@n
            if vn>0:
                s.v[i]-=2*vn*n
                sp=np.hypot(*s.v[i])
                if sp<650: s.v[i]*=650/sp
                s.events.append((t,"b",int(s.team[i]),min(1,abs(vn)/1400)))
            s.p[i]=[CX,CY]+n*(R-BR)
        # ball-ball
        if len(s.p)>1:
            dx=s.p[:,None,:]-s.p[None,:,:]; dd=np.hypot(dx[...,0],dx[...,1])
            ii,jj=np.nonzero(np.triu(dd<2*BR,1))
            for i,j in zip(ii,jj):
                n=dx[i,j]/max(dd[i,j],1e-6); rel=(s.v[i]-s.v[j])@n
                ov=2*BR-dd[i,j]; s.p[i]+=n*ov/2; s.p[j]-=n*ov/2
                if rel<0: s.v[i]-=rel*n; s.v[j]+=rel*n
        if esc:
            esc=sorted(set(esc),reverse=True)
            for i in esc:
                k=int(s.team[i]); s.score[k]+=1
                s.out.append([*s.p[i],*s.v[i],k]); s.events.append((t,"e",k,1.0))
                s.parts.append([*s.p[i],t,k])
            keep=np.ones(len(s.p),bool); keep[esc]=False
            s.p=s.p[keep]; s.v=s.v[keep]; s.team=s.team[keep]
            for i in esc: pass
            for k in [e[4] for e in s.out[-len(esc):]]: s.spawn(int(k),2)
        for o in s.out: o[3]+=G*dt; o[0]+=o[2]*dt; o[1]+=o[3]*dt
        s.out=[o for o in s.out if -60<o[0]<W+60 and o[1]<H+60]
        s.parts=[p for p in s.parts if t-p[2]<0.6]
def run(seed,fps=60,sub=2,dur=44,record=False):
    s=Sim(seed,dur); frames=[]
    for f in range(int(dur*fps)):
        for _ in range(sub): s.step(1/(fps*sub))
        s.hist.append(list(s.score))
        if record: frames.append((s.p.copy(),s.team.copy(),[o[:] for o in s.out],[p[:] for p in s.parts],list(s.score),s.gap_angle(s.t),s.t))
    return s,frames
if __name__=="__main__":
    import sys
    for seed in range(int(sys.argv[1]),int(sys.argv[2])):
        s,_=run(seed,fps=30,sub=4)
        h=np.array(s.hist); leader=h.argmax(1); changes=int((np.diff(leader)!=0).sum())
        fin=sorted(s.score,reverse=True)
        print(seed,s.score,"lead changes",changes,"margin",fin[0]-fin[1],"balls",len(s.p))
