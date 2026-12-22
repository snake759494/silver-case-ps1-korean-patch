"""PC mail list rows (192x24 TIMs): redraw Japanese sender / subject in Korean."""
import numpy as np
from imgko import edit

SND = {'E': '유카와 에리카', 'D': '데일리 메일진', 'W': '주간 메일진', 'SL': '슬래시',
       'M': '모리시마 미사오', 'T': '모리시마 토키오', 'Y': '유'}
ROWS = [
    ('g07/387.bin', 0x30, None, 'Re.연락 바람'),
    ('g07/387.bin', 0x970, None, 'Re.계약 사항'),
    ('g07/387.bin', 0x12b0, None, '두잉 잇 투 데스'),
    ('g07/387.bin', 0x1bf0, None, 'Re.연락 사항'),
    ('g07/387.bin', 0x2530, None, '리킨 스틱'),
    ('g07/387.bin', 0x37b0, None, '트라이 미'),
    ('g07/387.bin', 0x40f0, 'E', 'Re.잠깐 얘기 안 할래?'),
    ('g07/387.bin', 0x4a30, None, '잇츠 어 맨즈 월드'),
    ('g07/387.bin', 0x5370, 'E', '아야메란 여자'),
    ('g07/387.bin', 0x5cb0, None, 'Re.절친으로부터'),
    ('g07/388.bin', 0x68, None, '절친으로부터'),
    ('g07/388.bin', 0x9a8, 'D', None),
    ('g07/388.bin', 0x12e8, 'W', None),
    ('g07/388.bin', 0x1c28, None, '계약 사항'),
    ('g07/388.bin', 0x2568, None, '연락 바람'),
    ('g07/388.bin', 0x2ea8, 'D', None),
    ('g07/388.bin', 0x37e8, None, '뉴스 속보'),
    ('g07/388.bin', 0x4128, 'E', '천재 열혈 라이터님'),
    ('g07/388.bin', 0x4a68, 'E', '추신'),
    ('g07/388.bin', 0x53a8, 'D', None),
    ('g07/388.bin', 0x5ce8, None, '연락 사항'),
    ('g07/388.bin', 0x6628, 'D', None),
    ('g07/388.bin', 0x6f68, 'E', '살아 있어?'),
    ('g07/388.bin', 0x78a8, 'D', None),
    ('g07/388.bin', 0x81e8, None, '뉴스 속보'),
    ('g07/388.bin', 0x8b28, 'D', None),
    ('g07/388.bin', 0x9468, None, '연락 바람'),
    ('g07/388.bin', 0x9da8, 'E', 'Re.아야메란 여자'),
    ('g07/388.bin', 0xa6e8, None, '뉴스 속보'),
    ('g07/388.bin', 0xb028, 'D', None),
    ('g07/388.bin', 0xb968, 'D', None),
    ('g07/388.bin', 0xc2a8, 'W', None),
    ('g07/388.bin', 0xcbe8, 'D', None),
    ('g07/388.bin', 0xd528, None, '뉴스 속보'),
    ('g07/388.bin', 0xde68, 'E', '잠깐 얘기 안 할래?'),
    ('g08/253.bin', 0x20, None, 'Re.연락 바람'),
    ('g08/253.bin', 0x960, 'E', '요즘 어때'),
    ('g08/253.bin', 0x2520, 'E', 'Re.코이치 군'),
    ('g08/253.bin', 0x2e60, 'E', 'Re.코이치 군'),
    ('g08/253.bin', 0x37a0, 'SL', '「박쥐」에 대해'),
    ('g08/254.bin', 0x40, 'D', None),
    ('g08/254.bin', 0x980, 'W', None),
    ('g08/254.bin', 0x12c0, 'D', None),
    ('g08/254.bin', 0x1c00, None, '연락 바람'),
    ('g08/254.bin', 0x2540, 'D', None),
    ('g08/254.bin', 0x2e80, 'E', '그럭저럭'),
    ('g08/254.bin', 0x37c0, 'D', None),
    ('g08/254.bin', 0x4100, 'E', '코이치 군'),
    ('g08/254.bin', 0x4a40, 'D', None),
    ('g08/254.bin', 0x5380, 'E', '코이치 군'),
    ('g08/254.bin', 0x6600, 'D', None),
    ('g08/254.bin', 0x6f40, 'E', '코이치 군'),
    ('g08/254.bin', 0x7880, 'D', None),
    ('g08/254.bin', 0x81c0, None, '연락 바람'),
    ('g09/470.bin', 0x2c, None, '헬로, CQCQ'),
    ('g09/470.bin', 0x96c, 'E', '저스트 게싱'),
    ('g09/470.bin', 0x12ac, None, '겟 잇 온'),
    ('g09/470.bin', 0x1bec, None, '하나 풀었다'),
    ('g09/470.bin', 0x252c, 'E', '박쥐라는 건'),
    ('g09/470.bin', 0x2e6c, None, '이걸로 전부'),
    ('g09/470.bin', 0x37ac, None, 'Re.보고하라'),
    ('g09/470.bin', 0x40ec, None, 'Re.최후통첩'),
    ('g09/470.bin', 0x4a2c, 'E', 'Re.후속 보도'),
    ('g09/470.bin', 0x536c, 'E', '마지막 수수께끼'),
    ('g09/471.bin', 0x94, 'SL', '박쥐 알아냈지롱'),
    ('g09/471.bin', 0x9d4, 'D', None),
    ('g09/471.bin', 0x1314, 'W', None),
    ('g09/471.bin', 0x1c54, 'D', None),
    ('g09/471.bin', 0x2ed4, 'E', 'Re.저스트 게싱'),
    ('g09/471.bin', 0x3814, None, '조사 요망'),
    ('g09/471.bin', 0x4a94, 'D', None),
    ('g09/471.bin', 0x53d4, None, '뉴스 속보'),
    ('g09/471.bin', 0x5d14, 'D', None),
    ('g09/471.bin', 0x6f94, 'E', '연락 줘'),
    ('g09/471.bin', 0x78d4, None, '보고하라'),
    ('g09/471.bin', 0x8214, 'D', None),
    ('g09/471.bin', 0x8b54, 'E', '노인을 만났어'),
    ('g09/471.bin', 0x9494, None, '뉴스 속보'),
    ('g09/471.bin', 0x9dd4, 'D', None),
    ('g09/471.bin', 0xa714, 'E', '소문'),
    ('g09/471.bin', 0xb054, None, 'FESTA에 어서 와'),
    ('g09/471.bin', 0xb994, 'D', None),
    ('g09/471.bin', 0xc2d4, None, '경고'),
    ('g09/471.bin', 0xcc14, 'D', None),
    ('g09/471.bin', 0xd554, 'W', None),
    ('g09/471.bin', 0xde94, None, '최후통첩'),
    ('g09/471.bin', 0xe7d4, 'D', None),
    ('g09/471.bin', 0xf114, None, '뉴스 속보'),
    ('g09/471.bin', 0xfa54, 'E', '후속 보도'),
    ('g09/471.bin', 0x10cd4, 'D', None),
    ('g09/471.bin', 0x11614, 'E', '부탁'),
    ('g09/471.bin', 0x11f54, 'W', None),
    ('g09/471.bin', 0x12894, 'D', None),
    ('g09/471.bin', 0x131d4, None, '뉴스 속보'),
    ('g09/471.bin', 0x13b14, 'D', None),
    ('g09/471.bin', 0x14454, None, '뉴스 속보'),
    ('g10/389.bin', 0x974, 'SL', '「박쥐」에 대해'),
    ('g10/389.bin', 0x12b4, 'E', '시시한 이야기'),
    ('g10/389.bin', 0x1bf4, 'M', 'Re.엄마가'),
    ('g10/389.bin', 0x2534, 'SL', 'Re.박쥐 통신^2'),
    ('g10/389.bin', 0x2e74, 'E', '잡담'),
    ('g10/389.bin', 0x37b4, 'SL', '급함'),
    ('g10/389.bin', 0x40f4, 'SL', '급하다'),
    ('g10/389.bin', 0x4a34, None, '정보가 필요하다'),
    ('g10/389.bin', 0x5374, 'E', 'Re^2.잡담'),
    ('g10/389.bin', 0x5cb4, 'E', '아무튼'),
    ('g10/389.bin', 0x65f4, 'E', '알았어'),
    ('g10/390.bin', 0x60, 'Y', '찾았다'),
    ('g10/390.bin', 0x9a0, 'D', None),
    ('g10/390.bin', 0x12e0, None, '카무이넷'),
    ('g10/390.bin', 0x1c20, 'D', None),
    ('g10/390.bin', 0x2560, 'M', '엄마가'),
    ('g10/390.bin', 0x37e0, 'SL', 'Re.「박쥐」에 대해'),
    ('g10/390.bin', 0x4120, 'D', None),
    ('g10/390.bin', 0x4a60, 'SL', '박쥐 통신'),
    ('g10/390.bin', 0x53a0, 'D', None),
    ('g10/390.bin', 0x5ce0, 'SL', '박쥐 통신^2'),
    ('g10/390.bin', 0x6620, 'D', None),
    ('g10/390.bin', 0x6f60, 'E', 'Re.시시한 이야기'),
    ('g10/390.bin', 0x78a0, 'D', None),
    ('g10/390.bin', 0x8b20, 'D', None),
    ('g10/390.bin', 0x9460, 'W', None),
    ('g10/390.bin', 0xa6e0, 'E', 'Re.잡담'),
    ('g10/390.bin', 0xb020, 'D', None),
    ('g10/390.bin', 0xb960, 'E', '뭐야'),
    ('g10/390.bin', 0xc2a0, 'E', '그러니까'),
    ('g10/390.bin', 0xcbe0, 'E', 'Re.알았어'),
    ('g11/200.bin', 0x8, None, '클라이언트님께'),
    ('g11/201.bin', 0x3c, 'E', '거북이를 데려왔어요'),
    ('g11/201.bin', 0x97c, 'E', '거북이가 좀 불안해하는 것 같아요'),
    ('g11/201.bin', 0x12bc, 'E', '거북이가 잠을 자게 됐어요'),
    ('g11/201.bin', 0x1bfc, 'E', '거북이가 울어요'),
    ('g11/201.bin', 0x253c, 'E', '토키오에게'),
    ('g11/201.bin', 0x2e7c, 'D', None),
    ('g11/201.bin', 0x37bc, 'T', '바빌론의 여자'),
    ('g11/201.bin', 0x40fc, 'D', None),
    ('g11/201.bin', 0x4a3c, 'E', None),
    ('g11/201.bin', 0x537c, 'D', None),
    ('g11/201.bin', 0x5cbc, 'W', None),
    ('g11/201.bin', 0x65fc, 'Y', '돌아와 있어서 한 번 더'),
    ('g11/201.bin', 0x6f3c, 'T', '조차장 터의 박쥐'),
    ('g11/201.bin', 0x787c, 'D', None),
    ('g14/051.bin', 0xc, 'W', None),
    ('g14/052.bin', 0x20, 'D', None),
    ('g14/052.bin', 0x960, 'W', None),
    ('g14/052.bin', 0x12a0, None, '계약 사항'),
    ('g14/052.bin', 0x1be0, None, '연락 바람'),
]
FONT = 'SHB'


def segs(t, gap=6):
    a = t.orig.astype(int)
    ink = (a[..., 0] > 90) & (a[..., 2] < a[..., 0] - 40)
    col = ink.any(0); out = []; x = 0; W = t.W
    while x < W:
        if col[x]:
            s = x
            while x < W and col[x]: x += 1
            if out and s - out[-1][1] < gap: out[-1][1] = x
            else: out.append([s, x])
        x += 1
    return ink, out


def make(sender, subject, f, o):
    def fn(t):
        ink, sg = segs(t)
        a = t.orig.astype(int)
        col = tuple(a[ink].max(0))
        g14 = f.startswith('g14')
        y0, y1 = (6, 18) if g14 else (8, 20)
        sx0, sx1, bx = (67, 127, 132) if g14 else (63, 122, 126)
        if (f, o) == ('g14/051.bin', 0xc):
            y0, y1, sx0, sx1 = 7, 19, 113, 191
        # subject start: first segment starting at/after bx-8
        subj = [s for s in sg if s[0] >= bx - 4]
        ss = subj[0][0] if subj else bx + 2
        if (f, o) == ('g14/051.bin', 0xc): ss = 192
        if sender:
            m = ink.copy(); m[:, :sx0 - 3] = False
            if not subject: m[:, ss - 2:] = False
            t.inpaint(m, grow=1)
            r = t.text((sx0, y0, min(sx1, ss - 5), y1), SND[sender], FONT, col, align='l', squeeze=0.5)
            ss = max(ss, r[0] + r[2] + 4) if subject else ss
        if subject:
            m = ink.copy(); m[:, :ss - 2] = False
            t.inpaint(m, grow=1)
            t.text((ss, y0, 189, y1), subject, FONT, col, align='l', squeeze=0.8, shrink=False, trunc=True)
    return fn


for f, o, s, j in ROWS:
    edit(f, o)(make(s, j, f, o))
