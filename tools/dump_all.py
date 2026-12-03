"""Re-create work/orig (ISO files) and work/files/gNN/iii.bin (group files) from the original BIN."""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
from fltbl import Tables
BIN=os.path.join(os.path.dirname(__file__),'..','Silver Jiken - The Silver (Japan).bin')
d=Disc(BIN)
os.makedirs('work/orig',exist_ok=True)
for n,l,sz,_,_ in d.walk():
    if n in ('/DATA0.BIN','/DATA1.BIN','/DATA2.BIN','/DATA3.BIN','/DUMMY.DAT'): continue
    open('work/orig/'+n.strip('/'),'wb').write(d.readfile(l,sz))
T=Tables(BIN)
for g in range(len(T.gs)):
    e=T.entries(g)
    if not e: continue
    od='work/files/g%02d'%g;os.makedirs(od,exist_ok=True)
    for i,(s,z) in enumerate(e):
        open('%s/%03d.bin'%(od,i),'wb').write(d.readfile(T.glba[g]+s,z))
