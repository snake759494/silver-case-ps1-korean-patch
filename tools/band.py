"""노란 배경(스펙트럼)의 검은 띠에 뜨는 아이들 말 62개 — g00/023 문자열 + g19/006 전용 글꼴.
띠를 그리는 코드는 글꼴 칸을 계산식으로 고른다: 0x40 이상은 열=(c-0x40)%16, 행=(c-0x40)//16-5 (15x18 칸),
0x40 미만은 첫 행이며 공백은 12열, '!'는 10열, '?'는 11열. 영문 칸은 없으므로 한글 음절을 칸에 직접 그린다."""
import os, struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
import hwtext
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PHRASES = ['나는 누구?', '누구지?', '누구야?', '알려 줘!', '여기 어디야?', '여기 몰라', '달려!',
           '달려가!', '때려!', '싸워!', '도망가지 마', '돌아보지 마', '다 때려!', '그놈이 온다', '심심해',
           '피망은 싫어', '그놈이 보고 있어', '멋있어?', '똥이라고 하지 마!', '다 싫어', '싸워 보자', '너도',
           '생각하기 싫어', '미안해', '다음은 나야', '어른 이가 나 있어', '돌려줘', '아무도 몰라', '나는 아무것도 없어',
           '졸려···', '아침이 온다', '해 지는 거 무서워', '안 무서워', '내일 와라', '해 보자!', '뭐 생각해?', '배신자',
           '저것도 안 돼', '이것도 안 돼', '그것도 안 돼', '다 안 돼', '뭐가 돼?', '다 줘', '이거 싫어!', '생각해 보지',
           '그만해!', '그거 몰라', '가서 놀자', '친구가 뭐야?', '거짓말만 해', '저리 가 줘', '어른이 되고 싶어', '누가 알려 줘',
           '안 나아', '뭐 없어···', '정의다!', '다 적이다', '저리 가', '싫은 놈', '뭐지?', '왜?', '아이가 되고 싶어']
SYL = []
for s in PHRASES:
    for c in s:
        if c not in ' !?' and c not in SYL: SYL.append(c)
CODES = list(range(0xA0, 0xE0)) + list(range(0x90, 0x9A)) + [0x9D, 0x9E, 0x9F]
CODE = dict(zip(SYL, CODES))


def strings(b):
    b = bytearray(b)
    sl = hwtext._slots(b, 0x1c, b.find(bytes.fromhex('bc890f80')))
    assert len(sl) == len(PHRASES) == 62
    for (i, room, raw), t in zip(sl, PHRASES):
        e = bytes(CODE[c] if c in CODE else ord(c) for c in t)
        assert len(e) <= room, (t, len(e), room, raw.decode('cp932'))
        b[i:i + room + 1] = e.ljust(room + 1, b'\0')
    return bytes(b)


def font(b):
    b = bytearray(b); p = 0x40
    px = np.frombuffer(bytes(b[p:p + 120 * 90]), np.uint8).reshape(90, 120)
    n = np.stack([px & 15, px >> 4], 2).reshape(90, 240).copy()
    f = ImageFont.truetype(os.path.join(ROOT, 'work', 'galmuri', 'Galmuri11-Bold.ttf'), 12)
    for ch, c in CODE.items():
        r, col = (c - 0x40) // 16 - 5, c % 16
        im = Image.new('L', (15, 18), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
        d.text((7, 9), ch, font=f, fill=255, anchor='mm')
        a = np.asarray(im) > 127
        n[r * 18:r * 18 + 18, col * 15:col * 15 + 15] = np.where(a, 2, 0)
    b[p:p + 120 * 90] = (n[:, 0::2] | n[:, 1::2] << 4).astype(np.uint8).tobytes()
    return bytes(b)


def patches():
    F = lambda n: open(os.path.join(ROOT, 'work', 'files', n), 'rb').read()
    return {(0, 23): strings(F('g00/023.bin')), (19, 6): font(F('g19/006.bin'))}


if __name__ == '__main__': print(len(SYL), len(CODES), ''.join(SYL))
