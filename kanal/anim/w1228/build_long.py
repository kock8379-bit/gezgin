# python3 build_long.py mh|tu  -> /home/claude/w/v/<slug>/{mix.wav,plan.json,voice.wav,bolumler.txt}
import sys,json,subprocess,os,numpy as np
sys.path.insert(0,'/home/claude/gezgin/kanal/shorts')
import sound as S
SR=44100; U='/home/claude/w/uz/'; K='/home/claude/w/kare/'; K16='/home/claude/w/kare16/'
which=sys.argv[1]
items=[]  # (wav, text, img, extra)
HZ='/home/claude/gezgin/week/2026-12-28/sahne_hizalama/uzun/'
def lines(f): return [l.strip() for l in open(HZ+f) if l.strip()]
if which=='ea':
    slug='j-earhart-tr'; L=lines('uzun.txt')
    M="a f b b d c d c d a a c e e f a f d h h g g d e f g g b h a".split()
    B={3:("BÖLÜM 1","Gökyüzünün kraliçesi"),9:("BÖLÜM 2","Howland Adası'na son uçuş"),16:("BÖLÜM 3","Büyük arama"),19:("BÖLÜM 4","Teori 1: Okyanusa düştü"),21:("BÖLÜM 5","Teori 2: Nikumaroro"),24:("BÖLÜM 6","Teori 3: Esir alındı"),26:("BÖLÜM 7","2026 seferi")}
    CH={1:"PASİFİK OKYANUSU · 2 TEMMUZ 1937",3:"KANSAS · 1897",7:"KALİFORNİYA · HAZİRAN 1937",8:"LAE · YENİ GİNE",10:"HOWLAND ADASI",21:"NİKUMARORO",26:"2026"}
    for i in range(1,31):
        ex={}
        if i in B: ex['bolum']={"no":B[i][0],"ad":B[i][1]}
        if i in CH: ex['chip']=CH[i]
        items.append((f'{U}ea/ea_{i:02d}.wav',L[i-1],K16+f'w1228_ea_{M[i-1]}.png',ex))
    items[0][3]['hook']="Son mesaj. Sonra sessizlik."
    brand="KAPANMAYAN DOSYALAR"; ac=[222,72,64]; mask="maskot_suc_b.png"
else:
    slug='j-tarih-derleme-tr'
    P=json.load(open('/home/claude/gezgin/week/2026-12-28/sahne_plani.json'))
    def img(sl,i): return K+P[sl][str(i)]+'.png'
    T1=lines('w1228-tarih-uzun-1.txt'); T2=lines('w1228-tarih-uzun-2.txt'); T3=lines('w1228-tarih-uzun-3.txt')
    TT={'tu1':T1,'tu2':T2,'tu3':T3}
    def add(rec,n,im,ex=None): items.append((f'{U}{rec}/{rec}_{n:02d}.wav',TT[rec][n-1],im,ex or {}))
    gi=[img('t3-liberya',1),img('t1-krakatoa',1),img('t4-ace',2),img('t2-napolyon',3)]
    for k,n in enumerate(range(2,6)): add('tu1',n,gi[k])
    items[0][3]['hook']="Tarihin dipnotlarından 6 hikâye"
    secs=[('tu1',6,'t1-krakatoa',7,"1","Tarihin en yüksek sesi","KRAKATOA · 1883"),
          ('tu1',13,'t2-napolyon',6,"2","Napolyon'u kaçıran tavşanlar","TİLSİT · 1807"),
          ('tu2',1,'t3-liberya',6,"3","Tarihin en hileli seçimi","LİBERYA · 1927"),
          ('tu2',7,'t4-ace',7,"4","Osmanlı topçuları Endonezya'da","AÇE · 1560'LAR"),
          ('tu3',1,'t5-monalisa',6,"5","Çalınınca ünlenen tablo","PARİS · 1911"),
          ('tu3',7,'t6-pizza',5,"6","Tarihin en pahalı pizzası","FLORIDA · 2010")]
    for rec,st,sl,cnt,no,ad,chip in secs:
        for j in range(cnt):
            k=[1,2,3,4,5,6,7,8][j*8//cnt]
            if sl=='t2-napolyon' and j==0: k=3   # 1. kare bilmece karesi (tavşansız)
            ex={'bolum':{"no":"BÖLÜM "+no,"ad":ad},'chip':chip} if j==0 else {}
            add(rec,st+j,img(sl,k),ex)
    add('tu3',12,img('t1-krakatoa',1),{'bolum':{"no":"","ad":"Kapanış"}}); add('tu3',13,img('t5-monalisa',5)); add('tu3',14,img('t6-pizza',1))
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
json.dump(plan,open(f'/home/claude/gezgin/kanal/anim/planlar/w1228_{slug}.json','w'),ensure_ascii=False,indent=1)
with open(out+'bolumler.txt','w') as fo:
    if bl and bl[0][0]>1: fo.write("0:00 "+("Son mesaj" if which=="ea" else "Giriş")+"\n")
    for tt,b in bl: fo.write(f"{int(tt//60)}:{int(tt%60):02d} {b['ad']}\n")
print(slug,round(total,1)); print(open(out+'bolumler.txt').read())
