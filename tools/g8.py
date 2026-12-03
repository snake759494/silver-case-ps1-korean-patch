import struct,numpy as np
def tims(b):
    offs=[0x58,0x498,0x8d8,0xd18,0x1158,0x1598,0x19d8,0x2618,0x3258,0x3e98,0x4ad8,0x5718,0x6058,0x6998,0x7698]
    out=[]
    for o in offs:
        p=o+8;cl=struct.unpack_from('<I',b,p)[0];pal=np.frombuffer(b[p+12:p+12+32],np.uint16);p+=cl
        l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);W=w*4
        px=np.frombuffer(b[p+12:p+12+W*h//2],np.uint8).reshape(h,W//2);n=np.zeros((h,W),np.uint8);n[:,0::2]=px&15;n[:,1::2]=px>>4
        out.append((o,p+12,W,h,pal,n))
    return out
