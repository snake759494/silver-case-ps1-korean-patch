import sys,json;sys.path.insert(0,'tools')
from ocr import *
res={}
def run(ws,chars,size,sy,dx,dy):
    idx=[i for i,k in enumerate(keys) if k[0] in ws]
    rs=renderset(chars,size,sy,dx,dy,w=ws[0])
    for i in idx:
        k=keys[i]
    R=np.array([[prep(s) for s in shifts(a)] for a in rs])
    for i in idx:
        k=keys[i];a=garr(k)
        if k[0]!=ws[0]:
            b=np.zeros((30,ws[0]));b[:min(30,a.shape[0]),:min(ws[0],a.shape[1])]=a[:30,:ws[0]];a=b
        if a.sum()<0.5: res[i]=[(' ',1.0)];continue
        g=prep(a);sc=np.einsum('d,nsd->ns',g,R).max(1)
        o=np.argsort(-sc)[:5];new=[(chars[j],float(sc[j])) for j in o]
        old=res.get(i,[])
        m={};[m.__setitem__(c,max(m.get(c,0),v)) for c,v in old+new]
        res[i]=sorted(m.items(),key=lambda x:-x[1])[:5]
import ocr
for F in ['C:/Windows/Fonts/YuGothB.ttc','C:/Windows/Fonts/msgothic.ttc']:
    ocr.FONT=F;run([13,12,8],cands,12,2.0,0,2)
asc=[chr(c) for c in range(33,127)]+[chr(c) for c in range(0xff61,0xffa0)]
run([7],asc,12,2.0,0,2)
json.dump(res,open('work/ocr.json','w',encoding='utf8'),ensure_ascii=False)
