"""Build Korean patched BIN.
usage: python tools/build_all.py OUT.bin [--only g01/116.bin,...]
"""
import sys, os, json, glob, re, struct, shutil, argparse
sys.path.insert(0, os.path.dirname(__file__))
from build_page import build, glyph_w, tokens
from script import parse
from fltbl import Tables
from rawdisc import Raw

ROOT = os.path.join(os.path.dirname(__file__), '..')
ORIG = os.path.join(ROOT, 'Silver Jiken - The Silver (Japan).bin')
FILES = os.path.join(ROOT, 'work', 'files')


def load_tr():
    tr = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'work', 'tr', 'out', 'c*.json'))):
        for p in json.load(open(f, encoding='utf8')):
            tr[p['id']] = [[l.replace('{NAME}', '{N0}{N1}{N2}{N3}') for l in m] for m in p['msgs']]
    for f in sorted(glob.glob(os.path.join(ROOT, 'work', 'tr', 'fix', '*.json'))):
        for p in json.load(open(f, encoding='utf8')):
            tr[p['id']] = [[l.replace('{NAME}', '{N0}{N1}{N2}{N3}') for l in m] for m in p['msgs']]
    return tr


REPL = {'・': '·', '～': '~', '！': '!', '？': '?', '，': ',', '．': '.', '：': ':',
        '（': '(', '）': ')', '－': '-', '／': '/', '０': '0', '１': '1', '２': '2', '３': '3', '４': '4',
        '５': '5', '６': '6', '７': '7', '８': '8', '９': '9', '—': '―', '─': '―', '〈': '<', '〉': '>', 'ー': '-'}
from fontTools.ttLib import TTFont
CMAP = TTFont(os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf')).getBestCmap()
MISSING = {}


MAILFIX = [('juik@kipple.ie.jp', 'junk@kipple.ne.jp'), ('beeknark', 'bookmark'), ('beekeid', 'bookend'),
           ('kanuiiet.cen', 'kamuinet.com'), ('jk#Z#.cen', 'jk#Zx.com'), (r'\.cen/', '.com/'),
           ('syekutyusyekubutu', 'syokutyusyokubutu'), ('diiet.ie.jp', 'dnnet.ne.jp'), ('drean1999', 'dream1999'),
           ('le[?〓]e1999', 'love1999'), (r'1999\.e[?〓]e', '1999.exe'), ('[0O]iliie', 'Online'), (r' Eid\)', ' End)'),
           ('epei iew nail', 'open new mail'), ('NUii[〓=?]7', 'NUni x7'), (r'G\(5\.05', 'GC5.05'), ('HlGHLY', 'HIGHLY'), ('riqht', 'right'),
           (r'^Fren:', 'From:'), (r'^Te:', 'To:'), ('S.IN0HANA', 'S.INOHANA'), ('shiqe', 'shige'),
           ("Teday's W0RD", "Today's WORD"), ('W0RD', 'WORD'), ('Weekly letters', 'Weekly Lovers'),
           (r'< ?ie-iane ?>|\(ie-iane\)', '<no-name>'), (r'< ?ie-title ?>|\(ie-title\)', '<no-title>'),
           (r'^(Date: ?)Sui', r'\g<1>Sun'), (r'^(Date: ?)Mei', r'\g<1>Mon'), (r'^(Date:.*)Jui ', r'\g<1>Jul '), (r'^(Date:.*)Auq ', r'\g<1>Aug ')]


def norm_line(l):
    for a, b in MAILFIX: l = re.sub(a, b, l)
    l = ''.join(REPL.get(c, c) for c in l)
    l = ''.join(c if (ord(c) in CMAP or c in '{}') else (MISSING.__setitem__(c, MISSING.get(c, 0) + 1) or '?') for c in l)
    l = re.sub(r' +', ' ', l)
    return l.strip(' ')


def px_width(l):
    return sum(13 if isinstance(t, int) else glyph_w(t) for t in tokens(l))


def wrap(line, limit):
    if px_width(line) <= limit:
        return [line]
    words = line.split(' ')
    out = []; cur = ''
    for w in words:
        cand = (cur + ' ' + w) if cur else w
        if px_width(cand) <= limit or not cur:
            cur = cand
        else:
            out.append(cur); cur = w
    out.append(cur)
    # hard-split any still-too-long piece
    res = []
    for o in out:
        while px_width(o) > limit:
            toks = tokens(o); acc = 0; k = 0
            for k, t in enumerate(toks):
                acc += 13 if isinstance(t, int) else glyph_w(t)
                if acc > limit:
                    break
            cut = len(''.join(t if isinstance(t, str) else '{N%d}' % (t - 0x8000) for t in toks[:k]))
            res.append(o[:cut]); o = o[cut:].lstrip(' ')
        res.append(o)
    return res


def shrink(l, limit):
    # 초상화 대사 틀은 원문 폭으로 고정 — 말줄임·줄표를 줄여 끝 글자와 커서가 틀 안에 들어오게 한다
    for a, b in (('―――', '――'), ('――', '―'), ('……', '…')):
        while px_width(l) > limit and a in l:
            l = l.replace(a, b, 1)
    return l


WIDE = {('g04/058.bin', 7): 6}      # 띄어쓰기 한 칸만큼 넘겨도 되는 줄


def prepare(pid, msgs, stats):
    """번역 줄을 틀 폭에 맞춰 나눈다. 각 줄이 원문의 몇째 줄에서 왔는지와 줄 끝 동작(모드)을 함께 돌려준다.
    모드 하위 바이트: 1=다음 조각이 같은 행에 이어짐, 3=버튼을 기다린 뒤 화면을 지움, 4·5=줄바꿈."""
    ms = parse(open(os.path.join(FILES, pid), 'rb').read())
    out = []; srcs = []
    for mi, ((h, lines), m) in enumerate(zip(ms, msgs)):
        limit = max(L[0][2] for L in lines) if lines else 13 * 16
        limit = max(limit, 13) + WIDE.get((pid, mi), 0)
        tight = h[1] == 15 and len(lines) <= 2
        modes = [L[0][1] for L in lines]
        if len(m) != len(lines) and any(x & 255 == 3 for x in modes[:-1]):
            stats.setdefault('modelines', []).append((pid, mi, len(lines), len(m)))
        nl = []; sr = []
        for j, l in enumerate(m):
            si = j if len(m) == len(lines) else (len(lines) - 1 if j == len(m) - 1 else min(j, max(0, len(lines) - 2)))
            md = modes[si] if modes else 261
            l = norm_line(l)
            inline = j < len(m) - 1 and md & 255 in (0, 1)
            short = shrink(l, limit)
            if tight or px_width(short) <= limit:
                l = short
            w = [l] if inline else wrap(l, limit)
            if len(w) > 1:
                stats['wrapped'] += 1
            if inline and l and not l.endswith(' '):
                w[0] += ' '           # 같은 행에 이어지는 조각 — 단어가 붙지 않게
            nl += w
            sr += [(si, (md & 0xff00) | 4)] * (len(w) - 1) + [(si, md)]
        if not nl:
            nl = ['']; sr = [(len(lines) - 1, None)]
        if tight and len(nl) > len(lines):
            stats.setdefault('tight', []).append((pid, len(out), ' / '.join(nl)))
        if len(nl) > len(lines) + 1:
            stats['grew'].append((pid, len(lines), len(nl)))
        out.append(nl); srcs.append(sr)
    return out, srcs


CAPS = json.load(open(os.path.join(ROOT, 'work', 'tr', 'captions.json'), encoding='utf8'))


def patch_captions(b):
    from capt import strings
    try:
        tp, n, base, ss = strings(b)
    except Exception:
        return None
    b = bytearray(b); changed = 0
    while len(b) % 4: b.append(0)
    for i, sraw in enumerate(ss):
        t = sraw.decode('cp932')
        if t in CAPS:
            new = CAPS[t].encode('ascii') + bytes(1)
            struct.pack_into('<I', b, tp + 4 * i, len(b) - base)
            b += new; changed += 1
    while len(b) % 4: b.append(0)
    return bytes(b) if changed else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    tr = load_tr()
    if a.only:
        keep = set(a.only.split(','))
        tr = {k: v for k, v in tr.items() if k in keep}
    stats = {'wrapped': 0, 'grew': [], 'over': [], 'pages': 0}
    shutil.copyfile(ORIG, a.out)
    T = Tables(ORIG)
    r = Raw(a.out)
    bygroup = {}
    import namefont
    EXTRA = {(13, 4): namefont.patch(open(os.path.join(FILES, 'g13/004.bin'), 'rb').read())}
    try:
        import chaplabel
        EXTRA.update(chaplabel.patches())
        import namefont2
        EXTRA.update(namefont2.patches())
        import menuimg
        EXTRA.update(menuimg.patches())
        import names
        EXTRA[(20, 9)] = names.font_patch(open(os.path.join(FILES, 'g20/009.bin'), 'rb').read())
        EXTRA.update(names.label_patches(FILES))
        EXTRA[(20, 11)] = names.font_patch(open(os.path.join(FILES, 'g20/011.bin'), 'rb').read(), bg=7, ink=1, sh=6)
        import dotfont
        EXTRA.update(dotfont.patches())
        import pcui
        EXTRA.update(pcui.patches())
        import titlelogo
        EXTRA.update(titlelogo.patches())
        import hwtext
        EXTRA[(0, 1)] = names.width_patch(hwtext.patch_g00_001(open(os.path.join(FILES, 'g00/001.bin'), 'rb').read())[0])
        import band
        EXTRA.update(band.patches())
        import disclaimer
        EXTRA[(21, 19)] = disclaimer.patch(open(os.path.join(FILES, 'g21/019.bin'), 'rb').read())
        import imgko
        img = imgko.patches(log=print, base=EXTRA)
        clash = [k for k in img if 'g%02d/%03d.bin' % k in tr or 'g%02d/%03d.bin' % (k[0], k[1] - 1) in tr]
        assert not clash, clash
        EXTRA.update(img)
    except ImportError:
        pass
    for (g, i) in EXTRA:
        bygroup.setdefault(g, [])
    for pid in tr:
        g = int(pid[1:3]); i = int(pid[4:7])
        bygroup.setdefault(g, []).append(i)
    for g in sorted(bygroup):
        e = T.entries(g)
        lba = T.glba[g]
        span = (T.gnext[g] - lba) if T.gnext.get(g) else None
        data = {}
        for i in sorted(bygroup[g]):
            pid = 'g%02d/%03d.bin' % (g, i)
            s = open(os.path.join(FILES, pid), 'rb').read()
            t = open(os.path.join(FILES, 'g%02d/%03d.bin' % (g, i + 1)), 'rb').read()
            msgs, srcs = prepare(pid, tr[pid], stats)
            if len(msgs) != len(parse(s)):
                print('MSGCOUNT MISMATCH', pid); continue
            try:
                ns, nt, n = build(s, t, msgs, srcs=srcs)
            except AssertionError as ex:
                stats['over'].append((pid, str(ex))); continue
            data[i] = ns; data[i + 1] = nt; stats['pages'] += 1
        for (gg, ii), bb in EXTRA.items():
            if gg == g: data[ii] = bb
        # captions (x01 string table)
        capf = os.path.join(FILES, 'g%02d/001.bin' % g)
        if CAPS and os.path.exists(capf) and 1 not in data:
            import names
            raw = open(capf, 'rb').read()
            nn, _ = names.patch(raw)
            raw2 = nn or raw
            nb = patch_captions(raw2)
            if nb or nn: data[1] = nb or raw2
        # relayout
        pos = e[0][0]; newe = []
        for i, (sec, sz) in enumerate(e):
            sz2 = len(data[i]) if i in data else sz
            newe.append((pos, sz2)); pos += max(1, (sz2 + 2047) // 2048)
        if span is not None and pos > span:
            print('GROUP OVERFLOW g%02d need %d have %d' % (g, pos, span)); sys.exit(1)
        for i, (sec, sz) in enumerate(e):
            buf = data[i] if i in data else T.d.readfile(lba + sec, sz)
            if newe[i][0] != sec or i in data:
                n = max(1, (len(buf) + 2047) // 2048)
                r.write(lba + newe[i][0], buf + b'\0' * (n * 2048 - len(buf)))
            T.set(g, i, *newe[i])
        # zero any freed tail sectors
        if span is not None and pos < span:
            pass
        hl, hb = T.header_sector(g)
        r.write(hl, hb)
        print('g%02d pages=%d sectors %d/%s' % (g, len(data) // 2, pos, span))
    import hwtext
    el, ez = T.files['/SLPS_023.20']
    exe = T.d.readfile(el, ez)
    nexe, nmsg = hwtext.patch_exe(exe)
    nexe = dotfont.exe_patch(nexe)
    assert len(nexe) == ez
    r.write(el, nexe)
    print('exe memcard msgs:', nmsg)
    fl, fz = T.files['/FLTBL.BIN']
    assert len(T.fl) == fz
    r.write(fl, bytes(T.fl))
    r.close()
    if not a.only and not os.environ.get('NOMOVIE'):
        import movies_ko
        movies_ko.apply(a.out)
    print('wrapped lines:', stats['wrapped'], 'pages:', stats['pages'])
    print('modelines:', stats.get('modelines', []))
    print('tight:', stats.get('tight', []))
    print('grew>1 line:', len(stats['grew']), stats['grew'][:10])
    print('glyph overflow:', stats['over'])
    print('missing chars:', MISSING)


if __name__ == '__main__':
    main()
