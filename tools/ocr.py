import sys,os,pickle,numpy as np
from PIL import Image,ImageDraw,ImageFont
keys,occ=pickle.load(open('work/glyphs.pkl','rb'))
def garr(k):
    w,h,b=k;a=np.frombuffer(b,np.uint8).reshape(h,w).astype(float)
    return np.clip((14-a)/14,0,1)
# candidate chars
cands=[]
for hi in list(range(0x81,0xa0))+list(range(0xe0,0xeb)):
    for lo in range(0x40,0xfd):
        try:
            c=bytes([hi,lo]).decode('cp932')
            if len(c)==1 and c not in cands: cands.append(c)
        except: pass
FONT='C:/Windows/Fonts/YuGothB.ttc'
def render(c,size,sy,dx,dy,w=13,h=30,wt=b'Regular'):
    f=ImageFont.truetype(FONT,size);f.set_variation_by_name(wt)
    big=Image.new('L',(w*4,h*4//1),0);d=ImageDraw.Draw(big)
    # render at 4x horizontally, then scale
    f4=ImageFont.truetype(FONT,int(size*4))
    im=Image.new('L',(w*4,int(h*4/sy)+8),0);d=ImageDraw.Draw(im)
    d.text((dx*4,dy*4/sy),c,font=f4,fill=255)
    im=im.resize((w,h),Image.BOX) if False else im.resize((w,int(im.size[1]*sy/4)),Image.BOX)
    a=np.zeros((h,w));s=np.asarray(im,float)[:h]/255;a[:s.shape[0]]=s;return a
def norm(a):
    a=a-a.mean();n=np.linalg.norm(a);return a/n if n>0 else a
def renderset(chars,size,sy,dx,dy,wt=b'Regular',w=13):
    f4=ImageFont.truetype(FONT,int(size*4))
    out=[]
    for c in chars:
        im=Image.new('L',(w*4,int(30*4/sy)+8),0);d=ImageDraw.Draw(im)
        d.text((dx*4,dy*4/sy),c,font=f4,fill=255)
        im=im.resize((w,int(im.size[1]*sy/4)),Image.BOX)
        a=np.zeros((30,w));s=np.asarray(im,float)[:30]/255;a[:s.shape[0]]=s;out.append(a)
    return out
from scipy.ndimage import gaussian_filter,shift as nshift
def prep(a,bl=0.7): return norm(gaussian_filter(a,bl)).ravel()
def shifts(a,sx=(-1,0,1),sy=(-2,-1,0,1,2)):
    return [np.roll(np.roll(a,y,0),x,1) for x in sx for y in sy]
