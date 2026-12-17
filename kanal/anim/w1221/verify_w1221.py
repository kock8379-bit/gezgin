# python3 verify_w1221.py slug1,slug2  (verify_audio.py ile aynı ölçüt: eşleşme>0.75, konuşma son 8 sn'ye kadar)
import sys,subprocess,re,difflib,json,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
norm=lambda s: re.sub(r"[^\w ]"," ",s.lower()).split()
for slug in sys.argv[1].split(","):
    d=f"/home/claude/w/v/{slug}/"; plan=json.load(open(d+"plan.json")); ref=" ".join(s["text"] for s in plan["scenes"])
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",d+slug+".mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
    au=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    segs=list(m.transcribe(au,language="tr",beam_size=1,vad_filter=True)[0]); hyp=" ".join(s.text for s in segs)
    r=difflib.SequenceMatcher(None,norm(ref),norm(hyp)).ratio()
    speech=sum(s.end-s.start for s in segs); last=segs[-1].end if segs else 0; dur=len(au)/16000
    wps=len(norm(hyp))/max(1,speech)
    print(f"{'OK ' if r>0.75 and last>dur-8 else 'BAD'} {slug} match={r:.2f} last_speech={last:.1f}/{dur:.1f}s words/s={wps:.2f} | {hyp[:80]}",flush=True)
