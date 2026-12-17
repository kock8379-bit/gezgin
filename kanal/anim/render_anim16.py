# Animasyonlu UZUN video (16:9): python3 render_anim16.py plan.json out.mp4
# plan: {"audio","dur","brand","accent":[r,g,b],"maskot"?,"scenes":[{"img","t0","text","speech"?:[a,b],"chip"?,"hook"?,"bolum"?:"Başlık"}]}
# 9:16 kareler bulanık arka plan üstüne ortalanır; "bolum" olan sahnenin ilk 2.6 sn'sinde bölüm kartı çıkar.
import json, sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,30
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
def TRU(x): return x.replace("i","İ").replace("ı","I").upper()  # Türkçe büyük harf
FK=font(SANS,54,"Black"); FT=font(SANS,46,"ExtraBold"); FH=font(ANTON,120); FB=font(SANS,28,"Bold"); FC=font(SANS,32,"Bold"); FBT=font(ANTON,96); FBN=font(SANS,34,"Bold")
imgs={}
MASK=None
if plan.get('maskot'):
    src=Image.open(plan['maskot']).convert('RGB'); sz=min(src.size); src=src.crop(((src.width-sz)//2,int(src.height*0.18),(src.width-sz)//2+sz,int(src.height*0.18)+sz)).resize((170,170),Image.LANCZOS)
    MASK=Image.new('RGBA',(180,180),(0,0,0,0)); mk=Image.new('L',(170,170),0); ImageDraw.Draw(mk).ellipse((0,0,169,169),fill=255)
    ImageDraw.Draw(MASK).ellipse((0,0,179,179),fill=AC+(255,)); MASK.paste(src,(5,5),mk)
def load(p):
    if p not in imgs:
        im=Image.open(p).convert("RGB")
        if im.width/im.height<1.3:   # dikey kare: bulanık arka plan + ortada kare
            r=max(W*1.12/im.width,H*1.12/im.height); bg=im.resize((int(im.width*r),int(im.height*r)),Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
            bg=Image.eval(bg,lambda v:int(v*0.55))
            fh=int(H*1.12*0.98); fw=int(im.width*fh/im.height); fg=im.resize((fw,fh),Image.LANCZOS)
            bg.paste(fg,((bg.width-fw)//2,(bg.height-fh)//2)); imgs[p]=bg
        else:
            r=max(W*1.12/im.width,H*1.12/im.height); imgs[p]=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
    return imgs[p]
def kb(p,u,k):
    im=load(p); z=1.0+0.07*u if k%2==0 else 1.07-0.07*u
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
grad=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
grad[...,3]=(np.clip((yy-640)/440,0,1)**1.3*200)[:,None].astype(np.uint8); GRAD=Image.fromarray(grad,"RGBA")
top=np.zeros((H,W,4),np.uint8); top[...,3]=(np.clip(1-yy/160,0,1)*120)[:,None].astype(np.uint8); TOP=Image.fromarray(top,"RGBA")
def overlay(fr,s,ta,t,k):
    base=fr.convert("RGBA"); base.alpha_composite(GRAD); base.alpha_composite(TOP)
    lay=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(lay)
    d.text((60,50),plan["brand"],font=FB,fill=AC+(235,)); d.line((60,90,60+d.textlength(plan["brand"],font=FB),90),fill=AC+(180,),width=3)
    bt=s.get("bolum"); showb=bt and t-s["t0"]<2.6
    if showb:
        a=min(1,(t-s["t0"])/0.3,max(0,(2.6-(t-s["t0"]))/0.3))
        d.rectangle([0,0,W,H],fill=(0,0,0,int(120*a)))
        if bt.get("no"): d.text((W/2,H/2-95),bt["no"],font=FBN,anchor="mm",fill=AC+(int(255*a),))
        ls=wrap(d,TRU(bt["ad"]),FBT,W-300)
        for i,l in enumerate(ls): d.text((W/2,H/2+i*110-(len(ls)-1)*55+10),l,font=FBT,anchor="mm",fill=(255,255,255,int(255*a)),stroke_width=4,stroke_fill=(0,0,0,int(200*a)))
    if s.get("hook") and not showb:
        ls=wrap(d,TRU(s["hook"]),FH,W-240); y=H/2-len(ls)*65
        for i,l in enumerate(ls):
            sc=min(1,ta*1.6); d.text((W/2,y+i*130),l,font=FH,anchor="mm",fill=(AC if i==len(ls)-1 else (255,255,255))+(int(255*sc),),stroke_width=5,stroke_fill=(0,0,0,int(200*sc)))
    if s.get("text") and s.get("speech"):
        ws=s["text"].split(); a0,a1=s["speech"]; L=sum(len(w)+1 for w in ws); acc=0; tm=[]
        for w in ws:
            st=a0+(a1-a0)*acc/L; acc+=len(w)+1; tm.append((st,a0+(a1-a0)*acc/L))
        ch=[]; i=0
        while i<len(ws):
            n=6 if len(ws)-i!=7 else 4
            ch.append(list(range(i,min(len(ws),i+n)))); i+=n
        cur=max([j for j,(st,en) in enumerate(tm) if st<=t] or [0])
        if t>a1+0.4: cur=len(ws)-1
        grp=[g for g in ch if cur in g][0]
        tw=sum(d.textlength(ws[j]+" ",font=FK) for j in grp)-d.textlength(" ",font=FK)
        lines=[grp] if tw<=W-240 else [grp[:len(grp)//2+len(grp)%2],grp[len(grp)//2+len(grp)%2:]]
        y=940-(len(lines)-1)*72
        for ln in lines:
            lw=sum(d.textlength(ws[j]+" ",font=FK) for j in ln)-d.textlength(" ",font=FK); x=(W-lw)/2
            for j in ln:
                col=AC if j==cur else (255,255,255)
                d.text((x,y),ws[j],font=FK,anchor="lm",fill=col+(255,),stroke_width=5,stroke_fill=(0,0,0,220))
                x+=d.textlength(ws[j]+" ",font=FK)
            y+=72
    if s.get("chip") and not showb:
        c=s["chip"]; tw=d.textlength(c,font=FC); x0=60; y0=120
        d.rounded_rectangle([x0,y0,x0+tw+70,y0+60],30,fill=(0,0,0,int(150*ta)),outline=AC+(int(255*ta),),width=3)
        d.ellipse([x0+22,y0+21,x0+40,y0+39],fill=AC+(int(255*ta),))
        d.text((x0+52,y0+30),c,font=FC,anchor="lm",fill=(255,255,255,int(255*ta)))
    base.alpha_composite(lay)
    if MASK is not None and (t<2.0 or t>plan["dur"]-4.0):
        a=min(1,(2.0-t)/0.3) if t<2.0 else min(1,(t-(plan["dur"]-4.0))/0.3)
        mm=MASK.copy(); mm.putalpha(Image.eval(MASK.getchannel('A'),lambda v:int(v*max(0,a)))); base.alpha_composite(mm,(W-MASK.width-50,40))
    return base.convert("RGB")
sc=plan["scenes"]; dur=plan["dur"]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",plan["audio"],
 "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
XF=0.4
for fi in range(int(dur*FPS)):
    t=fi/FPS; k=max([i for i,s in enumerate(sc) if s["t0"]<=t+1e-6] or [0]); s=sc[k]
    end=sc[k+1]["t0"] if k+1<len(sc) else dur
    fr=kb(s["img"],min(1,max(0,(t-s["t0"])/max(.1,end-s["t0"]))),k)
    if k>0 and t-s["t0"]<XF: fr=Image.blend(kb(sc[k-1]["img"],1.0,k-1),fr,(t-s["t0"])/XF)
    fr=overlay(fr,s,min(1,(t-s["t0"])/0.25),t,k)
    p.stdin.write(np.asarray(fr,dtype=np.uint8).tobytes())
p.stdin.close(); p.wait(); print("DONE",out)
