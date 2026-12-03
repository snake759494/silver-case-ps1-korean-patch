import struct,numpy as np
def read(b):
    fl=b[4];p=8;pal=None
    if fl&8:
        cl=struct.unpack_from('<I',b,8)[0];pal=np.frombuffer(b[20:8+cl],np.uint16);p+=cl
    l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);d=b[p+12:p+l]
    if fl&3==2: v=np.frombuffer(d[:w*h*2],np.uint16).reshape(h,w)
    elif fl&3==1: idx=np.frombuffer(d[:w*2*h],np.uint8).reshape(h,w*2);v=pal[idx]
    else:
        px=np.frombuffer(d[:w*2*h],np.uint8).reshape(h,w*2);idx=np.zeros((h,w*4),np.uint8);idx[:,0::2]=px&15;idx[:,1::2]=px>>4;v=pal[idx]
    return fl,(x,y,w,h),p+12,v,pal
def rgb(v): return np.dstack([((v&31)<<3),(((v>>5)&31)<<3),(((v>>10)&31)<<3)]).astype(np.uint8)
