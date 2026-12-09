import numpy as np, math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sim6 import *
FPS=60; SEED=int(sys.argv[1]); GAME=44.0; TAIL=2.5
FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
FS="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def font(p,s,v=None):
    f=ImageFont.truetype(p,s)
    if v:
        try: f.set_variation_by_name(v)
        except Exception: pass
    return f
F_T=font(FA,92); F_S=font(FS,40,"Bold"); F_N=font(FA,60); F_W=font(FA,150); F_C=font(FS,34,"Bold")
s,frames=run(SEED,fps=FPS,sub=2,dur=GAME+TAIL,record=True)
final=frames[int(GAME*FPS)-1][4]; win=int(np.argmax(final))
# background
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.hypot(xx-CX,yy-CY)/900
bg=np.stack([10+22*np.exp(-r*r*2),8+10*np.exp(-r*r*2),24+40*np.exp(-r*r*2)],2).astype(np.uint8)
BG=Image.fromarray(bg)
# ball sprites
def sprite(col,rad):
    S=rad*4; im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([S/2-rad*1.6,S/2-rad*1.6,S/2+rad*1.6,S/2+rad*1.6],fill=col+(60,))
    im=im.filter(ImageFilter.GaussianBlur(rad*0.5)); d=ImageDraw.Draw(im)
    d.ellipse([S/2-rad,S/2-rad,S/2+rad,S/2+rad],fill=col+(255,))
    d.ellipse([S/2-rad*0.55,S/2-rad*0.7,S/2-rad*0.05,S/2-rad*0.2],fill=(255,255,255,150))
    return im
SP=[sprite(c,BR) for _,c in TEAMS]
os.makedirs("out",exist_ok=True); out=f"out/colorwar6_{SEED}.mp4"
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
   "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE)
for fi,(P,T,O,PA,score,ga,t) in enumerate(frames):
    done=t>=GAME; sc=final if done else score
    fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    # ring with gap (hue cycles)
    hue=(t*0.08)%1
    import colorsys
    rc=tuple(int(255*c) for c in colorsys.hsv_to_rgb(hue,0.35,1))
    a0=math.degrees(ga+GAP/2); a1=math.degrees(ga-GAP/2)+360
    box=[CX-R-6,CY-R-6,CX+R+6,CY+R+6]
    for off in (0,180):
        b0=math.degrees(ga+GAP/2)+off; b1=math.degrees(ga-GAP/2)+off+180
        d.arc([box[0]-6,box[1]-6,box[2]+6,box[3]+6],b0,b1,fill=rc+(60,),width=22)
        d.arc(box,b0,b1,fill=rc+(255,),width=10)
    for (x,y),k in zip(P,T): fr.paste(SP[k],(int(x)-BR*2,int(y)-BR*2),SP[k])
    for x,y,vx,vy,k in O: fr.paste(SP[int(k)],(int(x)-BR*2,int(y)-BR*2),SP[int(k)])
    for x,y,t0,k in PA:
        age=(t-t0)/0.6; col=TEAMS[int(k)][1]
        for j in range(10):
            ang=j*math.pi/5; rr=20+140*age
            px,py=x+rr*math.cos(ang),y+rr*math.sin(ang); sz=7*(1-age)+1
            d.ellipse([px-sz,py-sz,px+sz,py+sz],fill=col+(int(255*(1-age)),))
    # HUD
    d.text((W/2,130),"6 COLORS · 2 EXITS",font=F_T,anchor="mm",fill=(255,255,255))
    d.text((W/2,215),"EVERY ESCAPE = +2 BALLS · WHO WINS?",font=F_S,anchor="mm",fill=(200,190,255))
    mx=max(max(sc),1)
    for k,(name,col) in enumerate(TEAMS):
        y=275+k*54; d.rounded_rectangle([90,y,990,y+44],15,fill=(255,255,255,28))
        wbar=int(780*sc[k]/mx)
        if wbar>8: d.rounded_rectangle([90,y,90+wbar+40,y+44],15,fill=col+(230,))
        d.ellipse([104,y+8,132,y+36],fill=(255,255,255))
        d.text((146,y+22),name,font=F_C,anchor="lm",fill=(255,255,255))
        d.text((975,y+22),str(sc[k]),font=F_C,anchor="rm",fill=(255,255,255))
    tl=max(0,GAME-t); d.text((W/2,1600),f"0:{int(math.ceil(tl)):02d}",font=F_N,anchor="mm",fill=(255,255,255,200))
    if done:
        a=min(1,(t-GAME)/0.3); name,col=TEAMS[win]
        d.rounded_rectangle([140,930,940,1190],40,fill=(10,8,24,int(220*a)))
        d.text((W/2,1000),"WINNER",font=F_S,anchor="mm",fill=(255,255,255,int(255*a)))
        d.text((W/2,1095),name,font=F_W,anchor="mm",fill=col+(int(255*a),))
    p.stdin.write(fr.tobytes())
    if fi%600==0: print("frame",fi,flush=True)
p.stdin.close(); p.wait(); os.replace(out+".tmp.mp4",out)
import json; json.dump({"events":s.events,"game":GAME,"total":GAME+TAIL,"win":win},open(f"out/ev6_{SEED}.json","w"))
print("DONE",out,final,TEAMS[win][0])
