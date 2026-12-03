import sys,os,json,re;sys.path.insert(0,os.path.dirname(__file__))
from script import parse
d=json.load(open('work/ja.json',encoding='utf8'))
chunks=[];cur=[];size=0;curg=None
def flush():
    global cur,size
    if cur: chunks.append(cur);cur=[];size=0
for p in d:
    g=p['file'].split('/')[0]
    if g!=curg: flush();curg=g
    ms=parse(open('work/files/'+p['file'],'rb').read())
    items=[]
    for (h,lines),m in zip(ms,p['msgs']):
        wmax=max(L[0][2] for L in lines) if lines else 0
        items.append({'ja':[re.sub(r'\{N0\}\{N1\}\{N2\}\{N3\}','{NAME}',l) for l in m],'max':max(1,wmax//13)})
    n=sum(len(l) for m in p['msgs'] for l in m)
    if size+n>9000: flush()
    cur.append({'id':p['file'],'msgs':items});size+=n
flush()
os.makedirs('work/tr/in',exist_ok=True)
for i,c in enumerate(chunks):
    json.dump(c,open('work/tr/in/c%02d.json'%i,'w',encoding='utf8'),ensure_ascii=False,indent=1)
    print(i,c[0]['id'],c[-1]['id'],sum(len(l) for p in c for m in p['msgs'] for l in m['ja']))
