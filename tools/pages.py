import os,glob,struct
def pairs():
    out=[]
    for gd in sorted(glob.glob('work/files/g*')):
        fs=sorted(glob.glob(gd+'/*.bin'))
        for i,f in enumerate(fs):
            if os.path.getsize(f)==32832 and i>0:
                out.append((fs[i-1],f))
    return out
def glyphtab(sb):
    off=struct.unpack_from('<I',sb,0)[0]
    return [struct.unpack_from('<BBBBbbBB',sb,p) for p in range(off,len(sb)-7,8)]
if __name__=='__main__':
    ps=pairs();print(len(ps))
    import collections
    bad=0;tot=0
    for s,t in ps:
        sb=open(s,'rb').read()
        off=struct.unpack_from('<I',sb,0)[0]
        if off>len(sb) or (len(sb)-off)%8: bad+=1;print('bad',s,off,len(sb));continue
        g=glyphtab(sb);tot+=len(g)
    print(bad,tot)
