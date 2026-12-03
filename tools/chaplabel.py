"""Redraw chapter-select label image (g21/016.bin) in Korean."""
import sys, os, struct, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'work', 'files', 'g21', '016.bin')
FONT = os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf')

# (x0, y0, w, h, text, ramp(core->bg), anchors)  anchors: list of x centers per syllable or None=center
ROWS = [0, 32, 64, 96, 128, 160, 192]
NORMAL = [1, 2, 4, 5, 6, 7]
WHITE = [1, 9, 0xB, 0xC, 0xD, 0xE, 0xF]
LABELS = [
    (0, ROWS[0], '루나틱스', NORMAL), (80, ROWS[0], '꿈', NORMAL),
    (0, ROWS[1], '디코이맨', NORMAL), (80, ROWS[1], '꽃', NORMAL),
    (0, ROWS[2], '스펙트럼', NORMAL), (80, ROWS[2], '달', NORMAL),
    (0, ROWS[3], '퍼레이드', NORMAL), (80, ROWS[3], '사랑', NORMAL),
    (0, ROWS[4], '카무이드롬', NORMAL), (80, ROWS[4], '빛', NORMAL),
    (0, ROWS[5], '라이프컷', NORMAL),
    (0, ROWS[6], '담화실 타무라', WHITE), (80, ROWS[6], '엔젤 X', NORMAL),
]


def load():
    b = open(SRC, 'rb').read()
    p = 8 + struct.unpack_from('<I', b, 8)[0]
    l, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
    W = w * 4
    px = np.frombuffer(b[p + 12:p + 12 + W * h // 2], np.uint8).reshape(h, W // 2)
    n = np.zeros((h, W), np.uint8); n[:, 0::2] = px & 15; n[:, 1::2] = px >> 4
    return b, p, n


def render(text, w, h, maxsize=19):
    S = 4
    size = maxsize
    while True:
        f = ImageFont.truetype(FONT, size * S)
        im = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(im)
        bb = d.textbbox((0, 0), text, font=f)
        tw = bb[2] - bb[0]
        if tw <= (w - 6) * S or size <= 9:
            break
        size -= 1
    d.text((w * S // 2, h * S // 2), text, font=f, fill=255, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    return a


def patches():
    b, p, n = load()
    n = n.copy()
    for (x0, y0, text, ramp) in LABELS:
        w, h = 80, 30
        vals, cnts = np.unique(n[y0 + 2:y0 + 28, x0:x0 + w], return_counts=True)
        bgo = int(vals[cnts.argmax()])
        if bgo in ramp: ramp = ramp[:ramp.index(bgo) + 1]
        bg = ramp[-1]
        a = render(text, w, h)
        halo = gaussian_filter((a > 0.35).astype(float), 1.3)
        reg = np.full((h, w), bg, np.uint8)
        steps = len(ramp) - 1
        # halo levels
        for k in range(steps - 1, 0, -1):
            thr = 0.08 + (steps - 1 - k) * (0.5 / max(1, steps - 1))
            reg[halo > thr] = ramp[k]
        reg[a > 0.45] = ramp[0]
        reg[(a > 0.25) & (a <= 0.45)] = ramp[1]
        n[y0:y0 + h, x0:x0 + w] = reg
    pk = ((n[:, 0::2] & 15) | ((n[:, 1::2] & 15) << 4)).astype(np.uint8).tobytes()
    nb = bytearray(b); nb[p + 12:p + 12 + len(pk)] = pk
    return {(21, 16): bytes(nb)}


if __name__ == '__main__':
    nb = patches()[(21, 16)]
    b, p, n0 = load()
    import tim
    pp = 8 + struct.unpack_from('<I', nb, 8)[0]
    l, x, y, w, h = struct.unpack_from('<IHHHH', nb, pp); W = w * 4
    px = np.frombuffer(nb[pp + 12:pp + 12 + W * h // 2], np.uint8).reshape(h, W // 2)
    n = np.zeros((h, W), np.uint8); n[:, 0::2] = px & 15; n[:, 1::2] = px >> 4
    Image.fromarray((n * 17).astype(np.uint8)).resize((W * 3, h * 3), 0).save(sys.argv[1])
