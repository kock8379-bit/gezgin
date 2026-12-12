import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(a, language='tr')
    segs = list(segs)
    print(f.split('/')[-1], '|', ' '.join(s.text.strip() for s in segs), '|', [round(s.avg_logprob, 2) for s in segs], flush=True)
