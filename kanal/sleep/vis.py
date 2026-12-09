import numpy as np, sys, subprocess, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H,FPS=1920,1080,24
def enc(out,frames_iter,n):
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-c:v","libx264","-preset","veryfast","-crf","30","-tune","stillimage","-g","240","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE)
    for i,f in enumerate(frames_iter):
        p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait()==0
    import os; os.replace(out+".tmp.mp4",out)

def library_bg():
    random.seed(5)
    im=Image.new("RGB",(W,H),(10,12,18)); d=ImageDraw.Draw(im)
    # outside night: deep blue with blurred distant lights
    out=Image.new("RGB",(W,H),(14,20,34)); od=ImageDraw.Draw(out)
    for y in range(H): od.line([(0,y),(W,y)],fill=(int(12+10*y/H),int(18+12*y/H),int(34+14*y/H)))
    for _ in range(40):
        x=random.randint(500,1420); y=random.randint(520,820); r=random.randint(6,18)
        od.ellipse([x-r,y-r,x+r,y+r],fill=random.choice([(200,150,80),(160,170,200),(220,180,110)]))
    # tree silhouettes
    for _ in range(9):
        x=random.randint(480,1440); h=random.randint(250,420)
        od.ellipse([x-120,820-h,x+120,860],fill=(8,12,18))
    out=out.filter(ImageFilter.GaussianBlur(22))
    win=(520,140,1400,960)
    im.paste(out.crop(win),win[:2])
    # window frame and mullions (dark wood)
    wood=(38,24,16)
    d.rectangle([win[0]-40,win[1]-40,win[2]+40,win[3]+40],outline=wood,width=40)
    d.rectangle([(win[0]+win[2])//2-10,win[1],(win[0]+win[2])//2+10,win[3]],fill=wood)
    d.rectangle([win[0],(win[1]+win[3])//2-10,win[2],(win[1]+win[3])//2+10],fill=wood)
    # bookshelves both sides
    for x0,x1 in [(0,440),(1480,W)]:
        d.rectangle([x0,0,x1,H],fill=(26,17,12))
        for sy in range(60,H,170):
            d.rectangle([x0,sy+140,x1,sy+156],fill=(44,28,18))
            x=x0+12
            while x<x1-20:
                bw=random.randint(16,34); bh=random.randint(95,135)
                c=random.choice([(70,30,26),(40,52,44),(78,60,34),(36,40,62),(60,44,30),(86,70,50)])
                d.rectangle([x,sy+140-bh,x+bw,sy+140],fill=c); x+=bw+random.randint(1,4)
    # window sill
    d.rectangle([win[0]-80,win[3]+40,win[2]+80,win[3]+80],fill=(48,30,20))
    # warm lamp glow lower left
    glow=Image.new("RGB",(W,H),(0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([-300,500,700,1400],fill=(120,70,25)); glow=glow.filter(ImageFilter.GaussianBlur(180))
    im=Image.fromarray(np.clip(np.asarray(im,dtype=np.int16)+np.asarray(glow,dtype=np.int16),0,255).astype(np.uint8))
    # vignette
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.55*(((xx-W/2)/(W/1.4))**2+((yy-H/2)/(H/1.2))**2)
    a=np.asarray(im,dtype=np.float32)*np.clip(v,0.35,1)[:,:,None]
    return Image.fromarray(a.astype(np.uint8)),win

def rain_frames(L=20):
    bg,win=library_bg(); rnd=np.random.default_rng(9); n=L*FPS
    x0,y0,x1,y1=win
    # static droplets on glass
    glass=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glass)
    for _ in range(900):
        x=rnd.uniform(x0,x1); y=rnd.uniform(y0,y1); r=rnd.uniform(1.5,5)
        gd.ellipse([x-r,y-r,x+r,y+r],fill=(170,180,200,int(rnd.uniform(40,110))))
        gd.ellipse([x-r*0.4,y-r*0.6,x,y-r*0.1],fill=(230,235,245,120))
    base=bg.copy(); base.paste(glass,(0,0),glass)
    # sliding drops: each completes integer number of passes in L seconds
    sl=[(rnd.uniform(x0+10,x1-10),rnd.uniform(0,1),int(rnd.integers(1,3)),rnd.uniform(2.5,4.5)) for _ in range(28)]
    st=[(rnd.uniform(x0,x1),rnd.uniform(0,1),int(rnd.integers(6,12)),rnd.uniform(40,90)) for _ in range(70)]
    for i in range(n):
        f=i/n; fr=base.copy(); d=ImageDraw.Draw(fr,"RGBA")
        for x,ph,k,ln in st:  # fast rain streaks outside glass
            y=y0+((ph+f*k)%1)*(y1-y0+ln)-ln
            d.line([(x,max(y0,y)),(x-6,min(y1,y+ln))],fill=(180,190,210,55),width=1)
        for x,ph,k,r in sl:
            y=y0+((ph+f*k)%1)*(y1-y0)
            d.line([(x,y0+((ph)%1)*0),(x,y)],fill=(0,0,0,0))
            d.line([(x,max(y0,y-120)),(x,y)],fill=(190,200,220,45),width=int(r*0.8))
            d.ellipse([x-r,y-r,x+r,y+r*1.2],fill=(200,210,230,140))
            d.ellipse([x-r*0.4,y-r*0.6,x,y-r*0.1],fill=(255,255,255,170))
        yield np.asarray(fr.convert("RGB"))

def brown_frames(L=20):
    n=L*FPS; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)
    for i in range(n):
        b=0.5+0.5*math.sin(2*math.pi*i/n)
        g=np.exp(-(r/(0.28+0.04*b))**2)*(0.55+0.25*b)
        img=np.stack([14+60*g,9+34*g,6+16*g],2)
        yield img.astype(np.uint8)

def sky_frames(L=30,title=None):
    sys.path.insert(0,"/home/claude/kanal3"); import importlib
    random.seed(4); rnd=np.random.default_rng(4); n=L*FPS
    bg=Image.new("RGB",(W,H)); d=ImageDraw.Draw(bg)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(20+50*t),int(26+34*t),int(70+70*t)))
    import art  # reuses moon() from channel art
    art.moon(bg,1380,380,170)
    stars=[(rnd.uniform(0,W),rnd.uniform(0,H*0.75),rnd.uniform(2,9),rnd.uniform(0,6.28),int(rnd.integers(1,4))) for _ in range(160)]
    # clouds strip, seamless horizontally
    cw=W; cl=Image.new("RGBA",(cw,320),(0,0,0,0)); cd=ImageDraw.Draw(cl)
    x=0
    while x<cw:
        rr=random.randint(60,120); cd.ellipse([x,120-rr*0.5,x+rr*2.2,120+rr*1.3],fill=(150,130,205,255)); x+=int(rr*1.4)
    cd.rectangle([0,170,cw,320],fill=(150,130,205,255))
    cl2=Image.new("RGBA",(cw*2,320)); cl2.paste(cl,(0,0)); cl2.paste(cl,(cw,0))
    for i in range(n):
        f=i/n; fr=bg.copy(); L2=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(L2)
        for x,y,s,ph,k in stars:
            a=int(120+120*(0.5+0.5*math.sin(2*math.pi*k*f+ph)))
            if s>6:
                pts=[(x+(s if j%2==0 else s*0.45)*math.cos(-math.pi/2+j*math.pi/5),y+(s if j%2==0 else s*0.45)*math.sin(-math.pi/2+j*math.pi/5)) for j in range(10)]
                sd.polygon(pts,fill=(255,236,170,a))
            else: sd.ellipse([x-s/3,y-s/3,x+s/3,y+s/3],fill=(255,255,240,a))
        fr.paste(L2,(0,0),L2)
        off=int(f*cw); strip=cl2.crop((off,0,off+W,320))
        fr.paste(strip,(0,H-300),strip)
        yield np.asarray(fr)

if __name__=="__main__":
    kind,out=sys.argv[1],sys.argv[2]
    if kind=="rain": enc(out,rain_frames(),20*FPS)
    elif kind=="brown": enc(out,brown_frames(),20*FPS)
    else: enc(out,sky_frames(),30*FPS)
