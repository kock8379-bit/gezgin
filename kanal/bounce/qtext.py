# python3 qtext.py in.mp4 out.mp4 "BAŞ YAZISI" "SON YAZISI"
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
inp,out,a,b=sys.argv[1:5]; YE=int(sys.argv[5]) if len(sys.argv)>5 else 1690
F=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",78)
def ban(t,p):
    im=Image.new("RGBA",(1080,170),(0,0,0,0)); d=ImageDraw.Draw(im)
    w=d.textlength(t,font=F); x0=(1080-w)/2-40
    d.rounded_rectangle([x0,15,x0+w+80,155],36,fill=(255,214,60,245))
    d.text((540,85),t,font=F,anchor="mm",fill=(20,14,30))
    im.save(p)
ban(a,"/home/claude/bounce/qa.png"); ban(b,"/home/claude/bounce/qb.png")
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",inp]))
e=dur-2.3
subprocess.run(["ffmpeg","-v","error","-y","-i",inp,"-i","/home/claude/bounce/qa.png","-i","/home/claude/bounce/qb.png","-filter_complex",
 f"[0:v][1:v]overlay=0:1690:enable='lt(t,2.3)'[v1];[v1][2:v]overlay=0:{YE}:enable='gt(t,{e:.2f})'[v]",
 "-map","[v]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out],check=True)
print("ok",out,dur)
