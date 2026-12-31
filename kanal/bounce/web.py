# Every bounce = a new string tied from the wall to the ball. python3 web.py search a b | render seed out
import numpy as np, math, sys
from engine import *
R=440; BR=22; G=1400.0; GAME=44.0; TAIL=3.0; MAXS=120
def simulate(seed,record=False):
    rng=np.random.default_rng(seed)
    p=np.array([CX+rng.uniform(-120,120),CY-150.0]); a=rng.uniform(0,6.28); v=np.array([520*math.cos(a),200.0])
    t=0; ev=[]; anchors=[]; fr=[]; over=None
    for f in range(int((GAME+TAIL+1)*FPS)):
        if over is not None and t>over+TAIL: break
        for _ in range(4):
            dt=1/(FPS*4); t+=dt
            if over is not None: continue
            v[1]+=G*dt; p=p+v*dt; d=p-[CX,CY]; dist=math.hypot(*d)
            if dist>R-BR:
                n=d/dist; vn=v@n
                if vn>0:
                    v=v-2*vn*n; sp=math.hypot(*v)
                    if sp<950: v=v*950/sp
                    v=v+rng.uniform(-25,25,2)
                    anchors.append(([CX,CY]+n*R,t,len(anchors))); ev.append((t,"b",len(anchors)))
                    if len(anchors)>=MAXS: over=t; ev.append((t,"end",len(anchors)))
                p=np.array([CX,CY])+n*(R-BR)
            if t>=GAME and over is None: over=t; ev.append((t,"end",len(anchors)))
        if record: fr.append((p.copy(),len(anchors),t,over))
    return ev,fr,anchors,over
if __name__=="__main__" and sys.argv[1]=="search":
    for seed in range(int(sys.argv[2]),int(sys.argv[3])):
        ev,_,an,over=simulate(seed); print(seed,"strings",len(an),"over",round(over,1),flush=True)
if __name__=="__main__" and sys.argv[1]=="render":
    seed=int(sys.argv[2]); out=sys.argv[3]
    ev,frames,anchors,over=simulate(seed,record=True); BG=make_bg(); wr=Writer(out+".v.mp4")
    import colorsys
    for p,n,t,ov in frames:
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
        ring(d,CX,CY,R+6,[],0,hue(t,0.3))
        for (q,ta,k) in anchors[:n]:
            c=tuple(int(255*x) for x in colorsys.hsv_to_rgb((k*0.037)%1,0.7,1))
            fresh=max(0,1-(t-ta)/0.4)
            d.line([q[0],q[1],p[0],p[1]],fill=c+(150+int(105*fresh),),width=3+int(3*fresh))
            d.ellipse([q[0]-5,q[1]-5,q[0]+5,q[1]+5],fill=c)
        ball(fr,p[0],p[1],(255,255,255),BR)
        d.text((W/2,150),"EVERY BOUNCE = A NEW STRING",font=font(FA,80),anchor="mm",fill=(255,255,255))
        d.text((W/2,232),"HOW MANY CAN IT HOLD?",font=F_S,anchor="mm",fill=(200,190,255))
        d.text((W/2,390),str(n),font=F_B,anchor="mm",fill=(255,255,255))
        d.text((W/2,505),"STRINGS",font=F_C,anchor="mm",fill=(200,190,255))
        if ov is not None and t>=ov:
            a=min(1,(t-ov)/0.3)
            d.rounded_rectangle([140,1560,940,1680],40,fill=(10,8,24,int(225*a)))
            d.text((W/2,1620),f"{n} STRINGS!",font=font(FA,96),anchor="mm",fill=(255,210,60,int(255*a)))
        wr.write(fr)
    wr.close(); total=frames[-1][2]
    m=Mixer(total); MAJ=[261.6,293.7,329.6,392.0,440.0]; last=-1
    for t,kind,k in ev:
        if kind=="b":
            if t-last<0.04: continue
            last=t; f=MAJ[k%5]*(2**((k//5)%3)); m.put(pluck(f,0.45),t,0.3+0.4*((k%3)/2),0.25)
        else: fanfare(m,t)
    m.pad(); m.save(out+".a.wav"); mux(out+".v.mp4",out+".a.wav",out); print("DONE",out,len(anchors),over)
