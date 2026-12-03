"""Dot font (g20/006, 256x128 4bpp, 11x16 cells): portrait name labels, place captions and
every memory-card prompt.  Name syllables keep the single-byte codes of names.py; the extra
syllables needed by the prompts go to cells that no string uses."""
import os, struct, numpy as np
from PIL import Image, ImageDraw, ImageFont
import names
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BASE = 0x64144          # SLPS_023.20: 24-byte records; the screens pick records by index
MSG = {2: '메모리 카드 확인 중', 4: '메모리 카드', 5: '빼면 안 됨', 7: '메모리 부족',
       10: '포맷 안 됨', 11: '덮어쓸까요?', 12: '메모리 카드가', 13: '불러올까요?',
       14: '메모리 카드 변경됨', 15: '저장할까요?', 18: '불러올 수 없음', 19: '저장할 수 없음',
       20: '포맷 안 됨', 21: '포맷할까요?', 22: '메모리 카드가', 23: '없음',
       24: 'X: 확인', 25: '완료', 26: '저장할까요?', 27: ' O ------ 확인', 28: ' X ------ 취소',
       29: '불러올까요?', 30: '변경됨', 31: '저장할까요?', 32: '저장할까요?',
       37: '포맷할 수 없음', 38: '확인할 수 없음', 39: '메모리 카드에', 40: '저장됨'}
# cells no string uses; the bottom texture row (0xE1-) is overwritten by the game, so it is off limits
FREE = [0xA1, 0xA2, 0xA3, 0xA4, 0xA5, 0xB0, 0xDE, 0xDF, 0x7F] + [ord(c) for c in '@{}|~^`;&$="#*+<>' + chr(92)]


def _need():
    s = []
    for m in MSG.values():
        for c in m:
            if '가' <= c <= '힣' and c not in names.CMAP and c not in s: s.append(c)
    return s


NEED = _need()
assert len(NEED) <= len(FREE), (len(NEED), len(FREE), ''.join(NEED))
CODE = dict(names.CMAP); CODE.update(zip(NEED, FREE))


def enc(t):
    return bytes(CODE[c] if c in CODE else ord(c) for c in t)


def glyph(ch):
    f = ImageFont.truetype(os.path.join(ROOT, 'work', 'galmuri', 'Galmuri9.ttf'), 10)
    im = Image.new('L', (24, 24), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((2, 2), ch, font=f, fill=255)
    a = np.asarray(im)[2:13, 2:13] > 0
    return a[(np.arange(16) * 11 / 16).astype(int)]


def font_patch(b):
    b = bytearray(b); p = 8 + struct.unpack_from('<I', b, 8)[0] + 12
    px = np.frombuffer(bytes(b[p:p + 256 * 128 // 2]), np.uint8).reshape(128, 128)
    n = np.stack([px & 15, px >> 4], 2).reshape(128, 256).copy()
    for ch, c in CODE.items():
        i = c - (0x40 if c >= 0xa0 else 0x20); y, x = i // 23 * 16, i % 23 * 11
        n[y:y + 16, x:x + 11] = np.where(glyph(ch), 0, 2)
    b[p:p + 128 * 128] = (n[:, 0::2] | n[:, 1::2] << 4).astype(np.uint8).tobytes()
    return bytes(b)


def exe_patch(b):
    b = bytearray(b)
    for i, t in MSG.items():
        e = enc(t)
        if i not in (27, 28): e = b' ' * max(0, (19 - len(e)) // 2) + e
        assert len(e) <= 23, t
        b[BASE + 24 * i:BASE + 24 * i + 24] = e.ljust(24, b'\0')
    return bytes(b)


def menu_colors(b, off):
    """background = most common index of the kana rows, ink = strongest contrast to it."""
    p = off + 8; pal = struct.unpack_from('<16H', b, p + 12); p += struct.unpack_from('<I', b, p)[0] + 12
    px = np.frombuffer(b[p:p + 96 * 112], np.uint8)[96 * 64:96 * 80]
    n = np.bincount(np.concatenate([px & 15, px >> 4]), minlength=16); bg = int(n.argmax())
    lum = [(x & 31) * 3 + (x >> 5 & 31) * 6 + (x >> 10 & 31) for x in pal]
    ink = max((i for i in range(16) if n[i] > 30), key=lambda i: abs(lum[i] - lum[bg]))
    return bg, ink


def patches():
    out = {}
    F = lambda n: open(os.path.join(ROOT, 'work', 'files', 'g20', '%03d.bin' % n), 'rb').read()
    out[(20, 6)] = font_patch(F(6))
    for n, off in ((7, 7284), (10, 108), (12, 108), (13, 108), (14, 108)):   # 9 and 11: build_all
        b = F(n); bg, ink = menu_colors(b, off)
        out[(20, n)] = names.font_patch(b, bg, ink, bg, off)
    return out


if __name__ == '__main__':          # in-place update of an already built image
    import sys, hwtext
    from fltbl import Tables
    from rawdisc import Raw
    T = Tables(sys.argv[1]); r = Raw(sys.argv[1])
    for (g, i), b in patches().items():
        sec, sz = T.entries(g)[i]; assert sz == len(b)
        r.write(T.glba[g] + sec, b)
    l, z = T.files['/SLPS_023.20']
    o = open(os.path.join(ROOT, 'work', 'orig', 'SLPS_023.20'), 'rb').read(); assert len(o) == z
    r.write(l, exe_patch(hwtext.patch_exe(o)[0])); r.close(); print('ok')
