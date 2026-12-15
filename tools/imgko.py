"""Generic Korean redraw of Japanese text baked into TIM images (all groups).

Each edit is keyed by a representative TIM (file, offset); the same edit is applied to
every TIM on the disc whose decoded pixels are identical (duplicates across groups).
Text is fitted into the measured ink box of the original Japanese text."""
import os, sys, struct, glob, hashlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FILES = os.path.join(ROOT, 'work', 'files')
FONTS = {
    'SHL': 'SeoulHangangL.ttf', 'SHM': 'SeoulHangangM.ttf', 'SHB': 'SeoulHangangB.ttf', 'SHE': 'SeoulHangangEB.ttf',
    'NL': 'NanumSquareNeo-aLt.ttf', 'NR': 'NanumSquareNeo-bRg.ttf', 'NB': 'NanumSquareNeo-cBd.ttf',
    'NE': 'NanumSquareNeo-dEb.ttf', 'NH': 'NanumSquareNeo-eHv.ttf',
    'G7': 'work/galmuri/Galmuri7.ttf', 'G9': 'work/galmuri/Galmuri9.ttf', 'G11': 'work/galmuri/Galmuri11.ttf',
    'G11B': 'work/galmuri/Galmuri11-Bold.ttf',
}
GPX = {'G7': 8, 'G9': 10, 'G11': 12, 'G11B': 12}


def _font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, FONTS[name]), size)


class Tim:
    def __init__(s, b, o):
        s.b = b; s.o = o
        fl = struct.unpack_from('<I', b, o + 4)[0]; s.bpp = fl & 3; p = o + 8; s.pal = None
        if fl & 8:
            cl = struct.unpack_from('<I', b, p)[0]
            s.pal = np.frombuffer(b[p + 12:p + cl], np.uint16).copy(); p += cl
        l, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
        s.pp = p + 12; s.h = h
        s.W = w * (4 if s.bpp == 0 else 2 if s.bpp == 1 else 1)
        d = b[s.pp:s.pp + w * 2 * h]
        if s.bpp == 2:
            s.idx = None; v = np.frombuffer(d, np.uint16).reshape(h, s.W).copy()
        elif s.bpp == 1:
            s.idx = np.frombuffer(d, np.uint8).reshape(h, s.W).copy(); v = s.pal[s.idx]
        else:
            px = np.frombuffer(d, np.uint8).reshape(h, w * 2)
            s.idx = np.zeros((h, s.W), np.uint8); s.idx[:, 0::2] = px & 15; s.idx[:, 1::2] = px >> 4
            v = s.pal[s.idx]
        s.v0 = v
        s.rgb = np.dstack([(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3]).astype(float)
        s.orig = s.rgb.copy()

    def key(s):
        return hashlib.md5(np.clip(s.orig, 0, 255).astype(np.uint8).tobytes()).hexdigest()

    # ---------- measuring ----------
    def bgcol(s, r):
        x0, y0, x1, y1 = r
        return np.median(s.orig[y0:y1, x0:x1].reshape(-1, 3), axis=0)

    def inkmask(s, r, thr=60, bg=None, ink=None):
        x0, y0, x1, y1 = r
        reg = s.orig[y0:y1, x0:x1]
        if ink is not None:
            d = np.abs(reg - np.array(ink, float)).sum(-1); m = d < thr
        else:
            bg = s.bgcol(r) if bg is None else np.array(bg, float)
            m = np.abs(reg - bg).sum(-1) > thr
        full = np.zeros(s.rgb.shape[:2], bool); full[y0:y1, x0:x1] = m
        return full

    def bbox(s, m):
        ys, xs = np.where(m)
        return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(ys) else None

    # ---------- erasing ----------
    def fill(s, r, col):
        x0, y0, x1, y1 = r; s.rgb[y0:y1, x0:x1] = col

    def inpaint(s, m, grow=1, seed=1, mode='row'):
        """replace masked pixels by samples of unmasked pixels from the same row nearby."""
        from scipy.ndimage import binary_dilation
        if grow: m = binary_dilation(m, iterations=grow)
        if mode == 'col':
            s.rgb = s.rgb.transpose(1, 0, 2).copy()
            s.inpaint(m.T.copy(), 0, seed, 'row')
            s.rgb = s.rgb.transpose(1, 0, 2).copy(); return
        rnd = np.random.RandomState(seed)
        H, W = m.shape
        for y in range(H):
            xs = np.where(m[y])[0]
            if not len(xs): continue
            good = np.where(~m[y])[0]
            for yy in (y - 1, y + 1, y - 2, y + 2):
                if len(good) >= 4: break
            if not len(good):
                # take from nearest unmasked row
                for dy in range(1, H):
                    for yy in (y - dy, y + dy):
                        if 0 <= yy < H and (~m[yy]).any():
                            src = s.rgb[yy, ~m[yy]]
                            s.rgb[y, xs] = src[rnd.randint(0, len(src), len(xs))]
                            break
                    else: continue
                    break
                continue
            for x in xs:
                d = np.abs(good - x); k = good[np.argsort(d)[:6]]
                s.rgb[y, x] = s.rgb[y, k[rnd.randint(len(k))]]

    def hgrad(s, r):
        """fill rect by linear interpolation between the columns just outside it."""
        x0, y0, x1, y1 = r
        L = s.rgb[y0:y1, max(0, x0 - 1)]; R = s.rgb[y0:y1, min(s.W - 1, x1)]
        t = (np.arange(x1 - x0) + 0.5) / (x1 - x0)
        s.rgb[y0:y1, x0:x1] = L[:, None] * (1 - t[None, :, None]) + R[:, None] * t[None, :, None]

    # ---------- drawing ----------
    def alpha(s, a, col):
        a = a[..., None]
        s.rgb = s.rgb * (1 - a) + np.array(col, float) * a

    def text(s, box, txt, font='SHB', col=(255, 255, 255), align='c', valign='c', squeeze=0.55,
             outline=None, ow=1, vert=False, pixel=None, track=0, ref='한', fit='h', shadow=None, shrink=True, trunc=False, italic=0):
        """fit txt into box (x0,y0,x1,y1): Hangul ink height == box height (fit='h'),
        width <= box width (horizontal squeeze down to `squeeze`, then shrink)."""
        if vert:
            return s.vtext(box, txt, font, col, outline=outline, ow=ow, pixel=pixel, squeeze=squeeze)
        x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
        pixel = font.startswith('G') if pixel is None else pixel
        if pixel:
            f = _font(font, GPX[font]); a = _render(txt, f, 1, True, track)
            h0 = _inkh(ref, f, 1, True)
        else:
            SS = 4
            f = _font(font, 64 * SS)
            a = _render(txt, f, SS, False, track * SS * 64 / max(1, bh))
            h0 = _inkh(ref, f, SS, False)
        if a is None: return
        if italic:
            ah, aw = a.shape; ex = int(ah * italic) + 1
            im = Image.fromarray((a * 255).astype(np.uint8)).transform((aw + ex, ah), Image.AFFINE, (1, italic, -ex, 0, 1, 0), Image.BICUBIC)
            a = np.asarray(im, float) / 255
        ah, aw = a.shape
        sc = bh / h0 if fit == 'h' else 1.0
        if pixel: sc = 1.0
        if trunc and aw * sc * squeeze > bw and len(txt) > 1:
            return s.text(box, txt[:-1].rstrip(), font, col, align, valign, squeeze, outline, ow, vert, pixel, track, ref, fit, shadow, shrink, trunc, italic)
        tw, th = aw * sc, ah * sc
        sx = 1.0
        if tw > bw:
            sx = bw / tw
            if sx < squeeze:
                if shrink: sc *= sx / squeeze
                sx = squeeze; th = ah * sc; tw = aw * sc
        nw = max(1, int(round(aw * sc * sx))); nh = max(1, int(round(ah * sc)))
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS if not pixel or sx < 1 else Image.NEAREST)
        a2 = np.asarray(im, float) / 255
        if pixel and sx >= 1: a2 = (a2 > 0.5).astype(float)
        ox = x0 if align == 'l' else x1 - nw if align == 'r' else x0 + (bw - nw) / 2
        # vertical: place so the reference glyph ink box matches the box
        oy = y0 + (bh - nh) / 2 if valign == 'c' else y0 if valign == 't' else y1 - nh
        s._stamp(a2, int(round(ox)), int(round(oy)), col, outline, ow, shadow)
        return (int(round(ox)), int(round(oy)), nw, nh)

    def vtext(s, box, txt, font, col, outline=None, ow=1, pixel=None, squeeze=0.55, gap=None):
        x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
        n = len(txt)
        step = bh / n
        cell = min(bw, step * (0.92 if gap is None else 1 - gap))
        for i, ch in enumerate(txt):
            if ch == ' ': continue
            cy0 = y0 + step * i + (step - cell) / 2
            s.text((x0 + (bw - cell) / 2, int(round(cy0)), x0 + (bw + cell) / 2, int(round(cy0 + cell))), ch, font, col,
                   outline=outline, ow=ow, pixel=pixel, squeeze=squeeze, ref=ch if ch.strip() else '한', fit='h')

    def _stamp(s, a2, ox, oy, col, outline, ow, shadow=None):
        H, W = s.rgb.shape[:2]
        full = np.zeros((H, W))
        nh, nw = a2.shape
        sy0, sx0 = max(0, -oy), max(0, -ox)
        ey, ex = min(nh, H - oy), min(nw, W - ox)
        if ey <= sy0 or ex <= sx0: return
        full[oy + sy0:oy + ey, ox + sx0:ox + ex] = a2[sy0:ey, sx0:ex]
        if shadow is not None:
            sh = np.roll(np.roll(full, 1, 0), 1, 1); s.alpha(np.clip(sh - full, 0, 1), shadow)
        if outline is not None:
            from scipy.ndimage import grey_dilation
            o = grey_dilation(full, size=(2 * ow + 1, 2 * ow + 1))
            s.alpha(o, outline)
        s.alpha(full, col)

    # ---------- encoding ----------
    def encode(s, region=None, avoid0=True):
        """write back changed pixels; for indexed TIMs map to nearest CLUT entry."""
        new = np.clip(np.round(s.rgb / 8), 0, 31).astype(int)
        old = np.clip(np.round(s.orig / 8), 0, 31).astype(int)
        ch = (new != old).any(-1)
        b = s.b
        if s.bpp == 2:
            v = (new[..., 0] | (new[..., 1] << 5) | (new[..., 2] << 10)).astype(np.uint16)
            v = np.where(v == 0, 0x8000 if True else 0, v) | (s.v0 & 0x8000)
            out = np.where(ch, v, s.v0).astype('<u2')
            b[s.pp:s.pp + out.nbytes] = out.tobytes(); return
        pal = s.pal[:16] if s.bpp == 0 else s.pal[:256]
        prgb = np.dstack([pal & 31, (pal >> 5) & 31, (pal >> 10) & 31])[0].astype(int)
        usable = np.ones(len(pal), bool)
        if avoid0: usable &= pal != 0
        used = np.unique(s.idx)
        usable &= np.isin(np.arange(len(pal)), used) | usable
        idx = s.idx.copy()
        ys, xs = np.where(ch)
        if len(ys):
            c = new[ys, xs]
            d = ((c[:, None, :] - prgb[None, :, :]) ** 2).sum(-1).astype(float)
            d[:, ~usable] = 1e9
            idx[ys, xs] = d.argmin(1)
        if getattr(s, 'force', None) is not None: idx = s.force.astype(np.uint8)   # 팔레트 번호를 직접 지정한 그림
        if s.bpp == 1:
            b[s.pp:s.pp + idx.size] = idx.astype(np.uint8).tobytes()
        else:
            pk = ((idx[:, 0::2] & 15) | ((idx[:, 1::2] & 15) << 4)).astype(np.uint8).tobytes()
            b[s.pp:s.pp + len(pk)] = pk


def _render(txt, f, SS, pixel, track=0):
    tmp = Image.new('L', (1, 1)); d = ImageDraw.Draw(tmp)
    if track:
        ws = [d.textlength(c, font=f) for c in txt]
        W = int(sum(ws) + track * (len(txt) - 1)) + 8 * SS
    else:
        W = int(d.textlength(txt, font=f)) + 8 * SS
    H = int(f.size * 1.6) + 8 * SS
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    if pixel: d.fontmode = '1'
    if track:
        x = 4 * SS
        for c, w in zip(txt, ws):
            d.text((x, 4 * SS), c, font=f, fill=255); x += w + track
    else:
        d.text((4 * SS, 4 * SS), txt, font=f, fill=255)
    a = np.asarray(im, float) / 255
    ys, xs = np.where(a > 0.02)
    if not len(ys): return None
    # crop horizontally to ink; vertically to the font's Hangul ink band
    ref = _inkband(f, SS, pixel)
    y0 = min(ys.min(), ref[0]); y1 = max(ys.max() + 1, ref[1])
    return a[ref[0]:ref[1], xs.min():xs.max() + 1] if (ys.min() >= ref[0] and ys.max() < ref[1]) else a[y0:y1, xs.min():xs.max() + 1]


_band = {}


def _inkband(f, SS, pixel):
    k = (f.path, f.size, pixel)
    if k not in _band:
        im = Image.new('L', (f.size * 4, f.size * 3), 0); d = ImageDraw.Draw(im)
        if pixel: d.fontmode = '1'
        d.text((4 * SS, 4 * SS), '한글빛', font=f, fill=255)
        ys = np.where((np.asarray(im) > 5).any(1))[0]
        _band[k] = (ys.min(), ys.max() + 1)
    return _band[k]


def _inkh(ref, f, SS, pixel):
    b = _inkband(f, SS, pixel); return b[1] - b[0]


def rep(t, rect, txt, font='NB', col=None, thr=60, erase='inpaint', bg=None, inkcol=None, pad=(0, 0, 0, 0),
        mask=None, opening=0, grow=1, mode='row', **kw):
    """measure Japanese ink inside rect, erase it, draw txt fitted to the measured box."""
    m = mask(t, rect) if mask else t.inkmask(rect, thr, bg=bg, ink=inkcol)
    if opening:
        from scipy.ndimage import binary_opening, binary_dilation
        m = binary_dilation(binary_opening(m, iterations=opening), iterations=opening) & m
    bb = t.bbox(m)
    if bb is None:
        raise ValueError('no ink in %r' % (rect,))
    if col is None:
        a = t.orig[m]; bgc = t.bgcol(rect) if bg is None else np.array(bg, float)
        d = np.abs(a - bgc).sum(-1); col = tuple(np.median(a[d >= np.percentile(d, 70)], axis=0))
    if erase == 'inpaint':
        t.inpaint(m, grow=grow, mode=mode)
    elif erase == 'fill':
        t.fill(rect, t.bgcol(rect) if bg is None else bg)
    elif erase is not None:
        t.fill(rect, erase)
    box = (bb[0] + pad[0], bb[1] + pad[1], bb[2] + pad[2], bb[3] + pad[3])
    if txt:
        t.text(box, txt, font, col, **kw)
    return bb, col


# ======================================================================
EDITS = {}   # (file, off) -> function(Tim)


def edit(f, o):
    def deco(fn):
        EDITS[(f, o)] = fn; return fn
    return deco


def scan_all():
    """yield (file, off) for every TIM in all group files."""
    out = []
    for fp in sorted(glob.glob(os.path.join(FILES, 'g*', '*.bin'))):
        b = open(fp, 'rb').read()
        rel = os.path.relpath(fp, FILES).replace('\\', '/')
        o = 0
        while o < len(b) - 20:
            m, fl = struct.unpack_from('<II', b, o)
            if m == 0x10 and fl in (0, 1, 2, 3, 8, 9):
                try:
                    t = _valid(b, o)
                except Exception:
                    t = None
                if t:
                    out.append((rel, o)); o = (t + 3) & ~3; continue
            o += 4
    return out


def _valid(b, o):
    fl = struct.unpack_from('<I', b, o + 4)[0]; p = o + 8
    if fl & 8:
        cl, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
        if cl != 12 + w * h * 2 or w == 0 or h == 0 or w > 256: return None
        p += cl
    elif fl & 3 in (0, 1): return None
    l, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
    if l != 12 + w * h * 2 or w == 0 or h == 0 or p + l > len(b) or x >= 1024 or y >= 512: return None
    return p + l


def patches(log=None, base=None):
    import mailrows, imgedits  # noqa: register edits
    keyed = {}
    for (f, o), fn in EDITS.items():
        b = bytearray(open(os.path.join(FILES, f), 'rb').read())
        keyed[Tim(b, o).key()] = (fn, f, o)
    out = {}
    cache = os.path.join(ROOT, 'work', 'timidx.txt')
    if os.path.exists(cache):
        allt = [(l.split()[0], int(l.split()[1])) for l in open(cache)]
    else:
        allt = scan_all()
        open(cache, 'w').write(''.join('%s %d\n' % x for x in allt))
    files = {}
    hit = {}
    for f, o in allt:
        if f not in files:
            gi = (int(f[1:3]), int(f[4:7]))
            files[f] = bytearray(base[gi]) if base and gi in base else bytearray(open(os.path.join(FILES, f), 'rb').read())
        b = files[f]
        try:
            t = Tim(b, o)
        except Exception:
            continue
        k = t.key()
        if k in keyed:
            fn = keyed[k][0]
            fn(t); t.encode()
            out[(int(f[1:3]), int(f[4:7]))] = bytes(b)
            hit[k] = hit.get(k, 0) + 1
    if log:
        for k, (fn, f, o) in keyed.items():
            if k not in hit: log('MISSING edit target %s %x' % (f, o))
        log('imgko: %d edits, %d tim instances, %d files' % (len(keyed), sum(hit.values()), len(out)))
    return out
