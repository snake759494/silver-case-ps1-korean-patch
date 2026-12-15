"""Korean redraw of PC/mail UI (g20/008)."""
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from g8 import tims
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
F=lambda n,s:ImageFont.truetype(os.path.join(ROOT,n),s)
def lum(pal): return ((pal&31)*3+((pal>>5)&31)*6+((pal>>10)&31)).astype(int)
def mask(W,H,txt,font,cx,cy,pixel=False):
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    if pixel: d.fontmode='1'
    d.text((cx,cy),txt,font=font,fill=255,anchor='mm');return np.asarray(m)>110
def patch(b):
    b=bytearray(b);T=tims(bytes(b))
    def put(i,n):
        o,pp,W,h,pal,_=T[i];pk=((n[:,0::2]&15)|((n[:,1::2]&15)<<4)).astype(np.uint8).tobytes();b[pp:pp+len(pk)]=pk
    # icons
    for i,ch in enumerate('발완수작대'):
        o,pp,W,h,pal,n=T[i];n=n.copy()
        L=lum(pal);rows=n[36:62]
        bgi=int(np.bincount(n[38:62,4:28].ravel()).argmax());ink=int(np.argmin(np.where(pal==0,9999,L)))
        n[33:62,3:29]=bgi  # 33행부터: 한자 윗부분이 34~35행에 있음
        a=mask(W,h,ch,F('NanumSquareNeo-eHv.ttf',22),16,49)
        n[a]=ink;put(i,n)
    # banners
    for i,t in zip(range(6,11),('메일 발신','보낸 메일','받은 메일','모리시마 메모','채팅방으로')):
        o,pp,W,h,pal,n=T[i];n=n.copy()
        bgi=int(np.bincount(n[10:40,6:122].ravel()).argmax());L=lum(pal);ink=int(np.argmin(np.where(pal==0,9999,L)))
        n[3:45,3:125]=bgi
        sz=26
        while F('NanumSquareNeo-eHv.ttf',sz).getlength(t)>112: sz-=1
        a=mask(W,h,t,F('NanumSquareNeo-eHv.ttf',sz),64,24);n[a]=ink;put(i,n)
    # headers
    for i,ts in ((12,('수신 일시','보낸 사람','제목')),(13,('발신 일시','받는 사람','제목'))):
        o,pp,W,h,pal,n=T[i];n=n.copy()
        L=lum(pal);ink=int(np.argmax(np.where(pal==0,-1,L)))
        bgi=int(np.bincount(n.ravel()).argmax())
        for (x0,x1),t in zip(((0,56),(64,120),(128,190)),ts):
            n[2:22,x0:x1]=bgi
            a=mask(W,h,t,F('work/galmuri/Galmuri9.ttf',10),(x0+x1)//2,12,True);n[a]=ink
        put(i,n)
    return bytes(b)
def patches(): return {(20,8):patch(open(os.path.join(ROOT,'work/files/g20/008.bin'),'rb').read())}
if __name__=='__main__':
    nb=patch(open(os.path.join(ROOT,'work/files/g20/008.bin'),'rb').read())
    ims=[]
    for o,pp,W,h,pal,n in tims(nb):
        v=pal[n];ims.append(Image.fromarray(np.dstack([(v&31)<<3,((v>>5)&31)<<3,((v>>10)&31)<<3]).astype(np.uint8)))
    c=Image.new('RGB',(200,sum(i.size[1]+4 for i in ims)),(60,60,60));y=0
    for im in ims: c.paste(im,(0,y));y+=im.size[1]+4
    c.resize((600,c.size[1]*3),0).save(sys.argv[1])
