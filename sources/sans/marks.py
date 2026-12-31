import json, lzma
from functools import cache
from math import asin, ceil, cos, pi, radians, sin, tan
from pathlib import Path
from unicodedata import normalize
from shapely.affinity import translate
from shapely.geometry import box
from mono.laws import shape
from mono.lean import FLOOR, STEP
from . import italic
from .rules import characters
AT = 100, 309.1, 409.1, 609.1, 800, 900, 1000
STROKE = 22, 50, 66, 94, 98, 106, 120
AIR = 66, 66, 66, 60, 60, 60, 60
HIGH = 132, 134, 138, 160, 164, 172, 186
SLANT, ROOF = 22, 44
BENT = 1, .92, .88, .8, .77, .75, .7
LOW = 538
def at(w, v): w = min(max(w, AT[0]), AT[-1]); return next(a + (b - a) * (w - p) / (q - p) for a, b, p, q in zip(v, v[1:], AT, AT[1:]) if w <= q)
NOW = [1]
def numbers(w): return max(22, at(w, STROKE) * NOW[0]), at(w, AIR), at(w, HIGH)
def bent(w): return max(22, numbers(w)[0] * at(w, BENT))
def ring(p): return [[a, b] for a, b in zip(p, p[1:] + p[:1])]
def moved(P, dx, dy=0): return [[[(x + dx, y + dy) for x, y in e] for e in g] for g in P]
def turned(P, y): return [[[(-x, 2 * y - v) for x, v in e] for e in g] for g in P]
def mirrored(P): return [[[(-x, y) for x, y in e[::-1]] for e in g[::-1]] for g in P]
def arc(cx, cy, r, a, b, n):
    out = []; d = (b - a) / n; k = 4 / 3 * tan(radians(d) / 4) * r
    for i in range(n):
        p, q = radians(a + d * i), radians(a + d * (i + 1)); out.append([(cx + r * cos(p), cy + r * sin(p)), (cx + r * cos(p) - k * sin(p), cy + r * sin(p) + k * cos(p)), (cx + r * cos(q) + k * sin(q), cy + r * sin(q) - k * cos(q)), (cx + r * cos(q), cy + r * sin(q))])
    return out
def tube(start, pieces, m):
    left, right, here = [], [], start
    for p in pieces:
        if p[0] == 'l':
            x, y = p[1:]; d = ((x - here[0]) ** 2 + (y - here[1]) ** 2) ** .5; n = -(y - here[1]) / d * m / 2, (x - here[0]) / d * m / 2
            left.append([(here[0] + n[0], here[1] + n[1]), (x + n[0], y + n[1])]); right.append([(here[0] - n[0], here[1] - n[1]), (x - n[0], y - n[1])]); here = x, y
        else:
            _, cx, cy, r, a, b = p; s = 1 if b > a else -1; n = max(1, ceil(abs(b - a) / 90 - .01)); left += arc(cx, cy, r - s * m / 2, a, b, n); right += arc(cx, cy, r + s * m / 2, a, b, n); here = cx + r * cos(radians(b)), cy + r * sin(radians(b))
    back = [e[::-1] for e in right[::-1]]; return [left + [[left[-1][-1], back[0][0]]] + back + [[back[-1][-1], left[0][0]]]]

def slant(w, h=None, by=SLANT): m, _, H = numbers(w); h = h or H; t = m / cos(radians(by)) / 2; d = h * tan(radians(by)) / 2; return [ring([(-d - t, 0), (d - t, h), (d + t, h), (-d + t, 0)])]
def acute(w, h=None): return slant(w, h)
def grave(w, h=None): return mirrored(slant(w, h))
def hat(w, h=None):
    m, _, H = numbers(w); h = h or H; a = radians(ROOF); t = m / cos(a); r = (h - m) * tan(a); f = t - m * tan(a); return [ring([(-r - t, 0), (-f, h), (f, h), (r + t, 0), (r, 0), (0, h - m), (-r, 0)])]
def caron(w, h=None): return turned(hat(w, h), (h or numbers(w)[2]) / 2)
def bar(w, h=None): m, *_ = numbers(w); d = wide(w) / 2; return [ring([(-d, 0), (-d, m), (d, m), (d, 0)])]
def wide(w): return max(x for e in hat(w)[0] for x, _ in e) * 2
def double(w): m, a, h = numbers(w); d = (m + a * .8) / cos(radians(SLANT)) / 2; return moved(slant(w), -d) + moved(slant(w), d)
def back(P): return [[e[::-1] for e in g[::-1]] for g in P]
def cup(w, h=None):
    m, _, H = numbers(w); h = h or H; c = wide(w) * .46 - m / 2; s = h - m / 2; R = max((c * c + s * s) / (2 * s), s); y = m / 2 + R; out = []
    for r, way in ((R + m / 2, 1), (R - m / 2, -1)): p = asin((y - h) / r) * 180 / pi; q = 180 + p; part = arc(0, y, r, q, 360 - p, 2); out.append(part if way > 0 else [e[::-1] for e in part[::-1]])
    return back([out[0] + [[out[0][-1][-1], out[1][0][0]]] + out[1] + [[out[1][-1][-1], out[0][0][0]]]])
def halo(w, h=None): m, a = bent(w), numbers(w)[1]; r = a * (.8 if h is None else .55); out = [arc(0, r + m, r + m, 0, 360, 4), [e[::-1] for e in arc(0, r + m, r, 0, 360, 4)[::-1]]]; return back(out)
def hook(w, h=None):
    m, _, H = numbers(w); r = m / 2 + at(w, (26, 20, 16, 13, 14, 15, 17)); h = max(h or H, 1.56 * (r + m / 2)); y = h - m / 2 - r; q = radians(SLANT); x, z = r * cos(q), y - r * sin(q); d = (z + m) * tan(q); near = at(w, (44, 46, 48, 58, 62, 66, 76))
    P = tube((-near, h - m / 2), [('l', 0, h - m / 2), ('a', 0, y, r, 90, -SLANT), ('l', x - d, -m)], m)[0]; g = [list(map(tuple, e)) for e in P]
    level = lambda p, q: (p[0] + (q[0] - p[0]) * p[1] / (p[1] - q[1]), 0); i = len(g) // 2 - 1; g[i - 1][1] = level(*g[i - 1]); g[i + 1][0] = level(g[i + 1][1], g[i + 1][0]); g[i] = [g[i - 1][1], g[i + 1][0]]
    l, u = ends([g]); return moved([g], -(l + u) / 2)
def cedilla(w):
    m = bent(w); r = m / 2 + at(w, (34, 27, 24, 21, 21, 21, 22)); y = -at(w, (44, 40, 36, 24, 22, 20, 16)) - m / 2; d = r * .75
    return [ring([(-m / 2, y), (-m / 2, 20), (m / 2, 20), (m / 2, y)])] + tube((-m / 2, y), [('l', d * .4, y), ('a', d * .4, y - r, r, 90, -90), ('l', -r - m * .55, y - 2 * r)], m)
def ogonek(w):
    m = bent(w); r = m / 2 + at(w, (44, 36, 32, 26, 28, 28, 30)); return moved(tube((r * .5, 0), [('a', r * .5, -r, r, 90, 270), ('l', r * .5 + m * .75, -2 * r)], m), 0, -m * .2)
def horn(w, x, y, far, top):
    m, *_ = numbers(w); r = m / 2 + at(w, (34, 22, 18, 12, 14, 14, 16)); return tube((x, y), [('l', far - r, y), ('a', far - r, y + r, r, -90, 0), ('l', far, top)], m)

def wave(w, h=None):
    m, *_ = numbers(w); k = NOW[0] if h else 1; rise = at(w, WAVES[0]) * k; r = m / 2 + at(w, WAVES[1]) * k; d, e = (wide(w) * at(w, WAVES[2]) - m) / 2 - r, r - rise / 2; lo, hi = 0, 1.5
    for _ in range(40): q = (lo + hi) / 2; lo, hi = (lo, q) if (d - r * sin(q)) * sin(q) > (r * cos(q) - e) * cos(q) else (q, hi)
    b = 90 - q * 180 / pi; P = tube((-d - r, -e), [('a', -d, -e, r, 180, b), ('l', d - r * sin(q), e - r * cos(q)), ('a', d, e, r, 180 + b, 360)], m); return moved(P, 0, -tall(P)[0])
WAVES = (62, 60, 60, 66, 68, 72, 78), (50, 34, 28, 26, 26, 27, 30), (1, 1, 1, 1.04, 1.04, 1.04, 1.04)

GRAVE, ACUTE, HAT, WAVE, BAR, CUP, HALO, DOUBLE, CARON, CEDILLA, OGONEK, HOOK, HORN, DOT, COMMA = map(chr, (0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x30a, 0x30b, 0x30c, 0x327, 0x328, 0x309, 0x31b, 0x323, 0x326))
OVER = {GRAVE: grave, ACUTE: acute, HAT: hat, WAVE: wave, BAR: bar, CUP: cup, HALO: halo, DOUBLE: double, CARON: caron, HOOK: hook}
def comma(w): m, a, h = numbers(w); return moved(slant(w, h * .86, 22), 0, -h * .86 - a * .8)
UNDER = {CEDILLA: cedilla, OGONEK: ogonek, COMMA: comma}
SMALL, SHORT = (.84, .84, .84, .8, .74, .72, .68), (112, 112, 114, 122, 116, 114, 112)
LOW = {f'{n}.low': m for n, m in (('grave', GRAVE), ('acute', ACUTE), ('hat', HAT), ('wave', WAVE), ('bar', BAR), ('cup', CUP), ('caron', CARON), ('hook', HOOK), ('ring', HALO))}
LOWER = {m: n for n, m in LOW.items()}
DRAWN = {*OVER, *UNDER, HORN, *LOW}
ASIDE, ROOFS = {GRAVE, ACUTE, HOOK}, {HAT, HALO}

VIETNAMESE = [chr(c) for c in (0x1a0, 0x1a1, 0x1af, 0x1b0, *range(0x1ea0, 0x1ef2), *range(0x1ef4, 0x1efa))]
RANGE = {*map(ord, VIETNAMESE), ord(HOOK), ord(HORN)}
HORNED = set('ơưƠƯ')
LINE, TAILED = 'ibelow.line', 'iogonek.line'
TONOS = 'ΆΈΉΊΌΎΏ'
ALONE = {'´': ACUTE, '`': GRAVE, 'ˆ': HAT, 'ˇ': CARON, '˘': CUP, '˚': HALO, '˛': OGONEK, '˜': WAVE, '˝': DOUBLE, '¯': BAR, '¸': CEDILLA, '΅': ACUTE}
def new(c):
    from .world import SAME
    if c in TONOS or c in ALONE: return True
    if len(c) > 1 or c in SAME: return False
    b, *m = normalize('NFD', c)
    if not m or not b.isalpha(): return False
    if c in VIETNAMESE: return True
    return all(k in DRAWN or k in '\u0307\u0308\u0323\u0331' for k in m) and any(k in DRAWN for k in m)
def pieces(c):
    if c in (LINE, TAILED): return ['ı', DOT if c == LINE else OGONEK]
    b, *m = normalize('NFD', c)
    if m == [CARON] and b in 'dltL' or m == [CEDILLA] and b in 'GKLNRgklnr': return [b, COMMA]
    from .world import SAME
    over = [k for k in m if k not in UNDER and k not in (DOT, '\u0331', HORN)]
    if '\u0308' in m: b = normalize('NFC', b + '\u0308'); m.remove('\u0308')
    elif over: b = {'i': 'ı', 'j': 'ȷ', 'і': 'ı', 'ј': 'ȷ'}.get(b, b)
    if HORN in m: b = normalize('NFC', b + HORN); m.remove(HORN)
    two = len(over) > 1; return [SAME.get(b, b)] + [LOWER[k] if two and k in LOWER else k for k in m]
@cache
def every(): return [c for c in map(chr, characters()) if new(c)]
@cache
def composed(): return {c: pieces(c) for c in [*every(), LINE, TAILED] if c not in HORNED and c not in TONOS and c not in ALONE}

def leaned(P, s): return [[[(x + (y - FLOOR) * s, y) for x, y in e] for e in g] for g in P]
def by(): return STEP if italic.ON else 0
def tall(P): ys = [y for g in P for e in g for _, y in e]; return min(ys), max(ys)
def ends(P): xs = [x for g in P for e in g for x, _ in e]; return min(xs), max(xs)
def loose(c, w):
    if c in LOW:
        NOW[0] = at(w, SMALL)
        try: P = OVER[LOW[c]](w, at(w, SHORT))
        finally: NOW[0] = 1
    elif c == HORN: P = moved(horn(w, -70, 480, 0, 700), 0)
    else: P = {**OVER, **UNDER}[c](w)
    up = 0 if c in UNDER or c == HORN else FOOT + at(w, AIR) * (.75 if LOW.get(c, c) == HALO else 1); return leaned(moved(P, -290, up), by())
FOOT = 538
HELD = Path(__file__).resolve().parents[1] / 'widths.json.xz'
@cache
def held(): return json.loads(lzma.decompress(HELD.read_bytes()))
def released(c, w, size=14):
    if c is None: return 0
    h = held(); f = f"variable/RapierSans{'-Italic' * italic.ON}[GRAD,opsz,wght].ttf {w} {size} 0"; v = h['sets'][h['files'][f]].get(str(ord(c))); return v and v / 2
DRAWN_AT = {100: 100, 309.1: 300, 409.1: 400, 609.1: 700}
def named(w): return w if w >= 800 else DRAWN_AT[min(DRAWN_AT, key=lambda v: abs(v - w))]
def room(c, base, w, always=False):
    if w < 800 and not always or len(c) > 1 or c in VIETNAMESE: return 0
    if w < 800: w = named(w)
    if w == 880: return room(c, base, 800, always) * .2 + room(c, base, 900, always) * .8
    a, b = released(c, w), released(base, w); return a - b if a is not None and b is not None else 0

def rows(P, lo, hi):
    from .signs import rows
    return rows(P, lo, hi)
def rowed(P, lo, hi): a, b = rows(P, lo, hi); return [ring([(a, lo), (a, hi), (b, hi), (b, lo)])]
def near(a, b, dx, dy): return translate(b, dx, dy).distance(a)
def step(a, b, dx, dy, air, way):
    if near(a, b, dx, dy) >= air: return dx
    d = next(d for d in range(4, 900, 4) if near(a, b, dx + d * way, dy) >= air); lo, hi = d - 4, d
    for _ in range(12): m = (lo + hi) / 2; lo, hi = (lo, m) if near(a, b, dx + m * way, dy) >= air else (m, hi)
    return dx + hi * way
def put(c, w, look):
    if c in DRAWN: return loose(c, w), 0
    s = by(); up = lambda P: leaned(P, -s); root = {'ơ': 'o', 'ư': 'u', 'Ơ': 'O', 'Ư': 'U'}.get(c)
    if root:
        P, wide = look(root, w); Q = up(P); m, air, _ = numbers(w); far = ends(Q)[1]; top = 710 if root.isupper() else 530; big = top - 530
        if root in 'oO': z = shape(Q).intersection(box(0, top - m * 1.05, 2 * far, top - m * .95)).bounds[2]; x, y, end = z - m * .8, top - m, far + m * .2 + at(w, (34, 26, 22, 18, 24, 26, 34))
        else: x, y, end = far - m * .6, top - m / 2, far + m / 2 + at(w, (52, 44, 40, 36, 44, 48, 60))
        return P + leaned(horn(w, x, y, end, top + air + m * .55), s), wide + at(w, (6, 7, 7, 14, 14, 14, 18) if root in 'oO' else (9, 11, 12, 15, 16, 16, 22))
    if c in ALONE:
        wide = room(c, None, w, True); P = loose(ALONE[c], w) if c != '΅' else None
        if P is None: P = look('\u0308', w)[0]; K = loose('acute.low', w); y = tall(P)[1] + numbers(w)[1] * .7 - tall(K)[0]; P = P + moved(K, y * s, y)
        return moved(P, 290 + wide / 2), wide
    if c in TONOS:
        d = normalize('NFD', c)[0]; from .world import SAME; d = SAME.get(d, d); P, wide = look(d, w); Q = up(P); K = moved(up(loose(ACUTE, w)), 290); air = numbers(w)[1] * .75; more = room(c, d, w, True)
        x = step(shape(Q), shape(K), ends(Q)[0], 0, air, -1); need = 14 - ends(K)[0] - x; more = more if w >= 800 else max(need, 0); return moved(P, more) + leaned(moved(K, max(x + more, 6 - ends(K)[0]) if w >= 800 else x + more), s), wide + more
    base, *names = pieces(c); P, wide = look(base, w); d = normalize('NFD', c)[0]; root = base if base in ('ı', 'ȷ') else d; Q = up(P); bare = up(look(root, w)[0]); n = len(bare); tail = OGONEK in names
    side = names == [COMMA] and d in 'dltL' and normalize('NFD', c)[1] == CARON; more = room(c, d, w, side); shift = 0 if tail or side else more / 2; P, Q, bare, wide = moved(P, shift), moved(Q, shift), moved(bare, shift), wide + more; out = list(P); _, air, _ = numbers(w)
    high = 710 if d.isupper() else 710 if d in 'bdfhkl' else tall(bare)[1] if d == 't' else 530; lift = high - 530; a, z = ends(bare) if d in 'ØøÆæ' else rows(bare, high - 130, high + 12); middle = (a + z) / 2 - (at(w, (6, 6, 6, 5, 4, 4, 4)) if d == 'a' else 0); a, z = rows(bare, -20, 40); foot = (a + z) / 2
    first = None
    if '\u0308' in normalize('NFD', c): first = Q[n:]
    over = []
    for name in names:
        K = moved(up(look(name, w)[0]), 290)
        if name in (DOT, '\u0331', CEDILLA): x, y = foot, 0
        elif name == COMMA and side: b, t = tall(K); y = 0; K = moved(K, 0, FOOT + air - b if d == 't' else high - t); b, _ = tall(K); x = step(shape(bare), shape(K), ends(rowed(bare, b, 720))[1], 0, air * .7, 1)
        elif name == COMMA and d == 'g': b, t = tall(K); x, y = middle, FOOT + air - b
        elif name == COMMA: x, y = foot, tall(bare)[0] if tall(bare)[0] > -40 else 0
        elif name == OGONEK: m = bent(w); x, y = (z - m * .7, 0) if d in 'AEaui' else (foot + (z - a) * .2, 0) if d in 'e' else (foot, 0)
        else: over.append(K); continue
        if name == DOT and d == 'y': x = step(shape(bare), shape(K), x, y, air * .7, 1)
        if name == DOT and w >= 880: y = min(0, (max(-20, tall(bare)[0]) if d != 'y' else 0) - 36 - tall(K)[1])
        out += leaned(moved(K, x, y), s)
    if over and names[-len(over)] in (HALO, LOWER[HALO]) and d.islower(): lift += max(0, air * .75 - near(shape(bare), shape(over[0]), middle, lift))
    if len(over) == 1 and first is None:
        x = middle
        if base in HORNED: x = step(shape(Q[n:]), shape(over[0]), x, lift, air * .75, -1)
        out += leaned(moved(over[0], x, lift), s)
    elif over:
        K = over[-1]; A = first or moved(over[0], middle, lift); low, top = tall(A); one = normalize('NFD', c)[-2]; m = LOW.get(names[-1], names[-1]); most = 1086 if d.isupper() else 9e3
        if one in ROOFS and m in ASIDE: y = low + (top - low) * .3 - tall(K)[0]; x = step(shape(A), shape(K), middle, y, air * .7, 1); side = -.3 * max(0, x + ends(K)[1] - ends(A)[1])
        else: y = min(top + air * .8, most - tall(K)[1] + tall(K)[0]) - tall(K)[0]; x, side = middle, 0
        if first is None: out += leaned(moved(A, side), s)
        out += leaned(moved(K, x + side, y), s)
    return out, wide
