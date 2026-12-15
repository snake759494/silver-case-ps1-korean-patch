"""Individual Japanese-text images (signs, web pages, posters, labels).
Every rect is a search area; the actual Japanese ink box inside it is measured and the
Korean text is fitted into exactly that box."""
import numpy as np
from imgko import edit, rep

# ---- Cauliflower building floor labels (g01/206) ----
FLOOR = {0x24: ('콜리플라워-1F', 'o'), 0x864: ('콜리플라워-2F', 'o'), 0x10a4: ('콜리플라워-3F', 'o'),
         0x18e4: ('콜리플라워-옥상', 'o'), 0x2124: ('콜리플라워 1F', 'w'), 0x2964: ('콜리플라워 2F', 'w'),
         0x31a4: ('콜리플라워-1F', 'o'), 0x39e4: ('콜리플라워-2F', 'o')}


def _floor(txt, style):
    def fn(t):
        if style == 'o':
            rep(t, (0, 0, t.W, t.h), txt, 'NH', thr=40, erase=(0, 0, 0), bg=(0, 0, 0), italic=0.18, squeeze=0.6)
        else:
            rep(t, (0, 0, t.W, t.h), txt, 'NL', thr=40, erase=(0, 0, 0), bg=(0, 0, 0), squeeze=0.6)
    return fn


for o, (txt, st) in FLOOR.items():
    edit('g01/206.bin', o)(_floor(txt, st))


# ---- save/load menu: でぐち button, 館 (mansion) icon ----
@edit('g21/002.bin', 0)
def _g21_002(t):
    rep(t, (163, 3, 237, 37), '출구', 'NL', thr=150, erase='fill')
    _kan(t, (65, 76, 159, 168))


def _kan(t, r):
    """replace the hand-drawn 館 by a hand-drawn 관 (1px sketch lines)."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = r
    sub = t.orig[y0 + 6:y1 - 6, x0 + 6:x1 - 6]; reg = sub.sum(-1)
    bg = np.median(sub.reshape(-1, 3), axis=0)
    ink = sub.reshape(-1, 3)[reg.ravel() < np.median(reg) - 60].mean(0)
    t.fill((x0 + 3, y0 + 3, x1 - 3, y1 - 3), bg)
    W, H = x1 - x0 - 12, y1 - y0 - 12
    P = lambda u, v: (x0 + 6 + u * W, y0 + 6 + v * H)
    im = Image.new('L', (t.W, t.h), 0); d = ImageDraw.Draw(im)
    for line in ([(0.05, 0.10), (0.58, 0.12), (0.55, 0.40)], [(0.30, 0.26), (0.31, 0.45)],
                 [(0.02, 0.47), (0.66, 0.45)], [(0.80, 0.02), (0.82, 0.62)], [(0.82, 0.30), (0.98, 0.31)],
                 [(0.20, 0.60), (0.18, 0.95), (0.92, 0.93)]):
        d.line([P(*p) for p in line], fill=255, width=1)
    t.alpha(np.asarray(im, float) / 255, tuple(ink))


for f in ('g21/003.bin', 'g21/004.bin', 'g21/005.bin'):
    edit(f, 0)(lambda t: _kan(t, (65, 0, 159, 95)))


# ---- Dream-land puzzle panel titles (g19/054-057) ----
# 판넬 문구는 반각 가타카나의 문자 코드(16진)가 비밀번호이므로 원문 가타카나를 아래에 작게 병기한다
def _panel(t, txt, kana):
    bb, col = rep(t, (2, 16, 130, 50), '', 'NH', thr=200)
    mid = bb[1] + (bb[3] - bb[1]) * 3 // 5
    t.text((bb[0], bb[1], bb[2], mid), txt, 'NH', col, squeeze=0.6, align='l')
    t.text((bb[0], mid + 2, bb[2], bb[3] + 1), kana, 'SHB', col, squeeze=0.6, align='l')
for f, txt, kana in (('g19/054.bin', '눈을', 'メヲ'), ('g19/055.bin', '뜨세요', 'サマシテクダサイ'),
                     ('g19/056.bin', '어이어이어이어이', 'オイオイオイオイ'), ('g19/057.bin', '벌써 끝이야', 'モウオワリカヨ')):
    edit(f, 0)((lambda txt, kana: lambda t: _panel(t, txt, kana))(txt, kana))


@edit('g19/064.bin', 0)
def _g19_064(t):
    rep(t, (0, 42, 33, 80), '요코하마', 'NB', thr=200, erase=(0, 0, 0), bg=(0, 0, 0), squeeze=0.45)
    rep(t, (33, 40, 200, 80), '드림랜드', 'NH', thr=200, erase=(0, 0, 0), bg=(0, 0, 0), squeeze=0.6, align='l')


# ---- あいてむ cards (g14/045) ----
for o in (0x14, 0xa34, 0x1454, 0x1e74):
    edit('g14/045.bin', o)(lambda t: rep(t, (2, 2, 30, 50), '아이템', 'NL', thr=200, erase='fill', vert=True))


# ---- magazine model toggle (g05/301) ----
for o in (0xc, 0xebc):
    edit('g05/301.bin', o)(lambda t: rep(t, (5, 10, 98, 46), '더 바이안 사야카', 'NB', thr=200, bg=(0, 0, 0), erase=(0, 0, 0), squeeze=0.45))


# ---- 殺す (g05/247 small) ----
@edit('g05/247.bin', 0x13054)
def _kill(t):
    """검색창 글자: 15번=투명, 0~14번=잉크→흰색 계조. 투명 바탕 위에 잉크와 계조만 놓는다."""
    from PIL import Image, ImageDraw
    from imgko import _font
    S = 8; W, H = 14, 20
    out = np.full((t.h, t.W), 15, np.uint8)
    for i, ch in enumerate('죽인다'):
        im = Image.new('L', (400, 400), 0); d = ImageDraw.Draw(im)
        d.text((200, 200), ch, font=_font('NB', 22 * S), fill=255, anchor='mm')
        im = im.crop((200 - 11 * S, 200 - 11 * S, 200 + 11 * S, 200 + 11 * S)).resize((W, H), Image.LANCZOS)
        a = np.clip(np.asarray(im, float) / 255 * 1.35, 0, 1)
        k = np.where(a > 0.12, np.round((1 - a) * 13).astype(int) + 1, 15)
        out[2:2 + H, 2 + i * 15:2 + i * 15 + W] = k
    t.force = out


# ---- red character posters with vertical brush names (g02/386) ----
POST = {0x1c: ((0, 200, 22, 384), '코토부키 신지'), 0x7a3c: ((66, 0, 80, 225), '쿠사비 테츠고로'),
        0xf45c: ((0, 70, 30, 305), '코다이 스미오'), 0x16e7c: ((68, 70, 80, 384), '나카테가와 모리치카'),
        0x1e89c: ((0, 56, 22, 330), '하치스카 치즈루'), 0x262bc: ((65, 0, 80, 245), '모리카와 키요시')}


def _poster(r, txt):
    """빨간 바탕은 단색이므로 칸 안의 붉은 픽셀(먹글씨와 번진 가장자리)을 모두 바탕색으로 되돌린 뒤 새로 쓴다."""
    def fn(t):
        from scipy.ndimage import binary_dilation, binary_erosion, label
        x0, y0, x1, y1 = r; a = t.orig.astype(int)
        bg = np.median(t.orig[(a[..., 0] > 230) & (a[..., 1] < 20)], axis=0)
        red = (a[..., 0] > a[..., 1] * 2 + 12) & (a[..., 0] > a[..., 2] * 1.6 + 12)
        box = np.zeros(red.shape, bool); box[y0:y1, x0:x1] = True
        ink = red & (np.abs(a - bg).sum(-1) > 7) & box
        dark = ~red & box                                     # 글씨 속 검은 점(작은 덩어리)도 글씨로 본다
        lab, n = label(dark)
        for k in range(1, n + 1):
            if (lab == k).sum() < 60: ink |= lab == k
        bb = t.bbox(ink & (np.abs(a - bg).sum(-1) > 80))
        t.rgb[ink] = bg
        if x0 == 0: t.rgb[y0:y1, x0:x1] = bg                  # 왼쪽 칸에는 인물이 없다
        n = len(txt); step = (bb[3] - bb[1]) / n; w = 15 if x1 - x0 > 12 else 11; h = min(step * 0.9, 30)
        cx = w / 2 + 2 if x0 == 0 else t.W - w / 2 - 1        # 인물과 겹치지 않게 바깥쪽에 붙인다
        for i, ch in enumerate(txt):
            if ch == ' ': continue
            cy = bb[1] + step * (i + 0.5)
            t.text((int(cx - w / 2), int(cy - h / 2), int(cx - w / 2) + w, int(cy + h / 2)), ch, 'NB', (64, 0, 8), squeeze=0.35, ref=ch)
    return fn


for o, (r, txt) in POST.items():
    edit('g02/386.bin', o)(_poster(r, txt))


# ---- 出て行け in TV static (g02/318) ----
def _dark_blob(t, r, lum=60, it=2):
    x0, y0, x1, y1 = r; a = t.orig[y0:y1, x0:x1].sum(-1) / 3
    from scipy.ndimage import binary_opening, binary_dilation
    m = binary_dilation(binary_opening(a < lum, iterations=it), iterations=it) & (a < lum + 40)
    full = np.zeros(t.rgb.shape[:2], bool); full[y0:y1, x0:x1] = m; return full


def _bright_blob(t, r, lum=200, it=1):
    x0, y0, x1, y1 = r; a = t.orig[y0:y1, x0:x1].sum(-1) / 3
    from scipy.ndimage import binary_opening, binary_dilation
    m = binary_dilation(binary_opening(a > lum, iterations=it), iterations=it + 1) & (a > lum - 60)
    full = np.zeros(t.rgb.shape[:2], bool); full[y0:y1, x0:x1] = m; return full


@edit('g02/318.bin', 8)
def _decoy(t):
    """세로로 쓴 デコイマン. 글자가 있던 왼쪽은 오른쪽의 깨끗한 잡음으로 덮고 같은 자리에 새로 쓴다."""
    w = 92
    t.rgb[:, :w] = t.orig[::-1, t.W - w:]
    for i, ch in enumerate('디코이맨'):
        t.text((4, 8 + i * 94, 88, 8 + i * 94 + 84), ch, 'NH', (8, 8, 8), squeeze=0.4, ref=ch)


# ---- スペクトラム handwritten chapter title (g03/294) ----
edit('g03/294.bin', 8)(lambda t: rep(t, (0, 0, 320, 96), '스펙트럼', 'NL', thr=200, bg=(0, 0, 0), erase=(0, 0, 0), squeeze=0.8, outline=(240, 240, 240), ow=1, pad=(14, 12, -14, -10)))

# ---- ヒカルくんをたすけて note (g03/362) ----
edit('g03/362.bin', 8)(lambda t: rep(t, (4, 4, 44, 316), '히카루를구해줘', 'SHM', thr=200, erase='fill', vert=True))


# ---- 猿が笑った collage (g04/204) ----
@edit('g04/204.bin', 8)
def _g04_204(t):
    """종이 조각의 안쪽을 종이 색으로 메우고 대비가 분명한 굵은 글씨로 쓴다."""
    rs = np.random.RandomState(1)
    for (x0, y0, x1, y1), txt, paper, ink in (((11, 22, 49, 95), '원숭이', 128, 8), ((20, 114, 43, 160), '가', 88, 248),
                                              ((7, 190, 51, 286), '웃', 80, 248), ((17, 308, 36, 360), '었다', 232, 8)):
        t.rgb[y0:y1, x0:x1] = np.clip(paper + rs.normal(0, 5, (y1 - y0, x1 - x0, 1)), 0, 255)
        h = (y1 - y0) / len(txt)
        for i, ch in enumerate(txt):
            t.text((x0 + 2, int(y0 + i * h) + 2, x1 - 2, int(y0 + (i + 1) * h) - 1), ch, 'NH', (ink,) * 3, squeeze=0.35, ref=ch)


# ---- 7月26日 6000億のダイヤモンド (g04/240) ----
@edit('g04/240.bin', 0x15074)
def _g04_240(t):
    for r, txt in (((20, 50, 150, 80), '7월 26일'), ((20, 80, 150, 107), '6000억의'), ((10, 107, 155, 140), '다이아몬드')):
        rep(t, r, txt, 'NR', col=(240, 240, 240), mask=_bright_blob, squeeze=0.7)


# ---- 新生カムイネット banner page (g05/285) ----
@edit('g05/285.bin', 8)
def _g05_285(t):
    rep(t, (4, 58, 52, 148), '신', 'NH', mask=lambda t, r: _colmask(t, r, lambda a: (a[..., 0] > 150) & (a[..., 1] < 90)), squeeze=0.8)
    rep(t, (106, 60, 154, 150), '생', 'NH', thr=200, bg=(16, 16, 16), squeeze=0.8)
    # カムイネット: 6 tiles -> redraw as 4 tiles
    y0, y1, x0, x1 = 162, 210, 2, 154
    t.fill((x0, y0, x1, y1), (24, 24, 24))
    n = 4; gap = 3; w = (x1 - x0 - gap * (n - 1)) / n
    for i, ch in enumerate('카무이넷'):
        a = int(x0 + i * (w + gap)); b = int(x0 + i * (w + gap) + w)
        red = ch == '이'
        t.fill((a, y0 + 2, b, y1 - 2), (232, 16, 16) if red else (232, 232, 232))
        t.text((a + 3, y0 + 8, b - 3, y1 - 8), ch, 'NH', (248, 248, 248) if red else (16, 16, 16), squeeze=0.8)
    rep(t, (28, 238, 130, 278), '세상에 바람구멍을', 'NH', thr=200, bg=(32, 32, 32), squeeze=0.45, opening=0)
    rep(t, (28, 286, 130, 324), '뚫어라!!', 'NH', thr=200, bg=(32, 32, 32), squeeze=0.6)
    rep(t, (4, 342, 156, 402), '카무이와 함께!!', 'NH', thr=200, bg=(32, 32, 32), squeeze=0.45)


def _colmask(t, r, f):
    x0, y0, x1, y1 = r; a = t.orig[y0:y1, x0:x1].astype(int)
    full = np.zeros(t.rgb.shape[:2], bool); full[y0:y1, x0:x1] = f(a); return full


# ---- Digital Cafeteria page (g05/297) ----
@edit('g05/297.bin', 8)
def _g05_297(t):
    org = lambda a: (a[..., 0] > 190) & (a[..., 1] > 80)
    for r, txt in (((8, 78, 64, 101), '디지'), ((8, 101, 64, 124), '카페')):
        m = _colmask(t, r, org); bb = t.bbox(m)
        nm = ~m; x0, y0, x1, y1 = r
        sub = t.orig[y0:y1, x0:x1][nm[y0:y1, x0:x1]]
        t.fill((bb[0] - 1, bb[1] - 1, bb[2] + 1, bb[3] + 1), np.median(sub, axis=0))
        t.text(bb, txt, 'NH', (248, 128, 32), squeeze=0.7, italic=0.1)
    reg = t.orig[88:122, 70:149]; pool = reg[(reg[..., 0] > 180) & (reg[..., 2] < 110)]
    rs = np.random.RandomState(3); t.rgb[89:122, 71:149] = pool[rs.randint(0, len(pool), (33, 78))]
    t.text((73, 92, 147, 103), '디지카페에서 한숨,', 'G9', (40, 40, 160), squeeze=0.75, align='l')
    t.text((73, 107, 147, 118), '스트레스 해소!', 'G9', (40, 40, 160), squeeze=0.75, align='r')
    if 0:
        blue = lambda a: (a[..., 2] > a[..., 0] - 40) & (a.sum(-1) < 330)
        rep(t, (72, 90, 147, 106), '디지카페에서 한숨,', 'G9', col=(40, 40, 160), mask=lambda t, r: _colmask(t, r, blue), squeeze=0.75, align='l', grow=2)
        rep(t, (72, 106, 147, 121), '스트레스 해소!', 'G9', col=(40, 40, 160), mask=lambda t, r: _colmask(t, r, blue), squeeze=0.75, align='r', grow=2)
    m = _colmask(t, (71, 125, 117, 137), lambda a: (a[..., 0] > 150) & (a[..., 1] < 110)); bb = t.bbox(m)
    t.fill((bb[0], bb[1], bb[2], bb[3]), (240, 208, 0))
    t.text(bb, '디지카페 회원 모집 중!', 'G7', (216, 24, 24), squeeze=0.5)


# ---- FORMALISM pages (g05/273) ----
def _formal(rows):
    def fn(t):
        wh = lambda a: a.sum(-1) > 480
        for r, txt in rows:
            rep(t, r, txt, 'NB', mask=lambda t, r: _colmask(t, r, wh), squeeze=0.7)
    return fn


F1 = [((42, 104, 92, 128), '안  내'), ((42, 162, 92, 185), '권  유'), ((42, 215, 92, 238), '조  사')]
for o in (0x14, 0x9e74, 0x13cd4):
    edit('g05/273.bin', o)(_formal(F1))
edit('g05/273.bin', 0x1db34)(_formal([((40, 236, 84, 257), '안  내'), ((40, 291, 84, 312), '권  유'), ((40, 343, 84, 364), '조  사')]))


# ---- Drill Engine search page logo (g05/249, g05/247) ----
def _drill(t):
    yel = lambda a: (a[..., 0] > 160) & (a[..., 1] > 120) & (a[..., 2] < 100)
    rep(t, (28, 22, 131, 47), '드릴엔진', 'NH', mask=lambda t, r: _colmask(t, r, yel), squeeze=0.6, italic=0.1)


for o in (0x24, 0x9844, 0x13064, 0x1c884, 0x260a4, 0x2f8c4, 0x390e4, 0x42904):
    edit('g05/249.bin', o)(_drill)
edit('g05/247.bin', 0x9834)(_drill)


# ---- 殺し屋 / キンジョウ name cards (g06/243, g06/250) ----
edit('g06/243.bin', 0)(lambda t: rep(t, (4, 2, 48, 124), '킬러', 'SHM', thr=200, bg=(24, 24, 24), erase='fill', vert=True))
edit('g06/250.bin', 0)(lambda t: rep(t, (0, 0, 52, 128), '킨조', 'NR', thr=200, bg=(24, 24, 24), erase='fill', vert=True, pad=(0, 0, -14, 0)))


# ---- 国家生活環境ビル carved sign (g06/280, two tiles) ----
def _carved(txt, r):
    def fn(t):
        x0, y0, x1, y1 = r
        lum = t.orig.sum(-1) / 3; med = np.median(lum[y0:y1, x0:x1])
        m = np.zeros(lum.shape, bool); m[y0:y1, x0:x1] = np.abs(lum[y0:y1, x0:x1] - med) > 38
        bb = t.bbox(m); t.inpaint(m, grow=1)
        t.text((bb[0], bb[1], bb[2], bb[3]), txt, 'NE', (230, 230, 230), squeeze=0.6, shadow=(40, 40, 40))
    return fn


edit('g06/280.bin', 0xbeec)(_carved('국가생활', (2, 36, 64, 56)))
edit('g06/280.bin', 0xc72c)(_carved('환경빌딩', (0, 36, 61, 56)))


# ---- April-fool handwritten mail row (g07/387) ----
@edit('g07/387.bin', 0x2e70)
def _fool(t):
    m = t.inkmask((56, 0, 192, 24), 200, bg=(248, 248, 248)); bb = t.bbox(m)
    t.fill((56, 0, 192, 24), (248, 248, 248))
    t.text((bb[0], bb[1], 190, bb[3]), '거짓말쟁이  만우절', 'G9', (0, 0, 0), align='l')
