# python3 build_short.py <tarih|suc> <1..6>  -> /home/claude/w/v/<slug>/{mix.wav,plan.json}
import sys,json,subprocess,os,numpy as np
sys.path.insert(0,'/home/claude/gezgin/kanal/shorts')
import sound as S
SR=44100
W='/home/claude/gezgin/week/2026-12-28/'
kind=sys.argv[1]; n=int(sys.argv[2])
CUT='/home/claude/w/cut/'
SL={'tarih':['t1-krakatoa','t2-napolyon','t3-liberya','t4-ace','t5-monalisa','t6-pizza'],
    'suc':['c1-tacmucevher','c2-valentich','c3-elisalam','c4-hoffa','c5-shaffer','c6-crater']}
slug=SL[kind][n-1]
META={
'tarih':{
 1:dict(hook="Tarihin en yüksek sesi",chips={2:"KRAKATOA · 1883",5:"BATAVIA · 1883"},sfx={2:[('boom',0.3),('rumble',1.0)],6:[('rumble',0.2)]},teaser="Büyük Napolyon'u hangi hayvanlar kaçırdı?"),
 2:dict(hook="Kurt? Arı? Tavşan?",chips={3:"TİLSİT · 1807"},sfx={14:[('rustle',0.2)]},teaser="Seçmen sayısının 10 katı oy çıkan seçim."),
 3:dict(hook="Seçmenden 10 kat fazla oy",chips={2:"LİBERYA · 1927"},sfx={21:[('stamp',0.6)]},teaser="Osmanlı topçuları Endonezya'ya kadar gitti."),
 4:dict(hook="Osmanlı topçuları Endonezya'da",chips={3:"AÇE · 1560'LAR",4:"İSTANBUL"},sfx={31:[('boom',1.0)]},teaser="Çalınınca dünyanın en ünlü tablosu oldu."),
 5:dict(hook="Yıldızlı Gece? Çığlık? Mona Lisa?",chips={3:"PARİS · 1911",7:"FLORANSA · 1913"},sfx={36:[('creak',0.3)]},teaser="Tarihin en pahalı pizzası: 1 milyar dolar."),
 6:dict(hook="1 milyar dolarlık pizza",chips={2:"FLORIDA · 2010"},sfx={47:[('shimmer',0.3)]},teaser="Pazar 21:00 - haftanın 6 hikâyesi tek videoda."),
},
'suc':{
 1:dict(hook="Kasa zorlanmamıştı",chips={2:"DUBLİN · 1907"},sfx={4:[('creak',0.2)]},teaser="Pilotun son sözü: Bu bir uçak değil."),
 2:dict(hook="Bu bir uçak değil",chips={2:"BASS BOĞAZI · 1978"},sfx={13:[('whoosh',1.5)]},teaser="Asansördeki 2 dakikalık gizemli kayıt."),
 3:dict(hook="Asansördeki 2 dakika",chips={3:"LOS ANGELES · 2013"},sfx={21:[('creak',0.4)]},teaser="50 yıldır aranan sendika lideri."),
 4:dict(hook="50 yıldır kayıp",chips={3:"DETROIT · 1975"},sfx={29:[('creak',0.3)]},teaser="Bara girdi. Ama hiç çıkmadı."),
 5:dict(hook="Girdi ama hiç çıkmadı",chips={2:"OHIO · 2006"},sfx={37:[('tick',0.2)]},teaser="Amerika'nın en kayıp adamı bir yargıçtı."),
 6:dict(hook="Amerika'nın en kayıp adamı",chips={2:"NEW YORK · 1930"},sfx={45:[('whoosh',0.5)]},teaser="Pazar 21:00 - Amelia Earhart'a ne oldu?"),
}}[kind][n]
txt=[l.strip() for l in open(W+('tarih_tr.txt' if kind=='tarih' else 'suc_tr.txt')) if l.strip()]
plan_k=json.load(open(W+'sahne_plani.json'))[slug]
out=f'/home/claude/w/v/{slug}/'; os.makedirs(out,exist_ok=True)
parts=[];scenes=[];t=0.0;GAP=0.12;SFX=[]
for i in range(1,9):
    L=(n-1)*8+i
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{CUT}{kind}_{L:02d}.wav','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(float)/32768
    win=int(0.02*SR); e=np.array([np.sqrt((a[k:k+win]**2).mean()) for k in range(0,len(a)-win,win)])
    on=np.where(e>0.02)[0]
    # baş/son sessizliği kırp (en çok 0.15 sn pay bırak)
    b0=max(0,on[0]*win-int(0.15*SR)); b1=min(len(a),(on[-1]+1)*win+int(0.25*SR)); a=a[b0:b1].copy()
    f=int(0.008*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    s0=on[0]*win/SR-b0/SR; s1=(on[-1]+1)*win/SR-b0/SR
    sc={"img":f"/home/claude/w/kare/{plan_k[str(i)]}.png","t0":round(t,3),"text":txt[L-1],"speech":[round(t+s0,3),round(t+s1,3)]}
    if i in META['chips']: sc['chip']=META['chips'][i]
    for nm,off in META.get('sfx',{}).get(L,[]): SFX.append((t+off,nm))
    scenes.append(sc); parts.append(a); t+=len(a)/SR
    if i<8: parts.append(np.zeros(int(GAP*SR))); t+=GAP
scenes[0]["hook"]=META['hook']
if META.get("blur1"): scenes[0]["img"]=scenes[0]["img"].replace(".png","_gizli.png")
vo=np.concatenate(parts+[np.zeros(int(1.6*SR))]); total=len(vo)/SR
if kind=='tarih':
    bed=S.music(total,110)*0.10+S.lp(S.waves(total),700)*0.04
else:
    bed=S.music(total,82)*0.08+S.lp(S.wind(total),500)*0.05
fx=np.zeros(len(vo))
for tt,nm in SFX:
    x=S.rumble(3.0) if nm=='rumble' else (S.rustle(2.0) if nm=='rustle' else getattr(S,nm)())
    x=np.asarray(x,float); x=x/max(1e-6,np.max(np.abs(x)))*0.22; S.put(fx,tt,x)
bed=np.pad(bed,(0,max(0,len(vo)-len(bed))))[:len(vo)]
mix=vo+bed+fx
S.write_wav(out+'mix_raw.wav',mix/np.max(np.abs(mix))*0.9)
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-ac','1',out+'mix.wav'],check=True)
S.write_wav(out+'voice.wav',vo)
plan={"audio":out+"mix.wav","dur":round(total,2),
 "brand":"TARİHİN DİPNOTU" if kind=='tarih' else "KAPANMAYAN DOSYALAR",
 "accent":[236,182,84] if kind=='tarih' else [222,72,64],
 "maskot":"/home/claude/gezgin/kanal/anim/maskot/"+("maskot_tarih_a.png" if kind=='tarih' else "maskot_suc_b.png"),
 "teaser":META['teaser'],"scenes":scenes}
json.dump(plan,open(out+'plan.json','w'),ensure_ascii=False,indent=1)
json.dump(plan,open(f'/home/claude/gezgin/kanal/anim/planlar/w1228_{slug}.json','w'),ensure_ascii=False,indent=1)
print(slug,round(total,1))
