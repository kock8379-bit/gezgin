# Animasyonlu kanal Short'u: python3 render_anim.py plan.json out.mp4
# plan: {"audio","dur","brand","accent":[r,g,b],"scenes":[{"img","t0","text","chip"?}],"hook":"..."}
import json, sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
G="/usr/share/fonts/truetype/google-fonts/ofl/"
def font(p,s,v=None):
    f=ImageFont.truetype(p,s)
    if v:
        try: f.set_variation_by_name(v)
        except Exception: pass
    return f
ANTON=G+"anton/Anton-Regular.ttf"; SANS=G+"montserrat/Montserrat[wght].ttf"
plan=json.load(open(sys.argv[1])); out=sys.argv[2]
AC=tuple(plan.get("accent",[232,180,80]))
FT=font(SANS,58,"ExtraBold"); FH=font(ANTON,118); FB=font(SANS,30,"Bold"); FC=font(SANS,38,"Bold")
imgs={}
def load(p):
    if p not in imgs:
        im=Image.open(p).convert("RGB"); r=max(W*1.12/im.width,H*1.12/im.height)
        imgs[p]=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
    return imgs[p]
def kb(p,u,k):
    im=load(p); z=1.0+0.08*u if k%2==0 else 1.08-0.08*u
    cw,ch=min(im.width,int(W/z)),min(im.height,int(H/z))
    dx=(im.width-cw)*(0.5+0.25*math.sin(k*1.7)*(u-0.5)); dy=(im.height-ch)*(0.5+0.2*math.cos(k*1.3)*(u-0.5))
    return im.crop((int(dx),int(dy),int(dx)+cw,int(dy)+ch)).resize((W,H),Image.BILINEAR)
def wrap(d,t,f,mw):
    ls=[];cur=""
    for w in t.split():
        s=(cur+" "+w).strip()
        if d.textlength(s,font=f)<=mw: cur=s
        else: ls.append(cur); cur=w
    if cur: ls.append(cur)
    return ls
# alt kısım için sabit karartma
grad=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
a=np.clip((yy-1150)/520,0,1)**1.3*200; grad[...,3]=a[:,None].astype(np.uint8)
GRAD=Image.fromarray(grad,"RGBA")
top=np.zeros((H,W,4),np.uint8); top[...,3]=(np.clip(1-yy/260,0,1)*120)[:,None].astype(np.uint8); TOP=Image.fromarray(top,"RGBA")
def overlay(fr,s,ta,t):
    base=fr.convert("RGBA"); base.alpha_composite(GRAD); base.alpha_composite(TOP)
    lay=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(lay)
    d.text((70,90),plan["brand"],font=FB,fill=AC+(235,)); d.line((70,132,70+d.textlength(plan["brand"],font=FB),132),fill=AC+(180,),width=3)
    if s.get("hook"):
        ls=wrap(d,s["hook"].upper(),FH,W-140); y=1180-len(ls)*130
        for i,l in enumerate(ls):
            sc=min(1,ta*1.6); d.text((W/2,y+i*130),l,font=FH,anchor="mm",fill=(AC if i==len(ls)-1 else (255,255,255))+(int(255*sc),),stroke_width=5,stroke_fill=(0,0,0,int(200*sc)))
    if s.get("text"):
        ls=wrap(d,s["text"],FT,W-150); y=1480
        for l in ls:
            d.text((W/2,y),l,font=FT,anchor="mm",fill=(255,255,255,int(255*ta)),stroke_width=4,stroke_fill=(0,0,0,int(190*ta))); y+=74
    if s.get("chip"):
        c=s["chip"]; tw=d.textlength(c,font=FC); x0=70; y0=200
        d.rounded_rectangle([x0,y0,x0+tw+70,y0+66],33,fill=(0,0,0,int(150*ta)),outline=AC+(int(255*ta),),width=3)
        d.ellipse([x0+22,y0+24,x0+40,y0+42],fill=AC+(int(255*ta),))
        d.text((x0+52,y0+33),c,font=FC,anchor="lm",fill=(255,255,255,int(255*ta)))
    base.alpha_composite(lay); return base.convert("RGB")
sc=plan["scenes"]; dur=plan["dur"]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",plan["audio"],
 "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
XF=0.3
for fi in range(int(dur*FPS)):
    t=fi/FPS; k=max([i for i,s in enumerate(sc) if s["t0"]<=t+1e-6] or [0]); s=sc[k]
    end=sc[k+1]["t0"] if k+1<len(sc) else dur
    fr=kb(s["img"],min(1,max(0,(t-s["t0"])/max(.1,end-s["t0"]))),k)
    if k>0 and t-s["t0"]<XF: fr=Image.blend(kb(sc[k-1]["img"],1.0,k-1),fr,(t-s["t0"])/XF)
    fr=overlay(fr,s,min(1,(t-s["t0"])/0.25),t)
    p.stdin.write(np.asarray(fr,dtype=np.uint8).tobytes())
p.stdin.close(); p.wait(); print("DONE",out)
