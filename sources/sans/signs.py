from functools import cache
from unicodedata import normalize
from mono.letters import draw, stroke
from mono.rules import EMPTY
STILL = set('✓✔✗✘✕✖☐☑☒■□▪▫◆◇◦⌘⌥⌃⎋⏎⌫⌦␣∅∘∠')
GROWN = dict.fromkeys('✓✔☐☑☒∅', (1.24, 318, 355)) | dict.fromkeys('✗✘', (1.06, 330, 330)) | {'✕': (1.2, 300, 355), '✖': (1.2, 300, 355), '⌘': (1.24, 355, 355), '⌫': (1.24, 355, 355), '⌦': (1.24, 355, 355), '⌃': (1.2, 355, 355), '⎋': (1.16, 340, 355), '⌥': (1.24, 330, 355), '∠': (1.24, 0, 0)}
MATH = set('<>≤≥¬≡')
LOOK, SLOPED = (True, (20, 12))

def split(c, t):
    a = [c]
    while len(a[-1]) > 1:
        a.append([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a[-1], a[-1][1:])])
    return ([x[0] for x in a], [x[-1] for x in a[::-1]])
MARKS = {'̀': 'ò', '́': 'ó', '̂': 'ô', '̃': 'õ', '̄': 'ō', '̆': 'ă', '̇': 'ċ', '̈': 'ö', '̊': 'å', '̋': 'ő', '̌': 'č', '̧': 'ç', '̨': 'ą', '\u0326': 'ș'}
RISE = 180

def mark(m, w):
    base = normalize('NFD', MARKS[m])[0]
    own = hand('.', w)[:3]
    return draw(MARKS[m], w, LOOK, own)[len(draw(base, w, LOOK, own)):]

def rows(P, lo, hi):
    pts = [split(c, t / 16)[0][-1] for k in P for c in k for t in range(17)]
    xs = [x for x, y in pts if lo <= y <= hi]
    return (min(xs), max(xs))
SIDES = {'&': ((44, 34), SLOPED), '.': ((52, 42),) * 2, ',': ((44, 34), (52, 42)), ':': ((56, 46),) * 2, ';': ((48, 38), (56, 46)), '!': ((74, 60),) * 2, "'": ((60, 50),) * 2, '"': ((60, 50),) * 2, '-': ((50, 40),) * 2, '_': ((0, 0),) * 2, '(': ((60, 48), (24, 18)), ')': ((24, 18), (60, 48)), '[': ((74, 60), (24, 18)), ']': ((24, 18), (74, 60)), '{': ((24, 18), (24, 18)), '}': ((24, 18), (24, 18)), '/': (SLOPED,) * 2, '\\': (SLOPED,) * 2, '|': ((90, 70),) * 2, '?': ((36, 28),) * 2, '*': ((40, 30),) * 2, '%': ((44, 34),) * 2, '@': ((44, 34),) * 2, '#': ((30, 22),) * 2, '$': ((44, 34),) * 2, '=': ((56, 46),) * 2, '+': ((50, 40),) * 2, '<': ((50, 40),) * 2, '>': ((50, 40),) * 2, '~': ((56, 46),) * 2, '^': ((50, 40),) * 2, '`': ((40, 30),) * 2, '–': ((30, 30),) * 2, '—': ((0, 0),) * 2, '“': ((44, 34),) * 2, '‘': ((44, 34),) * 2, '¡': ((74, 60),) * 2} | dict.fromkeys('∈∉∋⊂⊃⊆⊇∪∩∥∧∨∝≡≅⊥∠∘', ((80, 70),) * 2)
FIGURE = 584

def size(P):
    pts = [p for k in P for c in k for p in (c if len(c) == 2 else [split(c, t / 16)[0][-1] for t in range(17)])]
    return (min((x for x, _ in pts)), max((x for x, _ in pts)))

def shifted(P, dx):
    return [[[(x + dx, y) for x, y in c] for c in k] for k in P]
CIRCLE = 542 / 488
FAT, WIDE, EDGE = (1000, 1.73, 878)
LIGHTER = {'₱': (.85, .43), '∝': (.62, .62), '≡': (1, .6), '≤': (1, .62), '≥': (1, .62), '≅': (1, .5), '€': (1, .62), '¥': (1, .66), '°': (.62, .62), '∈': (1, .72), '∉': (.8, .66), '∋': (1, .72), '⊆': (1, .6), '⊇': (1, .6), '₿': (.9, .8), '⌫': (.8, .8), '⌦': (.8, .8), '↔': (1, 1), '⇐': (1, .8), '⇒': (1, .8), '⇔': (1, .8), '«': (.86, .86), '»': (.86, .86)} | {'₦': (.7, .6)} | dict.fromkeys('₴₹₩₮₭₲₸₽₺₡₵', (.85, .6))
FINER = {'∝': (.8, .8), '€': (1, .74), '¥': (1, .8), '₴': (.95, .8), '₹': (.95, .84), '₩': (.85, .78), '₮': (.95, .74), '₦': (.85, .8), '₽': (.95, .73), '₺': (.95, .78), '₡': (.9, .9)}
LAST = ((188, 143, 121), (200, 160, 139), 1.58)
ULTRA, MOST = 1300, ((300, 168, 146), (306, 168, 150), 2.12)
CLOSE = {c: 107 for c in 'aegsæœß§'} | {c: 122 for c in 'S$&@%8RB'}
INK = [0, False]

def hand(c, w):
    if w > FAT:
        t = (w - FAT) / (ULTRA - FAT); a, b = hand(c, FAT), heavy(c, MOST)
        return tuple(p + (q - p) * t for p, q in zip(a, (*b[:3], pull(c, MOST))))
    if w > EDGE:
        t = (w - EDGE) / (FAT - EDGE)
        a, b = (hand(c, EDGE), heavy(c, LAST))
        return (a[0] + (b[0] + INK[0] - a[0]) * t, a[1] + (b[1] + INK[0] * b[1] / b[0] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (pull(c, LAST) - a[3]) * t)
    q = (w - 400) / 300
    if w <= 600:
        V, B = stroke(q)
        return (V + INK[0], B + INK[0] * B / V, q, 1 + (CIRCLE - 1) * max(0, 300 - w) / 200 if c not in MATH and pull(c) > 1 else 1)
    t = (w - 600) / (FAT - 600)
    mix = lambda a, b: a + (b - a) * t
    big = c.isupper() or c.isdigit()
    V, B = (mix(stroke(2 / 3)[0], 188 if not big else 202), mix(stroke(2 / 3)[1], CLOSE.get(c, 128 if not big else 143)))
    f = 1 - 0.1 * t if c == '4' else 1
    return (V * f + INK[0], B * f + INK[0] * B / V, 2 / 3 + t * 2 / 3, mix(1, pull(c)) if c not in MATH else 1 + (pull(c) - 1) * t * min(1, max(.1, (w - 760) / 100)))

def plain(c, w, k, end):
    V, B, q, _ = (77, 77, 0, 0) if w == 400 else heavy(c, end)
    own = (V / k, B, q, k)
    return draw(c, w, LOOK, own)

def heavy(c, end):
    big = c.isupper() or c.isdigit()
    f = 0.9 if c == '4' else 1
    V, B, near = end[1 if big else 0]
    if (end is MOST and c in LIGHTER) or (end is LAST and c in FINER and INK[1]): a, b = (LIGHTER if end is MOST else FINER)[c]; return (V * a, B * b, 4 / 3, 0)
    return (V * f, (near if c in CLOSE else B) * f, 4 / 3, 0)

def pull(c, end=((188, 128, 107), (202, 143, 122), WIDE)): return pulled(c, end, INK[1])
@cache
def pulled(c, end, fine):
    if c.isdigit() and c != '0':
        return pull('0', end)
    if ord(c) in EMPTY or 8592 <= ord(c) <= 8703 or c in STILL:
        return 1
    lo, hi = size(plain(c, 400, 1, end))
    want = (hi - lo) * end[2]
    k = 1.2
    for _ in range(14):
        lo, hi = size(plain(c, FAT, k, end))
        k = max(1, (k + want / (hi - lo)) / 2)
    return k

def wider(P, k):
    if k == 1:
        return P
    out = []
    for p in P:
        xs, ys = zip(*[q for c in p for q in c])
        m = (min(xs) + max(xs)) / 2
        dot = len(p) == 4 and all((len(c) == 4 for c in p)) and (abs(max(xs) - min(xs) - max(ys) + min(ys)) < 1)
        out.append([[(m * k + (x - m) * (1 if dot else k), y) for x, y in c] for c in p])
    return out

def shaped(c, w, ink=0, air=0):
    P, wide = letter(c, w)
    if not P:
        return (P, wide + air * 1.5)
    if ink:
        INK[0] = ink
        try:
            Q = letter(c, w)[0]
        finally:
            INK[0] = 0
        P = shifted(Q, (sum(size(P)) - sum(size(Q))) / 2)
    return (P, wide) if 8592 <= ord(c) <= 8703 else (shifted(P, air), wide + 2 * air)

def letter(c, w):
    V, B, q, k = hand(c, w)
    big, low, mid = GROWN.get(c, (1, 0, 0)); own = (V / k / big, B / big, q, k)
    z = lambda a, b: a + (b - a) * q
    P = [[[(x * big, mid + (y - low) * big) for x, y in e] for e in g] for g in wider(draw(c, w, LOOK, own), k)]
    if c.isdigit():
        wide = 488 * k + FIGURE - 488 - max(0, k - 1) * 110
        return (shifted(P[:-1] if c == '0' else P, (wide - 600 * k) / 2), wide)
    if 8592 <= ord(c) <= 8703:
        return (P, 600)
    left, right = SIDES.get(c, ((44, 34), (44, 34)))
    lo, hi = size(P)
    return (shifted(P, z(*left) - lo), z(*left) + hi - lo + z(*right))
