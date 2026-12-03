"""Add small Korean title '실버 사건' above 'The Silver' logo on title screen (g21/020, 4bpp)."""
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def patch(b):
    b=bytearray(b);cl=struct.unpack_from('<I',b,8)[0]
    pal=np.frombuffer(bytes(b[20:8+cl]),np.uint16)[:16]
    p=8+cl;l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);W=w*4;pp=p+12
    px=np.frombuffer(bytes(b[pp:pp+W*h//2]),np.uint8).reshape(h,W//2)
    n=np.zeros((h,W),np.uint8);n[:,0::2]=px&15;n[:,1::2]=px>>4
    lum=((pal&31)+((pal>>5)&31)+((pal>>10)&31)).astype(int)
    lum[pal==0]=999  # transparent
    white=int(np.argmax(np.where(pal==0,-1,lum)));dark=int(np.argmin(lum))
    f=ImageFont.truetype(os.path.join(ROOT,'SeoulHangangB.ttf'),15)
    m=Image.new('L',(W,h),0);d=ImageDraw.Draw(m)
    d.text((24,73),'실버 사건',font=f,fill=255)
    a=np.asarray(m)>110
    o=np.zeros_like(a)
    for dy in (-1,0,1):
        for dx in (-1,0,1): o|=np.roll(np.roll(a,dy,0),dx,1)
    n[o&~a]=dark;n[a]=white
    pk=((n[:,0::2]&15)|((n[:,1::2]&15)<<4)).astype(np.uint8).tobytes()
    b[pp:pp+len(pk)]=pk
    return bytes(b),pal,white,dark
def patches():
    return {(21,20):patch(open(os.path.join(ROOT,'work/files/g21/020.bin'),'rb').read())[0]}
if __name__=='__main__':
    nb,pal,wi,dk=patch(open(os.path.join(ROOT,'work/files/g21/020.bin'),'rb').read())
    print([hex(v) for v in pal],wi,dk)
    from timrgb import read,rgb
    fl,r,p,v,_=read(nb);Image.fromarray(rgb(v)).crop((0,40,200,140)).resize((600,300),Image.NEAREST).save(sys.argv[1])
