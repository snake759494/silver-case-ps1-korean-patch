"""Korean redraw of the 16-bit menu images in g21 (022-027)."""
import sys, os, struct, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
from timrgb import read

ROOT = os.path.join(os.path.dirname(__file__), '..')
F = lambda n: os.path.join(ROOT, n)
FONTS = {
    'G9': (F('work/galmuri/Galmuri9.ttf'), 10, True),
    'G11': (F('work/galmuri/Galmuri11.ttf'), 12, True),
    'SHM': (F('SeoulHangangM.ttf'), None, False),
    'SHB': (F('SeoulHangangB.ttf'), None, False),
    'NSB': (F('NanumSquareNeo-cBd.ttf'), None, False),
}


class Img:
    def __init__(s, path):
        s.b = open(path, 'rb').read()
        s.fl, s.rect, s.pp, v, _ = read(s.b)
        s.v = v.copy()
        s.rgb = np.dstack([(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3]).astype(float)

    def erase(s, x0, y0, x1, y1, bg=(0, 0, 0), keep_green=False):
        reg = s.rgb[y0:y1, x0:x1]
        if keep_green:
            r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
            m = ~((g > r + 20) & (g > b + 20))
            reg[m] = bg
        else:
            reg[:] = bg

    def _font(s, name, size):
        path, px, pixel = FONTS[name]
        return ImageFont.truetype(path, px or size), pixel

    def text(s, x, y, txt, font='G9', size=None, color=(190, 190, 190), anchor='la'):
        f, pixel = s._font(font, size)
        H, W = s.rgb.shape[:2]
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        if pixel:
            d.fontmode = '1'
        d.text((x, y), txt, font=f, fill=255, anchor=anchor)
        a = np.asarray(m, float)[..., None] / 255
        s.rgb = s.rgb * (1 - a) + np.array(color, float) * a

    def textw(s, txt, font='G9', size=None):
        f, _ = s._font(font, size)
        return f.getlength(txt)

    def vtext(s, cx, y0, txt, font='G9', size=None, color=(190, 190, 190), step=11):
        y = y0
        for ch in txt:
            if ch == ' ':
                y += step // 2; continue
            if ch in '()（）「」':
                # rotate brackets for vertical writing
                rot = {'(': '︵', ')': '︶', '「': '﹁', '」': '﹂'}.get(ch, ch)
                f, _ = s._font(font, size)
                path = FONTS[font][0]
                if 'Galmuri' in path:
                    rot = {'(': '^', ')': 'v'}.get(ch, ch)
                    s._rotchar(cx, y + step // 2, ch, font, size, color)
                    y += step; continue
                ch = rot
            s.text(cx, y + step // 2, ch, font, size, color, anchor='mm')
            y += step

    def _rotchar(s, cx, cy, ch, font, size, color):
        f, pixel = s._font(font, size)
        m = Image.new('L', (24, 24), 0); d = ImageDraw.Draw(m)
        if pixel: d.fontmode = '1'
        d.text((12, 12), ch, font=f, fill=255, anchor='mm')
        m = m.rotate(-90)
        a = np.zeros(s.rgb.shape[:2]); x0, y0 = cx - 12, cy - 12
        a[y0:y0 + 24, x0:x0 + 24] = np.asarray(m, float) / 255
        a = a[..., None]
        s.rgb = s.rgb * (1 - a) + np.array(color, float) * a

    def rtext(s, cx, cy, txt, font, size, color):
        f, pixel = s._font(font, size)
        L = int(f.getlength(txt)) + 8; Hh = (size or FONTS[font][1]) + 8
        m = Image.new('L', (L, Hh), 0); d = ImageDraw.Draw(m)
        if pixel: d.fontmode = '1'
        d.text((L // 2, Hh // 2), txt, font=f, fill=255, anchor='mm')
        m = m.rotate(-90, expand=True)
        a = np.zeros(s.rgb.shape[:2]); w, h = m.size
        x0, y0 = cx - w // 2, cy - h // 2
        a[y0:y0 + h, x0:x0 + w] = np.asarray(m, float) / 255
        a = a[..., None]
        s.rgb = s.rgb * (1 - a) + np.array(color, float) * a

    def ctext(s, cx, cy, txt, font, color, step=9):
        x = cx - step * len(txt) / 2 + step / 2
        for ch in txt:
            s.text(int(round(x)), cy, ch, font, None, color, anchor='mm'); x += step

    def encode(s):
        q = np.clip(np.round(s.rgb / 8), 0, 31).astype(np.uint16)
        v = q[..., 0] | (q[..., 1] << 5) | (q[..., 2] << 10)
        v = np.where(v == 0, 0x8000, v).astype(np.uint16)
        nb = bytearray(s.b)
        raw = v.astype('<u2').tobytes()
        nb[s.pp:s.pp + len(raw)] = raw
        return bytes(nb)


W = (255, 255, 255)
G = (180, 180, 180)


def img022():
    m = Img(F('work/files/g21/022.bin'))
    m.erase(80, 172, 316, 302)
    lines = ['이 소프트웨어는 현재 개발 중이므로', '정상적으로 작동하지 않는 등, 예기치',
             '못한 결함이 발견될 수 있습니다.', '  만일 오작동 등이 일어나더라도', '디스크 교환은 해 드릴 수 없으니',
             '양해해 주시기 바랍니다.']
    for i, l in enumerate(lines):
        m.text(88, 180 + i * 19, l, 'SHM', 14, W)
    return m.encode()


SIDE = '「실버 사건」의 세계'


def side(m):
    # grey vertical title box: x 272..306, y 68..412
    reg = m.rgb[70:410, 274:305]
    bg = np.median(reg.reshape(-1, 3), axis=0)
    m.erase(274, 72, 305, 408, bg)
    m.rtext(289, 240, '「실버 사건」의 세계', 'SHB', 22, (20, 20, 20))


def body(m, lines, y0=88, step=19):
    m.erase(6, 70, 264, 410)
    for i, l in enumerate(lines):
        if l:
            m.text(12, y0 + i * step, l, 'SHM', 14, W)


def img023():
    m = Img(F('work/files/g21/023.bin')); side(m)
    body(m, ['국가경제행정특별자치구', '「24구」는 인구 증가에 따라 5개의', '에리어로 세분화되어 있다.', '',
             '공모를 통해 입주한 거주민에게는', '8할의 저소득층과 2할의 고소득층이라는',
             '경제 계층이 생겨나 있다.', '', '계층 간의 가장 두드러진 대립과 반감의',
             '구도는 소득 격차가 아니라, 정보 후진층', '과 선진 정보층 사이의 갈등이다.'], y0=82, step=22)
    return m.encode()


def img024():
    m = Img(F('work/files/g21/024.bin')); side(m)
    body(m, ['범죄 발생 건수는 급증하여, 보도 프로그', '램과 통신망을 매개로 전염된다.', '',
             '인구 10만 명.', '구청장 하치스카는 5선째를 맞았다.', '중앙경찰부 흉악범죄과는 전염성 흉악',
             '범죄를 즉시 말소하는 조직이다.'], y0=128, step=22)
    return m.encode()


def img025():
    m = Img(F('work/files/g21/025.bin')); side(m)
    m.erase(6, 70, 264, 410)
    m.text(135, 240, '사건 재생, 흉악범죄과, 도착.', 'SHM', 17, W, anchor='mm')
    return m.encode()


def img026():
    m = Img(F('work/files/g21/026.bin'))
    C = (125, 125, 125)
    m.erase(55, 56, 248, 71)
    m.text(150, 64, '국가경제행정특별자치구 「24구」 행정부 조직도', 'G9', None, C, anchor='mm')
    m.erase(32, 168, 69, 330)
    m.vtext(62, 170, '집행위원15명', 'G9', None, C, step=12)
    m.vtext(50, 170, '행정집행국', 'G9', None, C, step=12)
    m.vtext(38, 170, '구청장하치스카카오루', 'G9', None, C, step=12)
    gbg = tuple(np.median(m.rgb[115:125, 90:110].reshape(-1, 3), axis=0))
    m.erase(88, 126, 111, 222, gbg)
    m.vtext(94, 134, '중앙경찰부', 'G9', None, C, step=13)
    m.rtext(106, 172, '(범죄수사)', 'G9', None, C)
    m.erase(88, 256, 111, 372, gbg)
    m.vtext(94, 280, '공안경찰부', 'G9', None, C, step=13)
    m.rtext(106, 313, '(광역공안수사)', 'G9', None, C)
    m.erase(115, 132, 163, 220, gbg)
    for i, t in enumerate(['흉악범죄과', '정보범죄과', '국제범죄과', '제24서']):
        m.ctext(139, 150 + i * 19, t, 'G9', C)
    m.erase(115, 272, 163, 366, gbg)
    for i, t in enumerate(['국제공안과', '정보공안과', '기업공안과', '비공안과']):
        m.ctext(139, 290 + i * 20, t, 'G9', C)
    for x in (180, 282):
        m.erase(x - 7, 120, x + 7, 230)
        m.rtext(x, 175, '(구 TRO파)', 'G9', None, C)
        m.erase(x - 7, 258, x + 7, 376)
        m.rtext(x, 316, '(구 CCO파)', 'G9', None, C)
    for (y0, y1, t) in [(127, 160, '통산국'), (193, 225, '재정국'), (272, 305, '자산운용국'), (335, 369, '환경국')]:
        m.erase(202, y0, 255, y1)
        m.text(228, (y0 + y1) // 2, t, 'G11', None, C, anchor='mm')
    return m.encode()


def img027():
    m = Img(F('work/files/g21/027.bin'))
    C = (115, 115, 115); GR = (60, 125, 60)
    m.erase(28, 68, 100, 102)
    m.text(30, 84, '조작 설명', 'SHB', 24, GR, anchor='lm')
    m.erase(40, 106, 150, 128, keep_green=True)
    m.text(42, 108, '아날로그 모드 미사용.', 'G9', None, C)
    m.text(42, 118, '디지털 모드로만 조작.', 'G9', None, C)
    m.erase(40, 135, 150, 158, keep_green=True)
    m.text(42, 137, 'SELECT·START 버튼', 'G9', None, C)
    m.text(42, 147, '미사용.', 'G9', None, C)
    R = [(204, 215, 'L1버튼: 캐릭터 위 보기', '커맨드 왼쪽 회전'), (225, 239, 'L2버튼: 캐릭터 아래 보기', '커맨드 왼쪽 회전'),
         (259, 271, 'R1버튼: 커맨드 우회전', '캐릭터 위 보기'), (283, 295, 'R2버튼: 커맨드 우회전', '캐릭터 아래 보기')]
    for y, y2, a, b in R:
        m.erase(186, y, 287, y2 + 14, keep_green=True)
        m.text(188, y, a, 'G9', None, C)
        m.text(205, y2, b, 'G9', None, C)
    m.erase(37, 341, 136, 403, keep_green=True)
    for i, t in enumerate(['방향 키', '↑위: 전진', '↓아래: 뒤돌기', '→오른쪽: 우향/우회전', '←왼쪽: 좌향/좌회전']):
        m.text(39, 342 + i * 12, t, 'G9', None, C)
    m.erase(141, 350, 300, 405, keep_green=True)
    for i, t in enumerate(['△버튼: 메뉴 전환(다이렉트)', '○버튼: 결정/메시지 넘기기', '×버튼: 취소',
                           '□버튼: 메뉴 전환(다이렉트)']):
        m.text(145, 356 + i * 12, t, 'G9', None, C)
    return m.encode()


def patches():
    return {(21, 22): img022(), (21, 23): img023(), (21, 24): img024(), (21, 25): img025(),
            (21, 26): img026(), (21, 27): img027()}


if __name__ == '__main__':
    out = sys.argv[1]
    for (g, i), b in patches().items():
        fl, r, pp, v, _ = read(b)
        rgb = np.dstack([(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3]).astype(np.uint8)
        Image.fromarray(rgb).save(os.path.join(out, 'k%03d.png' % i))
