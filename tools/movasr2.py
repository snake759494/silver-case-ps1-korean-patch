import os,json,wave,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
mv=json.load(open('work/movies.json'))
model=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='auto',compute_type='int8')
res={}
for k,m in enumerate(mv):
    p='work/mov/m%02d.wav'%k
    if not os.path.exists(p): continue
    w=wave.open(p);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).mean(1)/32768
    a=resample_poly(a,160,sr//100).astype(np.float32)
    segs,info=model.transcribe(a,language='ja',vad_filter=True,beam_size=5)
    res[k]=[(round(s.start,2),round(s.end,2),s.text) for s in segs]
    print(k,len(res[k]),res[k][:2],flush=True)
    json.dump(res,open('work/mov/asr.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
