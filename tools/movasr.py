import sys,os,json;sys.path.insert(0,'tools')
import xadec
BIN='Silver Jiken - The Silver (Japan).bin'
mv=json.load(open('work/movies.json'))
f=open(BIN,'rb')
for k,m in enumerate(mv):
    f.seek(m['start']*2352);coding=None
    for i in range(m['end']-m['start']+1):
        s=f.read(2352)
        if s[18]&0x20 and s[18]&4: coding=s[19];break
    m['coding']=coding
    if coding is None: continue
    rate=18900 if coding&4 else 37800
    st=bool(coding&1)
    n,dur=xadec.extract(BIN,m['start'],m['end']-m['start']+1,'work/mov/m%02d.wav'%k,rate=rate)
    m['dur']=dur;print(k,hex(coding),rate,st,round(dur,1),flush=True)
json.dump(mv,open('work/movies.json','w'))
from faster_whisper import WhisperModel
model=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='auto',compute_type='int8')
res={}
for k,m in enumerate(mv):
    p='work/mov/m%02d.wav'%k
    if not os.path.exists(p): continue
    segs,info=model.transcribe(p,language='ja',vad_filter=True,beam_size=5)
    res[k]=[(round(s.start,2),round(s.end,2),s.text) for s in segs]
    print(k,len(res[k]),res[k][:3],flush=True)
    json.dump(res,open('work/mov/asr.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
