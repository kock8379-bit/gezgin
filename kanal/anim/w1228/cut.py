import json,subprocess
W='/home/claude/gezgin/week/2026-12-28/'
for kind,fl in [('tarih',['w1228-tarih-1','w1228-tarih-2']),('suc',['w1228-suc-tr-1','w1228-suc-tr-2'])]:
    for f,h in zip(fl,['01','25']):
        d=json.load(open(f'{W}sahne_hizalama/{kind}_hizalama_{h}.json'))
        for x in d:
            if x['metin'].startswith('Görüşmek') or x.get('gecersiz'): continue
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(x['bas']),'-t',str(x['sure']),'-i',f'{W}ses/{f}.flac','-ar','44100','-ac','1','-c:a','pcm_s16le',f"cut/{kind}_{x['no']:02d}.wav"],check=True)
