"""Character-name records in chapter x01 files: rewrite in place with Hangul syllables
encoded as single-byte codes 0xA6..0xDF, whose glyphs are redrawn in the menu font (g20/009)."""
import re,struct,os,sys
KO={'ﾅﾚｰｼｮﾝ':'---','ｹｲｶﾝ':'경관','ｹｲｶﾝA':'경관A','ｹｲｶﾝB':'경관B','ｺﾄﾞﾓ':'아이','ｺﾄﾞﾓA':'아이A','ｺﾄﾞﾓB':'아이B','ｺﾄﾞﾓC':'아이C',
'ｵﾝﾅ':'여자','ﾆﾝｷﾞｮｳ':'인형','ｶﾝｼｷ':'조사','ｴｷｽﾄﾗ':'주민','ｳｹﾂｹ':'접수','ｹｲｼﾞ':'형사','ﾊﾝﾆﾝ':'범인','ﾏﾏ':'마마',
'ｺｳｼ':'코치','ﾅｶﾏ':'나카마','ｼｮｳｼﾞｮ':'여자아이','ｺﾛｼﾔ':'살인자','ﾊﾞｰﾃﾝﾀﾞｰ':'바텐더','ﾊﾞｰﾃﾝ':'바텐더','ﾊﾞｰｻﾝ':'노인','ﾊﾞｱｻﾝ':'노인',
'ﾛｳｼﾞﾝ':'노인','ﾘｮｳ':'료','ﾕｳ':'유','ｱﾔﾒ':'아야메','ｲﾉﾏﾀ':'이노마타','ｴﾘｶ':'에리카','ｴﾝｻﾞﾜ':'엔자와','ｶﾑｲ':'카무이','ｶﾜﾊﾞﾀ':'카와바타',
'ｷﾝｼﾞｮｳ':'킨조','ｸｻﾋﾞ':'쿠사비','ｺｳｲﾁ':'코이치','ｺｳｻｶ':'코사카','ｺﾄﾌﾞｷ':'코토부키','ｻｶｸﾞﾁ':'사카구치','ｻｶﾓﾄ':'사카모토','ｻｸﾗ':'사쿠라',
'ｽﾐｵ':'스미오','ﾀﾁﾊﾞﾅ':'타치바나','ﾅｶﾃｶﾞﾜ':'나카테가와','ﾅﾂﾒ':'나츠메','ﾊﾁｽｶ':'하치스카','ﾋｶﾙ':'히카루','ﾌﾕｷ':'후유키','ﾌﾙﾔ':'후루야',
'ﾐｺｼﾊﾞ':'미코시바','ﾐｿﾞｸﾞﾁ':'미조구치','ﾑﾅｶﾀ':'무나카타','ﾓﾘｶﾜ':'모리카와','ﾓﾘｼﾏ':'모리시마','ﾕｷﾑﾗ':'유키무라','ﾄﾘｼﾏﾘﾔｸ':'이사'}
def name_ko(t):
    if chr(92) in t: return chr(92).join(name_ko(x) for x in t.split(chr(92)))
    if t in KO: return KO[t]
    m=re.match(r'^(.*?)([A-G])$',t)
    if m and m.group(1) in KO: return KO[m.group(1)]+m.group(2)
    m=re.match(r'^(\d+)ｼﾞｭｳﾆﾝ$',t)
    if m: return m.group(1)+'주민'
    raise KeyError(t)
REC=re.compile(rb'\x24\x00\x00\x00(.)\x00\x00\x00.{8}(.)\x00\x00\x00([0-9\xa1-\xdf][\x20-\x7e\xa1-\xdf]*)\x00',re.S)
def syllables():
    s=[]
    for v in KO.values():
        for c in v:
            if '가'<=c<='힣' and c not in s: s.append(c)
    s+=[c for c in '주민' if c not in s]
    return s
SYL=syllables()
CODES=[0xA6]+list(range(0xA7,0xB0))+list(range(0xB1,0xDE))
assert len(SYL)<=len(CODES),len(SYL)
CMAP={c:CODES[i] for i,c in enumerate(SYL)}
def enc(t):
    return bytes(CMAP[c] if c in CMAP else ord(c) for c in t)
def patch(b):
    b=bytearray(b);out=[]
    for m in REC.finditer(bytes(b)):
        raw=m.group(3);t=raw.decode('cp932');ko=name_ko(t);e=enc(ko)
        assert len(e)<=len(raw),(t,ko)
        p=m.start(3);b[p:p+len(raw)]=e.ljust(len(raw),b'\0');out.append((t,ko))
    return (bytes(b) if out else None),out
if __name__=='__main__':
    import glob
    print(len(SYL),''.join(SYL))
    for f in sorted(glob.glob('work/files/g*/001.bin')):
        nb,o=patch(open(f,'rb').read())
        if o: print(f,o)

def cell(code):
    if 0xB1<=code<=0xC7: return 96+code-0xB1
    if 0xC8<=code<=0xDC: return 120+code-0xC8
    if code==0xA6: return 141
    if code==0xDD: return 142
    if 0xA7<=code<=0xAF: return 144+code-0xA7
    raise ValueError(code)
def font_patch(b, bg=0, ink=7, sh=4, off=0x6c):
    """redraw syllable glyphs in menu font TIM (g20/009 @0x6c, 192x112 4bpp, 8x16 cells)."""
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    b=bytearray(b);p=off+8;p+=struct.unpack_from('<I',b,p)[0]
    l,x,y,w,h=struct.unpack_from('<IHHHH',b,p);W=w*4;pp=p+12
    px=np.frombuffer(bytes(b[pp:pp+W*h//2]),np.uint8).reshape(h,W//2)
    n=np.zeros((h,W),np.uint8);n[:,0::2]=px&15;n[:,1::2]=px>>4
    root=os.path.join(os.path.dirname(__file__),'..')
    f=ImageFont.truetype(os.path.join(root,'work','galmuri','Galmuri7.ttf'),8)
    for ch,code in CMAP.items():
        c=cell(code);r,col=divmod(c,24)
        im=Image.new('L',(16,16),0);d=ImageDraw.Draw(im);d.fontmode='1';d.text((0,0),ch,font=f,fill=255)
        a=np.asarray(im.crop((0,1,8,8)))>0
        a=np.repeat(a,2,axis=0)
        g=np.full((16,8),bg,np.uint8);m=np.zeros((16,8),bool);m[1:15]=a;g[m]=ink
        sd=np.zeros_like(m);sd[1:,1:]=m[:-1,:-1];g[sd&~m]=sh
        n[r*16:r*16+16,col*8:col*8+8]=g
    pk=((n[:,0::2]&15)|((n[:,1::2]&15)<<4)).astype(np.uint8).tobytes()
    b[pp:pp+len(pk)]=pk
    return bytes(b)

def width_patch(b):
    """g00/001: per-code glyph table (u,v,w,h) relative to the menu font page."""
    b=bytearray(b);o=0x390d8
    for code in CODES:
        c=cell(code);r,col=divmod(c,24)
        assert b[o+4*code+3]==0x10,(hex(code),b[o+4*code:o+4*code+4].hex())
        b[o+4*code:o+4*code+4]=bytes([col*8,r*16,8,16])
    return bytes(b)

# 나침반 조사 대상 이름(20바이트 레코드: id, 0x0b, 17바이트 이름) — g06에만 반각 가나로 남아 있어 영문으로 바꾼다
LABELS = {'ｺﾝﾄﾛｰﾙﾊﾟﾈﾙ': 'CONTROL PANEL', 'ﾎﾞﾋｮｳ': 'GRAVE', 'ﾎﾞｳｴﾝｷｮｳ': 'TELESCOPE'}
def label_patches(files):
    import glob
    out = {}
    for f in sorted(glob.glob(os.path.join(files, 'g06', '*.bin'))):
        b = bytearray(open(f, 'rb').read()); n = 0
        for ja, en in LABELS.items():
            k = b'\x0b' + ja.encode('cp932') + b'\x00'
            p = b.find(k)
            while p >= 0:
                assert b[p + 1:p + 18].rstrip(b'\x00') == ja.encode('cp932')
                b[p + 1:p + 18] = en.encode('ascii').ljust(17, b'\x00'); n += 1
                p = b.find(k, p + 1)
        if n: out[(6, int(os.path.basename(f)[:3]))] = bytes(b)
    return out
