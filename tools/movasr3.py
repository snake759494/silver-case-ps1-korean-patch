import sys,os,json,collections,numpy as np;sys.path.insert(0,'tools')
import xadec
from scipy.signal import resample_poly
BIN='Silver Jiken - The Silver (Japan).bin'
mv=json.load(open('work/movies.json'));f=open(BIN,'rb')
todo=[]
for k,v in enumerate(mv):
    f.seek(v['start']*2352);c=collections.Counter()
    for i in range(v['end']-v['start']+1):
        s=f.read(2352)
        if s[18]&0x20 and s[18]&4: c[s[17]]+=1
    if len(c)>1: todo.append((k,sorted(c)));print(k,dict(c),flush=True)
def decode(k,ch):
    v=mv[k];f.seek(v['start']*2352);st=[0,0,0,0];L=[];R=[]
    for i in range(v['end']-v['start']+1):
        s=f.read(2352)
        if s[18]&0x20 and s[18]&4 and s[17]==ch:
            l,r=xadec.decode_sector(s[24:24+2304],st);L+=l;R+=r
    a=(np.array(L[:len(R)],float)+np.array(R,float))/2/32768
    return resample_poly(a,160,378).astype(np.float32),len(a)/37800
from faster_whisper import WhisperModel
model=WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo',device='auto',compute_type='int8')
res={}
for k,chs in todo:
    for ch in chs:
        a,dur=decode(k,ch)
        segs,_=model.transcribe(a,language='ja',vad_filter=True,beam_size=5)
        res['%d_%d'%(k,ch)]={'dur':dur,'seg':[(round(s.start,2),round(s.end,2),s.text) for s in segs]}
        print(k,ch,round(dur,1),res['%d_%d'%(k,ch)]['seg'][:3],flush=True)
        json.dump(res,open('work/mov/asr_ch.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
