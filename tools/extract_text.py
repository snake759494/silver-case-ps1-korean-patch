import sys,pickle,json,os;sys.path.insert(0,os.path.dirname(__file__))
from script import parse
from cmap import charmap
m=charmap();keys,occ=pickle.load(open('work/glyphs.pkl','rb'))
def rtext(g,l):
    if g==0xffff: return '　'
    if g>=0x8000: return '{N%d}'%(g-0x8000)
    return m[l[g]] if g<len(l) else '〓'
out=[]
for s,t,l in occ:
    sb=open(s,'rb').read();sc=os.path.relpath(s,'work/files').replace(chr(92),'/')
    msgs=[]
    for h,lines in parse(sb):
        L=[]
        for lh,recs in lines:
            L.append(''.join(''.join(rtext(g,l) for g in r[3]) for r in recs))
        msgs.append(L)
    out.append({'file':sc,'tim':os.path.relpath(t,'work/files').replace(chr(92),'/'),'msgs':msgs})
json.dump(out,open('work/ja.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
