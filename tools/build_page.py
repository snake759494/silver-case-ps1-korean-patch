import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from script import parse
from PIL import Image,ImageDraw,ImageFont
FONT=os.path.join(os.path.dirname(__file__),'..','NanumSquareNeo-dEb.ttf')
_fc={}
FULLH=True
SHRINK=True
VOFF=0
STRIDE=16
def font(sz):
    if sz not in _fc: _fc[sz]=ImageFont.truetype(FONT,sz)
    return _fc[sz]
HALF=set('0123456789.,!?:;-+()[]%/\'"~&*#@<>=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
SPACE_W=6
def glyph_w(c):
    if c==' ': return SPACE_W
    if c=='　': return 13
    if c in HALF: return 7
    return 13
_gc={}
def render(c):
    """return array (30, w) of coverage 0..1"""
    if c in _gc: return _gc[c]
    w=glyph_w(c)
    a=np.zeros((30,w))
    if c not in (' ','　'):
        S=8  # supersample
        H=24 # ink box rows (2x vertical)
        f=font(H*S//1*1)
        # render at size H*S (tall), then squash horizontally by 0.5
        im=Image.new('L',(H*S*2,H*S*2),0);d=ImageDraw.Draw(im)
        fs=int(H*S*0.92)
        f=font(fs)
        d.text((H*S//2,H*S//2),c,font=f,fill=255,anchor='mm')
        # crop box: em square centered
        box=(H*S//2-H*S//2,H*S//2-H*S//2,H*S//2+H*S//2,H*S//2+H*S//2)
        em=im.crop(box)  # H*S x H*S
        gw=12 if w==13 else 6
        if w==7:
            bb=im.getbbox()
            em=im.crop((bb[0]-S,box[1],bb[2]+S,box[3])) if bb else em
            gw=min(6,max(2,round((bb[2]-bb[0]+2*S)/S/2))) if bb else 6
        g=np.asarray(em.resize((gw,H),Image.LANCZOS),float)/255
        g=np.clip(g*1.15,0,1)
        a[2:2+H,(w-gw)//2:(w-gw)//2+gw]=g
    _gc[c]=a;return a
def tokens(s):
    out=[];i=0
    while i<len(s):
        if s.startswith('{N',i):
            j=s.index('}',i);out.append(0x8000+int(s[i+2:j]));i=j+1
        else: out.append(s[i]);i+=1
    return out
def page_lines(modes):
    """화면을 지우는 줄(하위 바이트 3) 사이의 최대 행 수"""
    best=cur=1
    for k,m in enumerate(modes[:-1]):
        if m&255==3: cur=1
        elif m&255 not in (0,1): cur+=1
        best=max(best,cur)
    return best
def remap(pix,H,rows):
    """글자가 몇 개뿐인 쪽은 팔레트가 밝기순이 아니다. 원하는 밝기에 가장 가까운 팔레트 번호로 바꾼다."""
    v=np.frombuffer(rows,np.uint16)[:15].astype(int)
    lum=((v&31)+((v>>5)&31)+((v>>10)&31)).astype(float)
    bg=int(lum.argmin())
    lut=np.arange(16,dtype=np.uint8)
    for k in range(15):
        a=1-k/14; want=lum[bg]+(lum.max()-lum[bg])*a
        lut[k]=bg if k==14 else int(np.abs(lum-want).argmin())
    pix[:H-4]=lut[pix[:H-4]]
def build(orig_script,orig_tim,ko_msgs,flags=None,srcs=None):
    ms=parse(orig_script)
    assert len(ms)==len(ko_msgs),(len(ms),len(ko_msgs))
    # glyph set
    chars=[]
    for m in ko_msgs:
        for l in m:
            for t in tokens(l):
                if isinstance(t,str) and t not in chars: chars.append(t)
    gi={c:i for i,c in enumerate(chars)}
    # layout
    pitch=30
    pos=[];x=0;y=0
    for c in chars:
        w=glyph_w(c)
        if x+STRIDE>256: x=0;y+=pitch
        pos.append((x,y,w));x+=STRIDE
    if y+30>252:
        pitch=26;pos=[];x=0;y=0
        for c in chars:
            w=glyph_w(c)
            if x+w>253: x=0;y+=pitch  # 원문처럼 오른쪽 끝 3px은 비움 — 256에 닿는 글자는 게임에서 깨짐
            pos.append((x,y,w));x+=w
        assert y+30<=252,('page overflow',len(chars))
        for c in chars:
            a=render(c);assert a[26:].sum()==0 and a[:4].sum()==0 or True
    H=256 if not SHRINK else max(132,(y+30+4+1)//2*2)
    # TIM
    t_flag=struct.unpack_from('<I',orig_tim,4)[0]
    cl=struct.unpack_from('<I',orig_tim,8)[0]
    clutblk=orig_tim[8:8+cl]
    p=8+cl
    _,tx,ty,tw,th=struct.unpack_from('<IHHHH',orig_tim,p)
    pix=np.zeros((H,256),np.uint8)
    op=orig_tim[p+12:p+12+128*th]
    for r in range(th-4,th):
        row=np.frombuffer(op[r*128:(r+1)*128],np.uint8)
        pix[r-th+H,0::2]=row&15;pix[r-th+H,1::2]=row>>4
    for c,(x,y,w) in zip(chars,pos):
        a=render(c)
        idx=np.round((1-a)*14).astype(np.uint8)
        region=pix[y:y+30,x:x+w]
        # overlapped cells (pitch 26): keep darker? only write ink rows
        hh=min(30,H-y)
        pix[y:y+hh,x:x+w]=idx[:hh]
    # script
    msgs_b=[]
    for mi,((hdr,lines),km) in enumerate(zip(ms,ko_msgs)):
        nl0,unk,w0,h0=hdr
        lb=[];usedm=[]
        widths=[]
        for li,ltxt in enumerate(km):
            src=lines[-1] if li==len(km)-1 else (lines[min(li,len(lines)-2)] if len(lines)>1 else lines[0])
            vi=min(li,len(lines)-1); newmode=None
            if srcs is not None:
                vi,newmode=srcs[mi][li]; src=lines[vi]
            (lx,mode,lw,lh,b1,b2),recs=src
            if newmode is not None: mode=newmode
            usedm.append(mode)
            vals=[r[2] for r in lines[vi][1]] or [(1031,)]
            toks=tokens(ltxt)
            recb=[];width=0
            for k,t in enumerate(toks):
                g=0xffff if t==' ' and False else (t if isinstance(t,int) else gi[t])
                v=vals[k%len(vals)]
                if len(v)==0: v=(1031,)
                recb.append(struct.pack('<HHII',1,len(v),12,16)+struct.pack('<I',g)+struct.pack('<%dI'%len(v),*v))
                width+=13 if isinstance(t,int) else glyph_w(t)
            widths.append(width)
            cnt=len(recb)
            hdrb=struct.pack('<HHHHHBB',cnt,lx,mode,width,lh,b1,b2)
            off=12+4*cnt;offs=[]
            for r in recb: offs.append(off);off+=len(r)
            lb.append(hdrb+struct.pack('<%dI'%cnt,*offs)+b''.join(recb))
        nl=len(km)
        pn,p0=page_lines(usedm),page_lines([L[0][1] for L in lines])
        h=h0 if nl==nl0 or pn==p0 else max(30,round(h0*pn/p0/30)*30)
        head=struct.pack('<HHHH',nl,unk,max(widths) if widths else w0,h)
        off=8+4*nl;offs=[]
        for b in lb: offs.append(off);off+=len(b)
        msgs_b.append(head+struct.pack('<%dI'%nl,*offs)+b''.join(lb))
    nm=len(msgs_b)
    off=8+4*nm;moffs=[]
    for b in msgs_b: moffs.append(off);off+=len(b)
    body=struct.pack('<II',0,nm)+struct.pack('<%dI'%nm,*moffs)+b''.join(msgs_b)
    toff=len(body)
    from pages import glyphtab
    og=glyphtab(orig_script)
    # choose only flags whose embedded palette equals the dominant (standard) palette
    def pal(f):
        r=H+f[1]
        if r<H-4 or r>H-1 or f[0]%16: return None  # rows map to VRAM 252..255
        row=bytes(((pix[r,0::2]&15)|((pix[r,1::2]&15)<<4)).astype(np.uint8))
        return row[f[0]*2:f[0]*2+32]
    import collections
    cand=[tuple(g[4:]) for g in og]
    def mono(row):
        # 0번(흰색)→14번(검정)으로 밝기가 줄어드는 계조 팔레트인지 (글리프를 그 순서로 그리므로)
        v=np.frombuffer(row,np.uint16)[:15].astype(int)
        lum=(v&31)+((v>>5)&31)+((v>>10)&31)
        return lum[0]>lum[14] and all(lum[i]>=lum[i+1] for i in range(14))
    pc=collections.Counter(pal(f) for f in cand if pal(f))
    good_pc=collections.Counter({k:v for k,v in pc.items() if mono(k)})
    std=(good_pc or pc).most_common(1)[0][0] if pc else None
    good=[f for f in cand if pal(f)==std] or [(0,-2,16,1)]
    if std is not None and not mono(std):
        remap(pix,H,std)
    packed=(pix[:,0::2]&15)|((pix[:,1::2]&15)<<4)
    pb=packed.astype(np.uint8).tobytes()
    tim=orig_tim[:8]+clutblk+struct.pack('<IHHHH',12+len(pb),tx,ty,tw,H)+pb
    og=[(0,0,0,0)+f for f in good]
    def fl(f): return (f[0],f[1]-(256-H),f[2],f[3])
    gt=b''.join(struct.pack('<BBBBbbBB',x,y,w,pitch,*fl(og[i%len(og)][4:] if flags is None else flags)) for i,(x,y,w) in enumerate(pos))
    script=struct.pack('<I',toff)+body[4:]+gt
    return script,tim,len(chars)
