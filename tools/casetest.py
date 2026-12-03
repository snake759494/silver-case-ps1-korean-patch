import sys,subprocess,os
sys.path.insert(0,'tools')
lo,hi,val=int(sys.argv[1],16),int(sys.argv[2],16),sys.argv[3]
d=open('work/card.mcr','rb').read()[0x2000:0x4000]
mods=','.join('%x=%s'%(o,val) for o in range(lo,hi) if d[o]==0)
subprocess.run([sys.executable,'tools/cardload.py',mods,'work/m1.state'],check=True)
from emu import Emu
from PIL import Image
e=Emu(46700);e(cmd='load',path=os.path.abspath('work/m1.state'))
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
ims=[]
e.tap('left',4,40);e.tap('a',4,100)
for k in range(4):
    e.shot(S+'/x.png');ims.append(Image.open(S+'/x.png').convert('RGB'));e.tap('down',4,40)
c=Image.new('RGB',(350*4,240))
for i,im in enumerate(ims): c.paste(im.crop((0,0,350,240)),(i*350,0))
c.save(S+'/ct.png')
