import struct
def groups(fl):
    pos=[];i=fl.find(b'FL02')
    while i>=0: pos.append(i);i=fl.find(b'FL02',i+4)
    res=[]
    for k,o in enumerate(pos):
        end=(pos[k+1]-4) if k+1<len(pos) else len(fl)
        cnt=struct.unpack_from('<I',fl,o-4)[0]
        ents=[struct.unpack_from('<II',fl,p) for p in range(o+4,end-7,8)]
        res.append((o,cnt,ents[:cnt]))
    return res
if __name__=='__main__':
    fl=open('work/orig/FLTBL.BIN','rb').read()
    for k,(o,c,e) in enumerate(groups(fl)):
        print(k,hex(o),c,len(e),e[:2],e[-2:])
