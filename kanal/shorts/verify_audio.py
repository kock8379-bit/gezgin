import sys,subprocess,re,difflib,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=1)
W='/home/claude/gezgin/week/2026-12-14'
def lines(f): return [l.strip() for l in open(f"{W}/{f}") if l.strip()]
H=lines("tarih_tr.txt"); CT=lines("suc_tr.txt"); CE=lines("suc_en.txt")
import contentW1214 as M
ref={}
for i,v in enumerate(M.HIST): ref[v["slug"]]=(" ".join(H[i*8:i*8+8]),"tr")
tr=[v for v in M.CRIME if v["lang"]=="tr"]; en=[v for v in M.CRIME if v["lang"]=="en"]
for i,v in enumerate(tr): ref[v["slug"]]=(" ".join(CT[i*8:i*8+8]),"tr")
for i,v in enumerate(en): ref[v["slug"]]=(" ".join(CE[i*8:i*8+8]),"en")
ref["j-cooper-tr"]=(" ".join(lines("uzun_tr.txt")),"tr"); ref["j-cooper-en"]=(" ".join(lines("uzun_en.txt")),"en")
norm=lambda s: re.sub(r"[^\w ]"," ",s.lower()).split()
for slug in sys.argv[1].split(","):
    t,lang=ref[slug]
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",f"out/{slug}.mp4","-ac","1","-ar","16000","/tmp/va.wav"],check=True)
    import wave,numpy as np
    with wave.open("/tmp/va.wav") as w: au=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(au,language=lang,beam_size=1,vad_filter=True)
    segs=list(segs); hyp=" ".join(s.text for s in segs)
    r=difflib.SequenceMatcher(None,norm(t),norm(hyp)).ratio()
    speech=sum(s.end-s.start for s in segs); last=segs[-1].end if segs else 0
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out/{slug}.mp4"]))
    wps=len(norm(hyp))/max(1,speech)
    print(f"{'OK ' if r>0.75 and last>dur-8 else 'BAD'} {slug} match={r:.2f} last_speech={last:.1f}/{dur:.1f}s words/s={wps:.2f} | {hyp[:90]}",flush=True)
