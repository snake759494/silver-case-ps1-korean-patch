import sys,json,pickle,numpy as np
from PIL import Image,ImageDraw
keys,occ=pickle.load(open('work/glyphs.pkl','rb'));order=json.load(open('work/order.json'))
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
ids=[int(x) for x in sys.argv[1:]]
im=Image.new('RGB',(len(ids)*110,140),'white');d=ImageDraw.Draw(im)
for j,n in enumerate(ids):
    w,h,b=keys[order[n]];a=np.frombuffer(b,np.uint8).reshape(h,w)
    g=Image.fromarray((255-np.clip(14-a.astype(int),0,14)*255//14).astype(np.uint8)).resize((w*7,h*7//2),Image.LANCZOS)
    im.paste(g,(j*110+5,5));d.text((j*110+5,125),str(n),fill='red')
im.save(S+'/zoom.png')
