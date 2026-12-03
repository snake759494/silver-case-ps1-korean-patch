import struct,os,sys;sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
from fl import groups
class Tables:
    """holds FLTBL.BIN bytes and per-group header sectors"""
    def __init__(s,binpath):
        s.d=Disc(binpath)
        s.files={n:(l,z) for n,l,z,_,_ in s.d.walk()}
        l,z=s.files['/FLTBL.BIN'];s.fl=bytearray(s.d.readfile(l,z))
        s.gs=groups(bytes(s.fl))
        ft=s.d.readfile(*s.files['/FILETBL.BIN'])
        s.glba=[struct.unpack_from('<I',ft,8+8*i)[0] for i in range(len(s.gs))]
        import json
        real=json.load(open(os.path.join(os.path.dirname(__file__),'..','work','glba.json')))
        for k,v in real.items(): s.glba[int(k)]=v
        s.gnext={}
        order=sorted(set(real.values()))
        for k,v in real.items():
            nx=[o for o in order if o>v]
            s.gnext[int(k)]=nx[0] if nx else None
        s.hdr={}
    def entries(s,g):
        o,c,e=s.gs[g];return [struct.unpack_from('<II',s.fl,o+4+8*i) for i in range(len(e))]
    def set(s,g,i,sector,size):
        o,c,e=s.gs[g];struct.pack_into('<II',s.fl,o+4+8*i,sector,size)
    def header_sector(s,g):
        """group header: count + FL02 + entries, located at group lba"""
        o,c,e=s.gs[g]
        blob=bytes(s.fl[o-4:o+4+8*len(e)])
        lba=s.glba[g]
        cur=bytearray(s.d.read(lba,(len(blob)+2047)//2048))
        assert cur[:8]==blob[:8],(g,cur[:8].hex(),blob[:8].hex())
        cur[:len(blob)]=blob
        return lba,bytes(cur)
