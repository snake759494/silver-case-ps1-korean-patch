"""from allcase menu state: side (t/p), case index n -> start, autoplay. usage: casego.py t 1 ntaps every out.png"""
import sys,os,hashlib;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
side,n,taps,k,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
e=Emu(46700);e(cmd='load',path=os.path.abspath('work/allcase.state'))
e.tap('left' if side=='t' else 'right',4,40);e.tap('a',4,100)
for i in range(n): e.tap('down',4,40)
e.tap('a',4,300)
ims=[]
for i in range(taps):
    e.tap('a',4,int(os.environ.get('W','150')))
    if i%k==k-1: e.shot(S+'/x.png');ims.append(Image.open(S+'/x.png').convert('RGB'))
e(cmd='save',path=os.path.abspath('work/case_%s%d.state'%(side,n)))
cols=6;c=Image.new('RGB',(cols*233,((len(ims)+cols-1)//cols)*160))
for j,im in enumerate(ims): c.paste(im.resize((233,160)),((j%cols)*233,(j//cols)*160))
c.save(S+'/'+name)
