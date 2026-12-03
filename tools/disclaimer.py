"""Boot disclaimer (g21/019.bin): 4bpp 512x96 TIM whose pixel-block length field is off,
so the generic TIM scan skips it. Redraw both lines in Korean at the measured line boxes."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LINES = ['이 게임의 이야기는 허구이며', '등장하는 인물, 단체, 지명 등은 모두 픽션입니다.']


def _decode(b):
    a = np.frombuffer(b[0x40:0x40 + 256 * 96], np.uint8).reshape(96, 256)
    return np.stack([a & 15, a >> 4], 2).reshape(96, 512)


def patch(b):
    b = bytearray(b)
    idx = _decode(b)
    cl = np.frombuffer(bytes(b[20:52]), '<u2')
    lum = np.array([((c & 31) + ((c >> 5) & 31) + ((c >> 10) & 31)) / 93 for c in cl])
    ink = lum[idx] > 0.15
    ink[:, 510:] = False
    rows = np.where(ink.sum(1) > 2)[0]
    bands = []; s = rows[0]
    for p, q in zip(rows, rows[1:]):
        if q != p + 1: bands.append((s, p)); s = q
    bands.append((s, rows[-1]))
    bands = [x for x in bands if x[1] - x[0] > 6]
    assert len(bands) == 2, bands
    cov = np.zeros((96, 512))
    for (y0, y1), t in zip(bands, LINES):
        cols = np.where(ink[y0:y1 + 1].any(0))[0]; x0 = cols[0]
        h = y1 - y0 + 1
        f = ImageFont.truetype(os.path.join(ROOT, 'SeoulHangangEB.ttf'), 200)
        im = Image.new('L', (4000, 400)); d = ImageDraw.Draw(im); d.text((10, 10), t, font=f, fill=255)
        bb = im.getbbox(); im = im.crop(bb)
        nh = h; nw = round(im.width * nh / im.height)
        nw = min(nw, 510 - x0)
        im = im.resize((nw, nh), Image.LANCZOS)
        cov[y0:y0 + nh, x0:x0 + nw] = np.maximum(cov[y0:y0 + nh, x0:x0 + nw], np.asarray(im, float) / 255)
    # map coverage to nearest palette luminance (palette: bright->dark, black at end)
    target = cov * lum.max()
    new = np.abs(target[..., None] - lum[None, None, :]).argmin(2)
    new[:, 510:] = idx[:, 510:]
    lo = new[:, 0::2]; hi = new[:, 1::2]
    b[0x40:0x40 + 256 * 96] = (lo | (hi << 4)).astype(np.uint8).tobytes()
    return bytes(b)


if __name__ == '__main__':
    import sys
    b = open(os.path.join(ROOT, 'work/files/g21/019.bin'), 'rb').read()
    nb = patch(b)
    cl = np.frombuffer(nb[20:52], '<u2')
    pal = np.array([[(c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3] for c in cl], np.uint8)
    Image.fromarray(np.concatenate([pal[_decode(b)], pal[_decode(nb)]])).resize((1024, 384)).save(sys.argv[1])
