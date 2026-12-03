import struct
def parse(sb):
    toff,nm=struct.unpack_from('<II',sb,0)
    moffs=struct.unpack_from('<%dI'%nm,sb,8)
    msgs=[]
    for mo in moffs:
        nl,unk,w,h=struct.unpack_from('<HHHH',sb,mo)
        loffs=struct.unpack_from('<%dI'%nl,sb,mo+8)
        lines=[]
        for lo in loffs:
            p=mo+lo
            cnt,lx=struct.unpack_from('<HH',sb,p)
            lh=struct.unpack_from('<HHHBB',sb,p+4)
            roffs=struct.unpack_from('<%dI'%cnt,sb,p+12)
            recs=[]
            for ro in roffs:
                q=p+ro
                typ,n,oa,ob=struct.unpack_from('<HHII',sb,q)
                g=struct.unpack_from('<%dI'%typ,sb,q+oa)
                vals=struct.unpack_from('<%dI'%n,sb,q+ob)
                recs.append((typ,g[0],vals,g))
            lines.append(((lx,)+lh,recs))
        msgs.append(((nl,unk,w,h),lines))
    return msgs
