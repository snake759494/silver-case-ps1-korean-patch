import struct,sys
from PIL import Image
def load(b):
    flag=struct.unpack_from('<I',b,4)[0];p=8;clut=None
    bpp=flag&3
    if flag&8:
        l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);clut=b[p+12:p+l];p+=l
    l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);px=b[p+12:p+l]
    W=w*(4 if bpp==0 else 2 if bpp==1 else 1)
    return dict(bpp=bpp,clut=clut,x=x,y=y,w=w,h=h,W=W,px=px,pxoff=p+12)
def img(t,cl=0):
    pal=[]
    c=t['clut'][cl*32:cl*32+32]
    for i in range(16):
        v=struct.unpack_from('<H',c,i*2)[0];pal.append(((v&31)<<3,((v>>5)&31)<<3,((v>>10)&31)<<3))
    im=Image.new('RGB',(t['W'],t['h']))
    px=t['px']
    data=[]
    for byte in px:
        data.append(pal[byte&15]);data.append(pal[byte>>4])
    im.putdata(data[:t['W']*t['h']]);return im
if __name__=='__main__':
    t=load(open(sys.argv[1],'rb').read());print({k:v for k,v in t.items() if k not in('px','clut')},len(t['clut']))
    img(t).save(sys.argv[2])
