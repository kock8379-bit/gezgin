import numpy as np, math, subprocess, os, colorsys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; CX,CY=540,1060; FPS=60
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FS="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def font(p,s,v=None):
    f=ImageFont.truetype(p,s)
    if v:
        try: f.set_variation_by_name(v)
        except Exception: pass
    return f
F_T=font(FA,92); F_S=font(FS,40,"Bold"); F_N=font(FA,64); F_W=font(FA,150); F_C=font(FS,34,"Bold"); F_B=font(FA,200)
COL={"RED":(255,64,88),"BLUE":(64,150,255),"GREEN":(70,230,120),"YELLOW":(255,210,60),"PURPLE":(185,100,255),"ORANGE":(255,140,50),"PINK":(255,110,200),"CYAN":(60,225,235),"WHITE":(240,240,255)}
def make_bg(c1=(10,8,24),c2=(32,18,64)):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(xx-CX,yy-CY)/900; e=np.exp(-r*r*2)[:,:,None]
    a=np.array(c1,np.float32)+(np.array(c2,np.float32)-np.array(c1,np.float32))*e
    return Image.fromarray(a.astype(np.uint8))
_spr={}
def sprite(col,rad):
    key=(col,int(rad))
    if key in _spr: return _spr[key]
    rad=max(2,int(rad)); S=rad*4; im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([S/2-rad*1.6,S/2-rad*1.6,S/2+rad*1.6,S/2+rad*1.6],fill=col+(60,))
    im=im.filter(ImageFilter.GaussianBlur(rad*0.5)); d=ImageDraw.Draw(im)
    d.ellipse([S/2-rad,S/2-rad,S/2+rad,S/2+rad],fill=col+(255,))
    d.ellipse([S/2-rad*0.55,S/2-rad*0.7,S/2-rad*0.05,S/2-rad*0.2],fill=(255,255,255,150))
    _spr[key]=im; return im
def ball(fr,x,y,col,rad):
    sp=sprite(col,rad); s=sp.size[0]//2; fr.paste(sp,(int(x)-s,int(y)-s),sp)
def ring(d,cx,cy,R,gaps,gapw,col,w=10,glow=True):
    # gaps: list of center angles (rad); draws arcs between gaps
    gs=sorted([(g%(2*math.pi)) for g in gaps])
    if not gs: segs=[(0,360)]
    else:
        segs=[]
        for i,g in enumerate(gs):
            nxt=gs[(i+1)%len(gs)]+(2*math.pi if i==len(gs)-1 else 0)
            segs.append((math.degrees(g+gapw/2),math.degrees(nxt-gapw/2)))
    for a0,a1 in segs:
        if glow: d.arc([cx-R-12,cy-R-12,cx+R+12,cy+R+12],a0,a1,fill=col+(55,),width=w+14)
        d.arc([cx-R-w/2,cy-R-w/2,cx+R+w/2,cy+R+w/2],a0,a1,fill=col+(255,),width=w)
def burst(d,x,y,age,col,n=10,spread=140,size=7):
    for j in range(n):
        ang=j*2*math.pi/n; rr=20+spread*age; px,py=x+rr*math.cos(ang),y+rr*math.sin(ang); sz=size*(1-age)+1
        d.ellipse([px-sz,py-sz,px+sz,py+sz],fill=col+(int(255*max(0,1-age)),))
def hue(t,s=0.35):
    return tuple(int(255*c) for c in colorsys.hsv_to_rgb((t*0.08)%1,s,1))
class Writer:
    def __init__(s,out):
        s.out=out; os.makedirs(os.path.dirname(out),exist_ok=True)
        s.p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
           "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE)
    def write(s,fr): s.p.stdin.write(fr.tobytes())
    def close(s): s.p.stdin.close(); s.p.wait(); os.replace(s.out+".tmp.mp4",s.out)
# ---------- audio ----------
SR=44100
class Mixer:
    def __init__(s,total): s.N=int((total+1.5)*SR); s.L=np.zeros(s.N); s.R=np.zeros(s.N)
    def put(s,y,t,pan=0.5,g=1.0):
        i=int(t*SR); n=min(len(y),s.N-i)
        if n<=0 or i<0: return
        s.L[i:i+n]+=y[:n]*g*(1-pan); s.R[i:i+n]+=y[:n]*g*pan
    def pad(s,freqs=(130.8,196,261.6),g=0.02):
        t=np.arange(s.N)/SR; y=sum(np.sin(2*np.pi*f*t+i) for i,f in enumerate(freqs))*g*np.minimum(1,t/2)
        s.L+=y; s.R+=y
    def save(s,out):
        x=np.stack([s.L,s.R],1); x/=np.abs(x).max()*1.05
        subprocess.run(["ffmpeg","-v","error","-y","-f","f64le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-14:TP=-1.5","-ar","44100",out],input=x.tobytes(),check=True)
def pluck(f,dur=0.4,bright=1.0):
    t=np.arange(int(dur*SR))/SR
    y=np.sin(2*np.pi*f*t)+0.35*bright*np.sin(2*np.pi*2*f*t)*np.exp(-t*18)+0.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*30)
    return y*np.exp(-t*9)*np.minimum(1,t/0.002)
_rng=np.random.default_rng(5)
def pop(pitch=900):
    t=np.arange(int(0.09*SR))/SR
    return _rng.standard_normal(len(t))*np.exp(-t*60)*0.5+np.sin(2*np.pi*(pitch-5000*t)*t)*np.exp(-t*40)
def boom():
    t=np.arange(int(1.2*SR))/SR
    return np.sin(2*np.pi*(90*np.exp(-t*2))*t)*np.exp(-t*3)+_rng.standard_normal(len(t))*np.exp(-t*6)*0.4
SCALE=[261.6,293.7,329.6,392.0,440.0]
NOTES=[f*m for m in (1,2,4) for f in SCALE]
def fanfare(m,t):
    for j,f in enumerate([523.3,659.3,784,1046.5]):
        y=pluck(f,1.2)+0.4*pluck(f*2,1.2); m.put(y,t+j*0.12,0.5,0.35)
def mux(video,audio,out):
    subprocess.run(["ffmpeg","-v","error","-y","-i",video,"-i",audio,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True)
