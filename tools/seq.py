"""LOAD=state python tools/seq.py "act;act;..." out.png [SAVE=state]  act: comma list of btn / wN"""
import sys,os;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
e=Emu(46700)
if os.environ.get('LOAD'): e(cmd='load',path=os.path.abspath(os.environ['LOAD']))
ims=[]
for a in sys.argv[1].split(';'):
    for c in a.split(','):
        if not c: continue
        if c.startswith('w'): e.run(int(c[1:]))
        else: e.tap(c,4,30)
    e.shot(S+'/x.png');ims.append(Image.open(S+'/x.png').convert('RGB'))
cols=4;c=Image.new('RGB',(320*cols,240*((len(ims)+cols-1)//cols)))
for i,im in enumerate(ims): c.paste(im.resize((320,240)),((i%cols)*320,(i//cols)*240))
c.save(S+'/'+(sys.argv[2] if len(sys.argv)>2 else 'seq.png'))
if os.environ.get('SAVE'): e(cmd='save',path=os.path.abspath(os.environ['SAVE']))
