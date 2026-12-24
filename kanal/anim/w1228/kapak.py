from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
G="/usr/share/fonts/truetype/google-fonts/ofl/"
A=lambda s:ImageFont.truetype(G+"anton/Anton-Regular.ttf",s)
def M(s,v="Black"):
    f=ImageFont.truetype(G+"montserrat/Montserrat[wght].ttf",s); f.set_variation_by_name(v); return f
def cover(p,W=1280,H=720):
    im=Image.open(p).convert("RGB"); r=max(W/im.width,H/im.height); im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2; return im.crop((x,y,x+W,y+H))
# MH370
im=cover('/home/claude/w/kare16/w1228_ea_c.png'); im=ImageEnhance.Brightness(im).enhance(1.15)
ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for x in range(700): d.line([(x,0),(x,720)],fill=(0,0,0,int(200*(1-x/700)**1.2)))
im=im.convert("RGBA"); im.alpha_composite(ov); d=ImageDraw.Draw(im)
d.text((60,110),"AMELIA EARHART",font=A(120),fill=(255,255,255),stroke_width=6,stroke_fill=(0,0,0))
d.text((64,260),"SON MESAJ...",font=A(120),fill=(232,62,56),stroke_width=5,stroke_fill=(0,0,0))
d.text((64,400),"SONRA SESSİZLİK",font=A(120),fill=(232,62,56),stroke_width=5,stroke_fill=(0,0,0))
d.text((1150,330),"?",font=A(430),anchor="mm",fill=(232,62,56,235),stroke_width=8,stroke_fill=(0,0,0))
d.rounded_rectangle([60,40,420,92],12,fill=(232,62,56)); d.text((240,66),"KAPANMAYAN DOSYALAR",font=M(24),anchor="mm",fill=(255,255,255))
im.convert("RGB").save("/home/claude/w/kapak_earhart.jpg",quality=92)
# Tarih derleme
im=cover('/home/claude/w/kare/w1228_t1-krakatoa_a.png'); im=ImageEnhance.Brightness(im).enhance(0.75).convert("RGBA")
P='/home/claude/w/kare/w1228_'
ins=['t1-krakatoa_a','t2-napolyon_c','t3-liberya_a','t4-ace_b','t5-monalisa_b','t6-pizza_a']
for i,n in enumerate(ins):
    s=Image.open(P+n+'.png').convert("RGB"); w=180; h=int(s.height*w/s.width); s=s.resize((w,h),Image.LANCZOS).crop((0,(h-230)//2,w,(h-230)//2+230))
    fr=Image.new("RGBA",(w+10,240),(236,182,84,255)); fr.paste(s,(5,5)); fr=fr.rotate([-4,3,-2,4,-3,2][i],expand=True,resample=Image.BICUBIC)
    im.alpha_composite(fr,(40+i*205,440))
d=ImageDraw.Draw(im)
d.text((640,120),"TARİHİN",font=A(120),anchor="mm",fill=(255,255,255),stroke_width=6,stroke_fill=(0,0,0))
d.text((640,265),"6 GARİP DİPNOTU",font=A(130),anchor="mm",fill=(236,182,84),stroke_width=6,stroke_fill=(0,0,0))
d.text((640,385),"en yüksek ses · tavşan saldırısı · 1 milyar $ pizza",font=M(34,"ExtraBold"),anchor="mm",fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
im.convert("RGB").save("/home/claude/w/kapak_tarih_derleme.jpg",quality=92)
