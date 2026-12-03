"""Cheat test image: make 'new game' (#0 group 1) load group K instead. usage: jump.py SRC OUT K"""
import sys,os,struct,shutil;sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
from rawdisc import Raw
src,out,k=sys.argv[1],sys.argv[2],int(sys.argv[3])
if os.path.abspath(src)!=os.path.abspath(out): shutil.copyfile(src,out)
d=Disc(out);files={n:(l,z) for n,l,z,_,_ in d.walk()}
fl=bytearray(d.readfile(*files['/FLTBL.BIN']));ft=bytearray(d.readfile(*files['/FILETBL.BIN']))
a,b=1,k
x=struct.unpack_from('<I',fl,4*a)[0];y=struct.unpack_from('<I',fl,4*b)[0]
struct.pack_into('<I',fl,4*a,y);struct.pack_into('<I',fl,4*b,x)
pa=ft[8*(a+1):8*(a+2)];pb=ft[8*(b+1):8*(b+2)];ft[8*(a+1):8*(a+2)]=pb;ft[8*(b+1):8*(b+2)]=pa
r=Raw(out);r.write(files['/FLTBL.BIN'][0],bytes(fl));r.write(files['/FILETBL.BIN'][0],bytes(ft));r.close()
print('ok',k)
