import struct,re
def find_table(b):
    """return (table_pos, count, base) for the string offset table"""
    best=None
    for m in re.finditer(rb'(?:[\x20-\x7e\xa1-\xdf]+\x00){3,}',b):
        P=m.start()
        # walk backwards over u32 entries
        k=P-4;vals=[]
        while k>=0:
            v=struct.unpack_from('<I',b,k)[0]
            if v>=0x10000: break
            vals.append((k,v));k-=4
        vals=vals[::-1]
        # choose start index so that base = P - first value and entries point to string starts
        for si in range(len(vals)):
            base=P-vals[si][1]
            if base<0: continue
            ok=0;n=0
            for (pos,v) in vals[si:]:
                q=base+v
                if q<len(b) and (q==P or b[q-1]==0): ok+=1
                n+=1
            if n>=3 and ok==n:
                cand=(vals[si][0],n,base)
                if best is None or n>best[1]: best=cand
                break
    return best
def strings(b):
    tp,n,base=find_table(b)
    out=[]
    for i in range(n):
        v=struct.unpack_from('<I',b,tp+4*i)[0];q=base+v;e=b.index(b'\0',q)
        out.append(b[q:e])
    return tp,n,base,out
if __name__=='__main__':
    import sys,glob
    for f in sorted(glob.glob('work/files/g*/001.bin')):
        try:
            tp,n,base,ss=strings(open(f,'rb').read())
            print(f,hex(tp),n,hex(base),[s.decode('cp932') for s in ss][:8])
        except Exception as e: print(f,'ERR',e)
