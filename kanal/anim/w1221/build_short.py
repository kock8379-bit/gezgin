# python3 build_short.py <tarih|suc> <1..6>  -> /home/claude/w/v/<slug>/{mix.wav,plan.json}
import sys,json,subprocess,os,numpy as np
sys.path.insert(0,'/home/claude/gezgin/kanal/shorts')
import sound as S
SR=44100
W='/home/claude/gezgin/week/2026-12-21/'
kind=sys.argv[1]; n=int(sys.argv[2])
CUT='/home/claude/w/cut/'
SL={'tarih':['t1-scilly','t2-wojtek','t3-mariner','t4-yavuz','t5-onoda','t6-louis'],
    'suc':['c1-maryceleste','c2-alcatraz','c3-kehribar','c4-watcher','c5-yuba','c6-mccormick']}
slug=SL[kind][n-1]
META={
'tarih':{
 2:dict(hook="Köpek? At? Ayı?",blur1=True,chips={3:"İRAN · 1942",6:"MONTE CASSINO · 1944"},teaser="Tek bir çizgi 18,5 milyon dolara mal oldu."),
 3:dict(hook="18,5 milyon dolarlık çizgi",chips={2:"FLORIDA · 1962"},teaser="İki Alman gemisi bir günde Osmanlı gemisi oldu."),
 4:dict(hook="Bir günde Osmanlı gemisi",chips={3:"ÇANAKKALE · 1914",7:"KARADENİZ · 1914"},teaser="Savaş bitti. Ama bir asker ormanda kaç yıl bekledi?"),
 5:dict(hook="5 mi, 15 mi, 29 mu?",chips={3:"LUBANG ADASI · 1944",7:"1974"},teaser="Tarihin en kısa saltanatı: sadece 20 dakika."),
 6:dict(hook="20 dakikalık kral",chips={2:"PARİS · 1830"},teaser="Pazar 21:00 - haftanın 6 hikâyesi tek videoda."),
},
'suc':{
 1:dict(hook="Gemide tek bir insan yoktu",chips={2:"NEW YORK · 1872",4:"AZORLAR · 1872"},teaser="Kaçılmaz denen hapishaneden kaçan 3 adam."),
 2:dict(hook="Kaçılmaz denen yerden kaçış",chips={2:"ALCATRAZ · 1962"},teaser="Dünyanın 8. harikası iz bırakmadan kayboldu."),
 3:dict(hook="Kaybolan kehribar oda",chips={2:"PRUSYA · 1701",4:"1941"},teaser="Yeni evlerine imzasız mektuplar geldi: Gözcü."),
 4:dict(hook="İmza: Gözcü",chips={2:"WESTFIELD · 2014"},teaser="Beş arkadaş maç dönüşü kayboldu."),
 5:dict(hook="5 arkadaş iz bırakmadan",chips={2:"KALİFORNİYA · 1978"},teaser="FBI'ın bile çözemediği iki küçük not."),
 6:dict(hook="FBI bile çözemedi",chips={2:"MISSOURI · 1999"},teaser="Pazar 21:00 - MH370 uçağına ne oldu?"),
}}[kind][n]
txt=[l.strip() for l in open(W+('tarih_tr.txt' if kind=='tarih' else 'suc_tr.txt')) if l.strip()]
plan_k=json.load(open(W+'sahne_plani.json'))[slug]
out=f'/home/claude/w/v/{slug}/'; os.makedirs(out,exist_ok=True)
parts=[];scenes=[];t=0.0;GAP=0.12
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
    scenes.append(sc); parts.append(a); t+=len(a)/SR
    if i<8: parts.append(np.zeros(int(GAP*SR))); t+=GAP
scenes[0]["hook"]=META['hook']
if META.get("blur1"): scenes[0]["img"]=scenes[0]["img"].replace(".png","_gizli.png")
vo=np.concatenate(parts+[np.zeros(int(1.6*SR))]); total=len(vo)/SR
if kind=='tarih':
    bed=S.music(total,110)*0.10+S.lp(S.waves(total),700)*0.04
else:
    bed=S.music(total,82)*0.08+S.lp(S.wind(total),500)*0.05
mix=vo+bed[:len(vo)]
S.write_wav(out+'mix_raw.wav',mix/np.max(np.abs(mix))*0.9)
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-ac','1',out+'mix.wav'],check=True)
S.write_wav(out+'voice.wav',vo)
plan={"audio":out+"mix.wav","dur":round(total,2),
 "brand":"TARİHİN DİPNOTU" if kind=='tarih' else "KAPANMAYAN DOSYALAR",
 "accent":[236,182,84] if kind=='tarih' else [222,72,64],
 "maskot":"/home/claude/gezgin/kanal/anim/maskot/"+("maskot_tarih_a.png" if kind=='tarih' else "maskot_suc_b.png"),
 "teaser":META['teaser'],"scenes":scenes}
json.dump(plan,open(out+'plan.json','w'),ensure_ascii=False,indent=1)
json.dump(plan,open(f'/home/claude/gezgin/kanal/anim/planlar/w1221_{slug}.json','w'),ensure_ascii=False,indent=1)
print(slug,round(total,1))
