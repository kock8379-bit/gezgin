# python3 build_long.py mh|tu  -> /home/claude/w/v/<slug>/{mix.wav,plan.json,voice.wav,bolumler.txt}
import sys,json,subprocess,os,numpy as np
sys.path.insert(0,'/home/claude/gezgin/kanal/shorts')
import sound as S
SR=44100; U='/home/claude/w/uz/'; K='/home/claude/w/kare/'; K16='/home/claude/w/kare16/'
which=sys.argv[1]
def lines(f): return [l.strip() for l in open(U+f) if l.strip()]
items=[]  # (wav, text, img, extra)
if which=='mh':
    slug='j-mh370-tr'; L=lines('uzun.txt')
    M="a a b d b c c d d c c f e e e f f g g h h g b d f g g f d d".split()
    B={1:("BÖLÜM 1","Son uçuş"),6:("BÖLÜM 2","Radardan kayboluş"),12:("BÖLÜM 3","Uydudan gelen ipucu"),16:("BÖLÜM 4","Okyanusta arama"),20:("BÖLÜM 5","Kıyıya vuran parça"),23:("BÖLÜM 6","Teoriler"),26:("BÖLÜM 7","Yeni arama")}
    CH={1:"KUALA LUMPUR · 8 MART 2014",10:"ANDAMAN DENİZİ",16:"GÜNEY HİNT OKYANUSU",20:"RÉUNION ADASI · 2015",26:"2025 - 2026"}
    for i in range(1,31):
        ex={}
        if i in B: ex['bolum']={"no":B[i][0],"ad":B[i][1]}
        if i in CH: ex['chip']=CH[i]
        items.append((f'{U}mh/mh_{i+2:02d}.wav',L[i+1],K16+f'w1221_mh_{M[i-1]}.png',ex))
    items[0][3]['hook']="239 kişi. Tek bir iz yok."
    items[0][3].pop('bolum')
    brand="KAPANMAYAN DOSYALAR"; ac=[222,72,64]; mask="maskot_suc_b.png"
else:
    slug='j-tarih-derleme-tr'
    P=json.load(open('/home/claude/gezgin/week/2026-12-21/sahne_plani.json'))
    def img(sl,i): return K+P[sl][str(i)]+'.png'
    T1=lines('w1221-tarih-uzun-1.txt'); T2=lines('w1221-tarih-uzun-2.txt'); T3=lines('w1221-tarih-uzun-3.txt')
    def add(rec,n,txt,im,ex=None): items.append((f'{U}{rec}/{rec}_{n:02d}.wav',txt,im,ex or {}))
    gi=[K16+'w1221_tu_a.png',img('t1-scilly',1),img('t4-yavuz',1),K16+'w1221_tu_a.png']
    for n in range(1,5): add('tu1',n,T1[n-1],gi[n-1])
    items[0][3]['hook']="Tarihin dipnotlarından 6 hikâye"
    secs=[('tu1',5,'t1-scilly',8,"1","Tarihin en uzun savaşı: 335 yıl","SCILLY ADALARI · 1651"),
          ('tu1',13,'t2-wojtek',8,"2","Orduda onbaşı olan ayı","İRAN · 1942"),
          ('tu2',1,'t3-mariner',8,"3","Tarihin en pahalı çizgisi","FLORIDA · 1962"),
          ('tu2',9,'t4-yavuz',8,"4","Bir günde Osmanlı gemisi olan iki Alman gemisi","ÇANAKKALE · 1914"),
          ('tu3',1,'t5-onoda',7,"5","Savaştan sonra 29 yıl: Hiroo Onoda","LUBANG ADASI · 1944"),
          ('tu3',8,'t6-louis',6,"6","Tarihin en kısa saltanatı","PARİS · 1830")]
    TT={'tu1':T1,'tu2':T2,'tu3':T3}
    for rec,st,sl,cnt,no,ad,chip in secs:
        for j in range(cnt):
            # Short sahne sırasını (2..8) dolaş; bölüm ilk sahnesi Short'un 1. karesi
            k=[1,2,3,4,5,6,7,8][j*8//cnt]
            ex={'bolum':{"no":"BÖLÜM "+no,"ad":ad},'chip':chip} if j==0 else {}
            add(rec,st+j,TT[rec][st+j-1],img(sl,k),ex)
    add('tu3',14,T3[13],K16+'w1221_tu_b.png',{'bolum':{"no":"","ad":"Kapanış"}}); add('tu3',15,T3[14],K16+'w1221_tu_b.png')
    brand="TARİHİN DİPNOTU"; ac=[236,182,84]; mask="maskot_tarih_a.png"
out=f'/home/claude/w/v/{slug}/'; os.makedirs(out,exist_ok=True)
parts=[np.zeros(int(0.3*SR))];scenes=[];t=0.3;bl=[]
for idx,(wav,txt,im,ex) in enumerate(items):
    raw=subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,np.int16).astype(float)/32768
    win=int(0.02*SR); e=np.array([np.sqrt((a[k:k+win]**2).mean()) for k in range(0,len(a)-win,win)])
    on=np.where(e>0.02)[0]
    b0=max(0,on[0]*win-int(0.15*SR)); b1=min(len(a),(on[-1]+1)*win+int(0.25*SR)); a=a[b0:b1].copy()
    f=int(0.008*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    pre=1.4 if ('bolum' in ex and idx>0) else 0.0
    if pre: parts.append(np.zeros(int(pre*SR)))
    s0=on[0]*win/SR-b0/SR+pre; s1=(on[-1]+1)*win/SR-b0/SR+pre
    sc={"img":im,"t0":round(t,3),"text":txt,"speech":[round(t+s0,3),round(t+s1,3)],**ex}
    if 'bolum' in ex: bl.append((t,ex['bolum']))
    scenes.append(sc); parts.append(a); t+=pre+len(a)/SR
    parts.append(np.zeros(int(0.25*SR))); t+=0.25
vo=np.concatenate(parts+[np.zeros(int(2.0*SR))]); total=len(vo)/SR
if which=='tu': bed=S.music(total,110)*0.08
else: bed=S.music(total,82)*0.07+S.lp(S.waves(total),500)*0.04
mix=vo+bed[:len(vo)]
S.write_wav(out+'voice.wav',vo)
S.write_wav(out+'mix_raw.wav',mix/np.max(np.abs(mix))*0.9)
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-ac','1',out+'mix.wav'],check=True)
plan={"audio":out+"mix.wav","dur":round(total,2),"brand":brand,"accent":ac,"maskot":"/home/claude/gezgin/kanal/anim/maskot/"+mask,"scenes":scenes}
json.dump(plan,open(out+'plan.json','w'),ensure_ascii=False,indent=1)
json.dump(plan,open(f'/home/claude/gezgin/kanal/anim/planlar/w1221_{slug}.json','w'),ensure_ascii=False,indent=1)
with open(out+'bolumler.txt','w') as fo:
    if bl and bl[0][0]>1: fo.write("0:00 "+("Son uçuş" if which=="mh" else "Giriş")+"\n")
    for tt,b in bl: fo.write(f"{int(tt//60)}:{int(tt%60):02d} {b['ad']}\n")
print(slug,round(total,1)); print(open(out+'bolumler.txt').read())
