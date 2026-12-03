import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
d=Disc(sys.argv[1]);out=sys.argv[2];os.makedirs(out,exist_ok=True)
for n,l,sz,_,_ in d.walk():
    open(os.path.join(out,n.strip('/')),'wb').write(d.readfile(l,sz))
