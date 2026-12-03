import sys,os,struct,hashlib,pickle,collections
sys.path.insert(0,os.path.dirname(__file__))
from pages import pairs,glyphtab
from tim import load
def cell(t,u,v,w,h):
    px=t['px'];W=t['W'];rows=[]
    for y in range(v,v+h):
        r=bytearray()
        for x in range(u,u+w):
            b=px[(y*W+x)//2];r.append((b>>4) if x&1 else b&15)
        rows.append(bytes(r))
    return b''.join(rows)
if __name__=='__main__':
    uniq={};occ=[];sizes=collections.Counter()
    for s,tf in pairs():
        sb=open(s,'rb').read();off=struct.unpack_from('<I',sb,0)[0]
        if off>len(sb) or (len(sb)-off)%8: continue
        t=load(open(tf,'rb').read())
        lst=[]
        for g in glyphtab(sb):
            u,v,w,h=g[:4];sizes[(w,h)]+=1
            key=(w,h,cell(t,u,v,w,h))
            k=uniq.setdefault(key,len(uniq));lst.append(k)
        occ.append((s,tf,lst))
    print(len(uniq),sizes.most_common(10))
    pickle.dump((list(uniq.keys()),occ),open('work/glyphs.pkl','wb'))
