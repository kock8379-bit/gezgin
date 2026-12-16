import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/claude/gezgin/kanal/shorts')
import sound as S
SR=44100
W='/home/claude/gezgin/week/2026-12-21/'
txt=open(W+'tarih_tr.txt').read().split('\n')[:8]
plan_k=json.load(open(W+'sahne_plani.json'))['t1-scilly']
parts=[];scenes=[];t=0.0
GAP=0.12
for i in range(1,9):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'/home/claude/w/cut/tarih_{i:02d}.wav','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(float)/32768
    f=int(0.008*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    # konuşma başı/sonu
    win=int(0.02*SR); e=np.array([np.sqrt((a[k:k+win]**2).mean()) for k in range(0,len(a)-win,win)])
    on=np.where(e>0.02)[0]; s0=on[0]*win/SR; s1=(on[-1]+1)*win/SR
    sc={"img":f"/home/claude/w/kare/{plan_k[str(i)]}.png","t0":round(t,3),"text":txt[i-1],"speech":[round(t+s0,3),round(t+s1,3)]}
    scenes.append(sc); parts.append(a); t+=len(a)/SR
    if i<8: parts.append(np.zeros(int(GAP*SR))); t+=GAP
scenes[0]["hook"]="335 yıl süren savaş"
scenes[1]["chip"]="SCILLY ADALARI · 1651"
scenes[6]["chip"]="1986"
vo=np.concatenate(parts+[np.zeros(int(1.6*SR))]); total=len(vo)/SR
mus=S.music(total,110)*0.10
wav=S.lp(S.waves(total),700)*0.05
mix=vo+mus+wav
S.write_wav('mix_raw.wav',mix/np.max(np.abs(mix))*0.9)
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-ac','1','mix.wav'],check=True)
plan={"audio":"mix.wav","dur":round(total,2),"brand":"TARİHİN DİPNOTU","accent":[236,182,84],
 "maskot":"/home/claude/gezgin/kanal/anim/maskot/maskot_tarih_a.png","teaser":"Orduda onbaşı olan hayvan hangisi?","scenes":scenes}
json.dump(plan,open('plan.json','w'),ensure_ascii=False,indent=1)
print(total)
