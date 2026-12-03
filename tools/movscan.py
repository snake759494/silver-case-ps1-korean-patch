import sys,json,numpy as np;sys.path.insert(0,'tools')
import movsub2 as M, mdec3 as M3, mdecimg as MI
m=json.load(open('work/movies.json'))
def scan(k,fn):
    v=m[k];w,h=v['w'],v['h'];mbw,mbh=(w+15)//16,(h+15)//16
    f=open('Silver Jiken - The Silver (Japan).bin','rb');out=[]
    for fi,(secs,info,buf) in enumerate(M.frame_sectors(f,v['start'],v['end']-v['start']+1)):
        hd,bl,br=M3.decode_frame(buf,mbw*mbh)
        img=MI.decode_image(bl,mbw*16,mbh*16,hd['qscale'])
        out.append(fn(img))
    return out
def runs(flags):
    r=[];s=None
    for i,x in enumerate(flags+[False]):
        if x and s is None: s=i
        if not x and s is not None: r.append((s,i));s=None
    return r
if __name__=='__main__':
    def f27(img):
        reg=img[176:228,56:160].astype(int);red=((reg[...,0]>150)&(reg[...,1]<90)).mean()
        nav=img[40:120,0:20].astype(int);navy=((nav[...,2]>50)&(nav[...,0]<40)&(nav[...,2]>nav[...,0]+25)).mean()
        return red,navy
    a=scan(27,f27);print('27 cap',runs([x[0]>0.03 for x in a]),'prof',runs([x[1]>0.5 for x in a]))
    def f56(img):
        g=img.mean(2)
        top=g[0:60,:].mean();bot=g[120:176,:].mean()
        q=g[60:120,40:280];black=(g<20).mean()
        mid=((q>150).mean())
        return black,mid,g[150:170,230:300].mean()
    a=scan(56,f56);json.dump(a,open('work/mov/f56.json','w'))
    print('56 black',runs([x[0]>0.85 for x in a]))
    print('56 black+mid',runs([x[0]>0.6 for x in a]))
