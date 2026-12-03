"""In-place replacement of half-width katakana strings that use the 8x16 caption font
(which cannot hold Hangul): memory-card prompts in SLPS_023.20, child phrases in g00/023,
staff credits in g00/001 (romanised in place)."""
import os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')

MEMCARD0 = {
    ' ﾒﾓﾘｰｶｰﾄﾞ ﾁｪｯｸﾁｭｳ ': 'CHECKING MEMORY CARD',
    'ﾒﾓﾘｰｶｰﾄﾞｦ': 'DO NOT REMOVE OR',
    'ﾇｷｻｼ ｼﾅｲﾃﾞｸﾀﾞｻｲ': 'INSERT MEMORY CARD',
    'ﾒﾓﾘｰｶｰﾄﾞﾆ ｱｷｶﾞｱﾘﾏｾﾝ': 'NOT ENOUGH FREE SPACE',
    'ﾌｫｰﾏｯﾄ ｻﾚﾃｲﾏｾﾝ': 'CARD IS NOT FORMATTED',
    'ｳﾜｶﾞｷｼﾃﾓ ﾖﾛｼｲﾃﾞｽｶ?': 'OVERWRITE DATA?',
    'ﾒﾓﾘｰｶｰﾄﾞｶﾞ': 'THE MEMORY CARD',
    'ﾛｰﾄﾞｼﾃﾓ ﾖﾛｼｲﾃﾞｽｶ': 'LOAD THIS DATA?',
    'ﾒﾓﾘｰｶｰﾄﾞｶﾞｻｼｶｴﾗﾚﾃｲﾏｽ': 'MEMORY CARD CHANGED',
    'ｾｰﾌﾞｼﾃﾓ ﾖﾛｼｲﾃﾞｽｶ?': 'SAVE DATA?',
    'ﾛｰﾄﾞﾆ ｼｯﾊﾟｲｼﾏｼﾀ': 'LOAD FAILED',
    'ｾｰﾌﾞﾆ ｼｯﾊﾟｲｼﾏｼﾀ': 'SAVE FAILED',
    'ﾌｫｰﾏｯﾄｼﾃﾓ ﾖﾛｼｲﾃﾞｽｶ?': 'FORMAT THE CARD?',
    'SLOT1 ﾆ ﾒﾓﾘｰｶｰﾄﾞｶﾞ': 'NO MEMORY CARD',
    'ｾﾂｿﾞｸｻﾚﾃｲﾏｾﾝ': 'IN SLOT 1',
    'X ﾎﾞﾀﾝｦ ｵｼﾃｸﾀﾞｻｲ': 'PRESS X BUTTON',
    'ｼｭｳﾘｮｳｼﾏｼﾀ': 'COMPLETED',
    'ｾｰﾌﾞｼﾏｽ': 'SAVE',
    'O ﾎﾞﾀﾝｦ ｵｼﾃｸﾀﾞｻｲ': 'O BUTTON: CONFIRM',
    'X ﾎﾞﾀﾝﾃﾞ ﾓﾄﾞﾘﾏｽ': 'X BUTTON: RETURN',
    'ﾛｰﾄﾞｼﾏｽ': 'LOAD',
    'ｻｼｶｴﾗﾚﾃｲﾏｽ': 'HAS BEEN CHANGED',
    'ｺｺﾏﾃﾞﾉﾃﾞｰﾀ ｦ': 'SAVE YOUR PROGRESS',
    'ｾｰﾌﾞ ｼﾏｽｶ?': 'SO FAR?',
    'ｾｲｼﾞｮｳﾆﾄﾞｳｻｼﾅｲｺﾄｶﾞｱﾘﾏｽ': 'MAY NOT WORK PROPERLY',
    'ｺﾉﾏﾏﾂﾂﾞｹﾏｽｶ?': 'CONTINUE ANYWAY?',
    'ﾌｫｰﾏｯﾄ ﾆ ｼｯﾊﾟｲｼﾏｼﾀ!': 'FORMAT FAILED!',
    'ｱｸｾｽ ﾆ ｼｯﾊﾟｲｼﾏｼﾀ!': 'ACCESS FAILED!',
    'ｲﾏﾏﾃﾞﾉ ﾃﾞｰﾀ ｶﾞ': 'ALL EXISTING DATA',
    'ｽﾍﾞﾃ ｳｼﾅﾜﾚﾏｽｶﾞ': 'WILL BE LOST. OK?',
}

MEMCARD = {k.strip(): v for k, v in MEMCARD0.items()}

PHRASES = ['WHO AM I?', 'WHO ARE U?', 'WHO IS IT?', 'TELL ME', 'WHERE AM I?', 'ODD PLACE', 'DASH!',
           'RUN!', 'FIST UP', 'KEEP FIGHT', 'STAY!', 'NO LOOK', 'SWING FIST', 'COMING', 'BORING',
           'NO PEPPERS', 'THEY WATCH', 'COOL?', "DON'T SAY!", 'HATE ALL', 'COME ON', 'YOU TOO',
           'FORGET IT', 'SORRY', 'MY TURN NEXT', 'ADULT TEETH', 'GIVE BACK', 'NONE KNOWS', "I'M EMPTY",
           'SLEEPY', 'DAWN', 'FEAR DUSK', "IT'S OKAY", 'HURRY DAWN', 'GUTS!', "WHAT'S UP?", 'TRAITOR',
           'NOT IT', 'NOR IT', 'NOT ANY', 'ALL BAD', 'WHICH ONE?', 'WANT MORE', "DON'T NEED", 'MAYBE',
           'STOP IT', 'NO IDEA', 'PLAY LATER', 'FRIENDS?', 'LIES', 'LEAVE', 'GROW UP', 'TELL ME...',
           'BROKEN', 'NOTHING...', 'JUSTICE', 'FOES', 'GO AWAY', 'UGH', 'WONDER?', 'WHY?', 'BE A KID']

# ---- katakana -> romaji ----
K = {}
_base = ('ｱa ｲi ｳu ｴe ｵo ｶka ｷki ｸku ｹke ｺko ｻsa ｼshi ｽsu ｾse ｿso ﾀta ﾁchi ﾂtsu ﾃte ﾄto '
         'ﾅna ﾆni ﾇnu ﾈne ﾉno ﾊha ﾋhi ﾌfu ﾍhe ﾎho ﾏma ﾐmi ﾑmu ﾒme ﾓmo ﾔya ﾕyu ﾖyo '
         'ﾗra ﾘri ﾙru ﾚre ﾛro ﾜwa ｦo ﾝn ｧa ｨi ｩu ｪe ｫo ｬya ｭyu ｮyo')
for t in _base.split():
    K[t[0]] = t[1:]
DAK = {'k': 'g', 's': 'z', 't': 'd', 'h': 'b', 'f': 'b', 'c': 'j'}
HAN = {'h': 'p', 'f': 'p'}


def romaji(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ''
        if c in K:
            r = K[c]
            if nxt == 'ﾞ':
                if r == 'shi': r = 'ji'
                elif r == 'chi': r = 'ji'
                elif r == 'tsu': r = 'zu'
                elif r[0] in DAK: r = DAK[r[0]] + r[1:]
                elif r == 'u': r = 'vu'
                i += 1
            elif nxt == 'ﾟ':
                if r[0] in HAN: r = HAN[r[0]] + r[1:]
                i += 1
            if c in 'ｬｭｮ' and out and out[-1].endswith('i'):
                p = out.pop()
                p = p[:-1]
                if p in ('sh', 'ch', 'j'):
                    r = r[1:]
                out.append(p + r)
            else:
                out.append(r)
        elif c == 'ｯ':
            out.append('*')
        elif c in 'ｰ-':
            if out and out[-1]:
                out[-1] = out[-1]
        else:
            out.append({'･': '.', '｢': '"', '｣': '"', '｡': '.', '､': ','}.get(c, c))
        i += 1
    s2 = ''.join(out)
    s2 = re.sub(r'\*(.)', lambda m: m.group(1) + m.group(1), s2).replace('*', '')
    s2 = s2.replace('ou', 'o').replace('uu', 'u')
    return s2.upper()


def credit(s, room):
    """romanise one credit string so that it fits `room` bytes (excluding NUL)."""
    br = s.startswith('[')
    core = s.strip('[]')
    parts = core.split(' ')
    if len(parts) == 2:
        sur, giv = romaji(parts[0]), romaji(parts[1])
        cands = ['%s %s' % (giv, sur), '%s.%s' % (giv[0], sur), sur]
    else:
        r = romaji(core)
        cands = [r]
    for c in cands:
        if br: c = '[' + c + ']'
        if len(c) <= room:
            return c
    c = cands[-1]
    if br:
        c = '[' + c[:room - 2] + ']'
    return c[:room]


def _slots(b, start, end):
    out = []; i = start
    while i < end:
        if b[i] == 0:
            i += 1; continue
        j = b.index(b'\0', i); k = j
        while k < end and b[k] == 0: k += 1
        out.append((i, k - i - 1, b[i:j]))
        i = k
    return out


def is_kana(raw):
    return any(0xa6 <= x <= 0xdf for x in raw)


def patch_exe(b):
    b = bytearray(b)
    n = 0
    for i, room, raw in _slots(b, 0x64174, 0x6451c):
        t = raw.decode('cp932').strip()
        if t in MEMCARD:
            new = MEMCARD[t]
            assert len(new) <= 23, new
            pad = (min(room, 23) - len(new)) // 2
            new = (' ' * max(0, pad) + new)[:room]
            b[i:i + room + 1] = new.encode('ascii').ljust(room + 1, b'\0')
            n += 1
    return bytes(b), n


def patch_g00_023(b):
    b = bytearray(b)
    end = b.find(bytes.fromhex('bc890f80'))
    sl = _slots(b, 0x1c, end)
    assert len(sl) == len(PHRASES) == 62, (len(sl), len(PHRASES))
    for (i, room, raw), new in zip(sl, PHRASES):
        assert len(new) <= room, (new, room)
        b[i:i + room + 1] = new.encode('ascii').ljust(room + 1, b'\0')
    return bytes(b)


def patch_g00_001(b):
    b = bytearray(b)
    start = b.find('ｱｽｷ-'.encode('cp932'))
    # credits pool: strings until a long run of non-text
    i = start; n = 0; cnt = 0
    while i < len(b):
        if b[i] == 0:
            i += 1; continue
        j = b.find(b'\0', i)
        raw = bytes(b[i:j])
        if not all(0x20 <= x < 0x7f or 0xa1 <= x <= 0xdf for x in raw):
            break
        k = j
        while k < len(b) and b[k] == 0: k += 1
        room = k - i - 1
        if is_kana(raw):
            t = raw.decode('cp932')
            new = {'ｱｽｷ-': 'ASCII', 'ｸﾞﾗｽﾎｯﾊﾟ-': 'GRASSHOPPER', 'ﾏﾆﾌｧｸﾁｭｱ': 'MANUFACTURE'}.get(t) or credit(t, room)
            new = new[:room]
            b[i:i + room + 1] = new.encode('ascii').ljust(room + 1, b'\0')
            cnt += 1
        i = k
    return bytes(b), cnt


if __name__ == '__main__':
    e = open(os.path.join(ROOT, 'work/orig/SLPS_023.20'), 'rb').read()
    ne, n = patch_exe(e); print('exe msgs', n)
    g = open(os.path.join(ROOT, 'work/files/g00/001.bin'), 'rb').read()
    ng, c = patch_g00_001(g); print('credits', c)
    for m in re.finditer(rb'[\x20-\x7e]{3,}', ng[0x170:0x170 + 0x1400]):
        pass
    print(ng[0x170:0x170 + 600])
    patch_g00_023(open(os.path.join(ROOT, 'work/files/g00/023.bin'), 'rb').read())
    print(romaji('ﾖｼﾀﾞ'), romaji('ﾎﾂﾞﾐ'), romaji('ｼｮｳｲﾁ'), romaji('ｼﾞｭﾝ'), romaji('ﾏｯｸｽ'), romaji('ﾁｮｺ'))
