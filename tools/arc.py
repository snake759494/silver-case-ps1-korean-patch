import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from fl import groups
from iso import Disc
BIN='Silver Jiken - The Silver (Japan).bin'
def gtable():
    ft=open('work/orig/FILETBL.BIN','rb').read()
    fl=open('work/orig/FLTBL.BIN','rb').read()
    gs=groups(fl)
    lbas=[struct.unpack_from('<II',ft,8+8*i) for i in range(len(gs))]
    return [(lba,fla,o,c,e) for (lba,fla),(o,c,e) in zip(lbas,gs)]
if __name__=='__main__':
    for i,(lba,fla,o,c,e) in enumerate(gtable()): print(i,lba,hex(fla),c)
