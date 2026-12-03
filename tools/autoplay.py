"""tap A repeatedly, save a sheet every K taps. usage: autoplay.py load.state save.state ntaps k sheetname"""
import sys,os,hashlib;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
e=Emu(46700)
ld,sv,n,k,name=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
btn=os.environ.get('BTN','a')
if ld!='-': e(cmd='load',path=os.path.abspath(ld))
ims=[];same=0;prev=None
for i in range(n):
    e.tap(btn,4,int(os.environ.get('W','150')))
    if i%k==k-1:
        e.shot(S+'/x.png');im=Image.open(S+'/x.png').convert('RGB');ims.append(im)
        h=hashlib.md5(im.tobytes()).hexdigest();same=same+1 if h==prev else 0;prev=h
e(cmd='save',path=os.path.abspath(sv))
cols=6;c=Image.new('RGB',(cols*233,((len(ims)+cols-1)//cols)*160))
for j,im in enumerate(ims): c.paste(im.resize((233,160)),((j%cols)*233,(j//cols)*160))
c.save(S+'/'+name);print('stuck' if same>=3 else 'ok')
