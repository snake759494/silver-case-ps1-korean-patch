import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from cdecc import fix_sector_mode2form1
SEC=2352
class Raw:
    def __init__(s,path): s.f=open(path,'r+b')
    def write(s,lba,data):
        for i in range(0,len(data),2048):
            s.f.seek((lba+i//2048)*SEC);sec=bytearray(s.f.read(SEC))
            ch=data[i:i+2048];ch=ch+b'\0'*(2048-len(ch))
            if bytes(sec[24:2072])==ch: continue
            sec[24:2072]=ch
            # keep subheader; set EOF/EOR bits untouched
            fix_sector_mode2form1(sec);s.f.seek((lba+i//2048)*SEC);s.f.write(sec)
    def close(s): s.f.close()
