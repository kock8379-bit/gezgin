import sys,subprocess
from PIL import Image
slugs=sys.argv[2].split(','); ts=[0.6,0.4,0.75,-1.5]  # sn ya da oran
rows=[]
for s in slugs:
    f=f'/home/claude/w/v/{s}/{s}.mp4'
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    row=[]
    for t in ts:
        tt=t if t>=1 or t<0 and False else (d*t if 0<t<1 else d+t)
        if t==0.6: tt=0.6
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(tt),'-i',f,'-frames:v','1','-vf','scale=240:-1','/home/claude/w/_s.jpg'])
        row.append(Image.open('/home/claude/w/_s.jpg').copy())
    rows.append(row)
W,H=rows[0][0].size; c=Image.new('RGB',(W*4*((len(rows)+1)//2),H*2))
for i,r in enumerate(rows):
    for j,im in enumerate(r): c.paste(im,((i//2)*4*W+j*W,(i%2)*H))
c.save(sys.argv[1])
