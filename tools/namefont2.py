"""Name-entry font in g21/021.bin (two TIMs at VRAM 832,0 and 896,0; 16x32 cells).
Katakana / small kana / voiced-kana slots are replaced with Hangul syllables."""
import sys, os, struct, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'work', 'files', 'g21', '021.bin')
FONT = os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf')

_raw = ('김이박최정강조윤장임한오서신권황안송유홍전고문양손배백허남심노하곽성차주우구민나진'
        '지원현수영호준희은혜경연재태상철미소아라다가빈린도동석훈규승선효인예채율해별솔')
SYL = []
for c in _raw:
    if c not in SYL:
        SYL.append(c)
# slot list (row, col) in font order: small kana row2 col4..12, katakana rows3-5 (46), voiced rows6-7 (25)
SLOTS = [(2, c) for c in range(4, 13)] + [(3, c) for c in range(16)] + [(4, c) for c in range(16)] + \
        [(5, c) for c in range(14)] + [(6, c) for c in range(16)] + [(7, c) for c in range(9)]
# order Hangul so the main katakana block gets the most common syllables
ORDER = [(3, c) for c in range(16)] + [(4, c) for c in range(16)] + [(5, c) for c in range(14)] + \
        [(2, c) for c in range(4, 13)] + [(6, c) for c in range(16)] + [(7, c) for c in range(9)]
assert len(SYL) >= len(ORDER), (len(SYL), len(ORDER))
MAP = dict(zip(ORDER, SYL))


def glyph(ch):
    S = 8; H = 22
    f = ImageFont.truetype(FONT, H * S)
    im = Image.new('L', (H * S * 2, H * S * 2), 0); d = ImageDraw.Draw(im)
    d.text((H * S, H * S), ch, font=f, fill=255, anchor='mm')
    em = im.crop((H * S // 2, H * S // 2, H * S * 3 // 2, H * S * 3 // 2))
    a = np.asarray(em.resize((12, H), Image.LANCZOS), float) / 255
    return np.clip(a * 1.15, 0, 1)


def tims(b):
    out = []
    for off in (0x1bca0, 0x12e80):
        p = off + 8
        cl = p + 12
        p += struct.unpack_from('<I', b, p)[0]
        l, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
        out.append((off, cl, p + 12, w * 4, h))
    return out


def patch(b):
    b = bytearray(b)
    for k, (off, cl, pp, W, h) in enumerate(tims(b)):
        px = np.frombuffer(bytes(b[pp:pp + W * h // 2]), np.uint8).reshape(h, W // 2)
        n = np.zeros((h, W), np.uint8); n[:, 0::2] = px & 15; n[:, 1::2] = px >> 4
        bg = int(np.bincount(n.ravel()).argmax())
        if k == 0:
            levels = list(range(0, 15))          # 0 = white ink ... 14 = bg
            def idx(a): return np.round((1 - a) * 14).astype(np.uint8)
        else:
            def idx(a): return np.select([a > 0.7, a > 0.4, a > 0.15], [0, 1, 2], bg).astype(np.uint8)
        for (r, c), ch in MAP.items():
            if k == 1 and (r, c) == (6, 0): continue  # name cursor '_' lives here in the 2nd TIM
            y0, x0 = r * 32, c * 16
            cell = np.full((32, 16), bg, np.uint8)
            a = glyph(ch)
            cell[2:24, 2:14] = idx(a)
            n[y0:y0 + 32, x0:x0 + 16] = cell
        pk = ((n[:, 0::2] & 15) | ((n[:, 1::2] & 15) << 4)).astype(np.uint8).tobytes()
        b[pp:pp + len(pk)] = pk
    return bytes(b)


def patches():
    return {(21, 21): patch(open(SRC, 'rb').read())}


if __name__ == '__main__':
    nb = patch(open(SRC, 'rb').read())
    imgs = []
    for (off, cl, pp, W, h) in tims(nb):
        px = np.frombuffer(nb[pp:pp + W * h // 2], np.uint8).reshape(h, W // 2)
        n = np.zeros((h, W), np.uint8); n[:, 0::2] = px & 15; n[:, 1::2] = px >> 4
        imgs.append(Image.fromarray((n * 17).astype(np.uint8)))
    c = Image.new('L', (512, 256)); c.paste(imgs[0], (0, 0)); c.paste(imgs[1], (256, 0))
    c.resize((1024, 512), 0).save(sys.argv[1])
