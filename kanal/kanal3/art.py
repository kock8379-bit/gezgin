from PIL import Image, ImageDraw, ImageFilter, ImageFont
import random, math
random.seed(7)
F="/usr/share/fonts/truetype/google-fonts/"
def bg(w,h):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    top=(28,36,92); bot=(92,70,150)
    for y in range(h):
        t=y/h; d.line([(0,y),(w,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3)))
    return im
def stars(im,n,smin,smax,area=None):
    w,h=im.size; L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    for _ in range(n):
        x=random.randint(0,w); y=random.randint(0,h)
        if area and not area(x,y): continue
        r=random.uniform(smin,smax); a=random.randint(140,255)
        if r>smax*0.7:
            pts=[]
            for k in range(10):
                ang=-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.45
                pts.append((x+rr*math.cos(ang),y+rr*math.sin(ang)))
            d.polygon(pts,fill=(255,236,170,a))
        else: d.ellipse([x-r/3,y-r/3,x+r/3,y+r/3],fill=(255,255,240,a))
    g=L.filter(ImageFilter.GaussianBlur(3)); im.paste(g,(0,0),g); im.paste(L,(0,0),L)
def moon(im,cx,cy,R):
    glow=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(glow)
    d.ellipse([cx-R*1.8,cy-R*1.8,cx+R*1.8,cy+R*1.8],fill=(255,230,160,70))
    glow=glow.filter(ImageFilter.GaussianBlur(R*0.5)); im.paste(glow,(0,0),glow)
    m=Image.new("L",im.size,0); dm=ImageDraw.Draw(m)
    dm.ellipse([cx-R,cy-R,cx+R,cy+R],fill=255)
    dm.ellipse([cx-R*0.55,cy-R*1.15,cx+R*1.45,cy+R*0.85],fill=0)
    im.paste((255,226,140),(0,0),m.filter(ImageFilter.GaussianBlur(1.5)))
    # sleepy face
    d=ImageDraw.Draw(im); ex,ey=cx-R*0.62,cy+R*0.05
    d.arc([ex-R*0.14,ey-R*0.1,ex+R*0.14,ey+R*0.1],10,170,fill=(120,90,60),width=max(3,int(R*0.04)))
    d.ellipse([ex-R*0.05,ey+R*0.22,ex+R*0.17,ey+R*0.36],fill=(255,170,150))
def clouds(im,y,h,color=(150,130,200)):
    L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L); w=im.size[0]
    x=-100
    while x<w+200:
        r=random.randint(int(h*0.5),int(h)); d.ellipse([x,y-r*0.6,x+r*2,y+r*1.4],fill=color+(255,)); x+=int(r*1.3)
    d.rectangle([0,y+h*0.3,w,im.size[1]],fill=color+(255,))
    im.paste(L,(0,0),L)
# profile
p=bg(800,800); stars(p,70,6,22); clouds(p,650,110,(120,100,180)); clouds(p,700,90,(160,140,210))
moon(p,430,360,210); p.save("Little Moon Lullabies profil 800x800.png")
# banner (safe area 1546x423 centred)
b=bg(2560,1440); stars(b,420,6,26,area=lambda x,y: not (1150<x<2000 and 560<y<920)); clouds(b,1150,140,(110,92,170)); clouds(b,1230,110,(150,130,205))
moon(b,1010,720,150)
d=ImageDraw.Draw(b)
f1=ImageFont.truetype(F+"Poppins-Bold.ttf",120); f2=ImageFont.truetype(F+"Poppins-Medium.ttf",50) if __import__('os').path.exists(F+"Poppins-Medium.ttf") else ImageFont.truetype(F+"Poppins-Bold.ttf",50)
d.text((1200,640),"Little Moon",font=f1,fill=(255,240,200),anchor="lm")
d.text((1200,770),"Lullabies",font=f1,fill=(255,240,200),anchor="lm")
d.text((1205,870),"gentle lullabies & sleep sounds",font=f2,fill=(220,210,250),anchor="lm")
b.save("Little Moon Lullabies kapak 2560x1440.jpg",quality=92)
b.crop((507,508,2053,931)).resize((773,212)).save("/tmp/safe.png")
