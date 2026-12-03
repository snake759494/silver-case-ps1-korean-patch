"""Replace katakana slots of the name-entry font (g13/004) with Hangul syllables (Galmuri11 Bold)."""
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
SYL=list('김이박최정강조윤장임')+list('한오서신권황안송유홍전고문양손')+list('배백허남심노하곽성차주우구민나진')+list('지원현수영호준희은혜경연재태상철')
CODES=list(range(0xA6,0xB0))+list(range(0xB1,0xC0))+list(range(0xC0,0xD0))+list(range(0xD0,0xE0))
assert len(SYL)==len(CODES)==57,(len(SYL),len(CODES))
def patch(b):
    hdr=b[:8];t=bytearray(b[8:])
    cl=struct.unpack_from('<I',t,8)[0];p=8+cl
    l,x,y,w,h=struct.unpack_from('<IHHHH',t,p);W=w*4
    px=np.frombuffer(bytes(t[p+12:p+12+W*h//2]),np.uint8)
    n=np.zeros(W*h,np.uint8);n[0::2]=px&15;n[1::2]=px>>4;n=n.reshape(h,W)
    f=ImageFont.truetype(os.path.join(ROOT,'work','galmuri','Galmuri11-Bold.ttf'),12)
    for s,c in zip(SYL,CODES):
        r=(c-0xA0)//16+1;col=(c-0xA0)%16
        x0,y0=col*15,r*18
        n[y0:y0+18,x0:x0+15]=0
        im=Image.new('L',(15,18),0);d=ImageDraw.Draw(im)
        d.text((7,9),s,font=f,fill=255,anchor='mm')
        a=np.asarray(im)>127
        sh=np.zeros_like(a);sh[1:,1:]=a[:-1,:-1]
        cell=np.where(a,2,np.where(sh,1,0)).astype(np.uint8)
        n[y0:y0+18,x0:x0+15]=cell
    pk=((n[:,0::2]&15)|((n[:,1::2]&15)<<4)).astype(np.uint8).tobytes()
    t[p+12:p+12+len(pk)]=pk
    return hdr+bytes(t)
if __name__=='__main__':
    b=open(os.path.join(ROOT,'work/files/g13/004.bin'),'rb').read()
    nb=patch(b);assert len(nb)==len(b)
    S=sys.argv[1] if len(sys.argv)>1 else None
    if S:
        from tim import load,img
        t=load(nb[8:]);im=img(t);im.resize((im.size[0]*4,im.size[1]*4),0).save(S)
