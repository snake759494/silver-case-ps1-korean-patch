import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
from PIL import Image
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
e=Emu(int(os.environ.get('PORT','46700')))
def sheet(actions,out='sheet.png',cols=4,sz=(320,240)):
    ims=[]
    for a in actions:
        for c in a.split(','):
            if c.startswith('w'): e.run(int(c[1:]))
            elif c: e.tap(c,4,30)
        e.shot(S+'/x.png');ims.append(Image.open(S+'/x.png').convert('RGB'))
    rows=(len(ims)+cols-1)//cols
    c=Image.new('RGB',(sz[0]*cols,sz[1]*rows))
    for i,im in enumerate(ims): c.paste(im.resize(sz),((i%cols)*sz[0],(i//cols)*sz[1]))
    c.save(S+'/'+out)
if __name__=='__main__':
    if os.environ.get('LOAD'): e(cmd='load',path=os.path.abspath(os.environ['LOAD']))
    sheet(sys.argv[1].split(';'))
    if os.environ.get('SAVE'): e(cmd='save',path=os.path.abspath(os.environ['SAVE']))
