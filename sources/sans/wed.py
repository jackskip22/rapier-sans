from math import cos, hypot, radians, sin
from unicodedata import normalize
from mono.lean import FLOOR, STEP
from .floats import SQUARE
from . import icons, italic, marks, ringed
from .black import LOW, over
from .signs import rows, size

BELOW = {'\u0323': '\u0307', '\u032e': '\u0306'}
ENDS = {'Ĳ': 'IJ', 'ĳ': 'ij', 'ij.line': 'ıȷ', 'ﬁ': 'fi', 'ﬂ': 'fl'}
DOTTED = {'Ŀ': ('L', 'dot.cat.cap'), 'ŀ': ('l', 'dot.cat')}
TIED = {*ENDS, *DOTTED, *marks.every(), marks.LINE, marks.TAILED, *marks.DRAWN}
SIGNS = set('₱‽⁂✝☦‒₨₤฿₼₫‖⟨⟩\u0375')
JOINTS = set('ҠҡҤҥ')
KERN = {'fi': ((-48, -24, -19, -10, 0, 0, 0), (-61, -38, -33, -24, -9, -5, 4)), 'fl': ((-42, -18, -15, -8, 4, 7, 0), (-54, -32, -29, -22, 0, 0, 4)), 'ij': ((-32, -14, -24, -45, -73, -83, -21), (-30, -13, -22, -42, -55, -63, -13)), 'IJ': ((-18, -20, -22, -25, -21, -21, 0), (-18, -21, -23, -26, -23, -24, 0)), 'Rs': ((-11, -11, -11, -11, -15, -16, -26), (-12, -12, -13, -13, -17, -18, -28))}
CUT = {'Ҙ': 'З\u0327', 'ҙ': 'з\u0327', 'Ӹ': 'Ы\u0308', 'ӹ': 'ы\u0308'}
FEET = '\u0323\u0327\u032e\u0331'
HEADS = '\u0301\u0304'

def split(c):
    if c in CUT: return CUT[c][0], CUT[c][1]
    b, *m = normalize('NFD', c); return (normalize('NFC', b + ''.join(m[:-1])), m[-1]) if m else (c, None)
def made(c):
    if c in SQUARE: return False
    if c in ringed.ALL or c in icons.SIGNS or c in ('zero.zero', 'ij.line'): return True
    if c in TIED: return True
    if len(c) > 1: return False
    if c in BELOW or c in TIED or c in SIGNS or c in JOINTS or c in CUT: return True
    b, *m = normalize('NFD', c); return ord(c) >= 0x100 and (len(m) == 2 and b.isascii() or len(m) == 1 and (m[0] in '\u0323\u032e\u0331' or c in 'ẗ'))

def moved(P, dx, dy=0): return [[[(x + dx, y + dy) for x, y in e] for e in g] for g in P]
def ends(P): ys = [y for g in P for e in g for _, y in e]; return min(ys), max(ys)
def at(w, *v): S = 100, 300, 400, 700, 880, 900, 1000; return next(a + (b - a) * (w - p) / (q - p) for a, b, p, q in zip(v, v[1:], S, S[1:]) if w <= q)
def by(): return STEP if italic.ON else 0
def small(w): return 530 if w <= 700 else LOW[900] if w < 1000 else LOW[1000]
def worn(P, k, xc, yc, dy): return P + moved(k, xc + 290 + (dy + FLOOR - yc) * by(), dy)
def stretched(g, l, r):
    s = by(); up = [x - y * s for e in g for x, y in e]; a, b = min(up), max(up); return [[(l + (x - y * s - a) * (r - l) / (b - a) + y * s, y) for x, y in e] for e in g]
def thinned(g, f, up): lo, hi = ends([g]); s = by(); m = (lo + hi) / 2; new = lambda y: m + up + (y - m) * f; return [[(x + (new(y) - y) * s, new(y)) for x, y in e] for e in g]
def low(P): return size(moved_back(P, by()))[0]
def squat(P, tall):
    lo, hi = ends(P); f = min(1, tall / (hi - lo)); s = by(); new = lambda y: lo + (y - lo) * f; return [[[(x + (new(y) - y) * s, new(y)) for x, y in e] for e in g] for g in P]
def moved_back(P, s): return [[[(x - y * s, y) for x, y in e] for e in g] for g in P]

def accent(c, w, look):
    b, m = split(c); P, wide = look(b, w); k = look(m, w)[0]
    if m in FEET:
        a, z = rows(P, -20, 40); dy = 0
        if w >= 880 and m != '\u0327': l, r = size(moved_back(k, by())); foot = min((y for g in P for y in over(g, (a + z - r + l) / 2, (a + z + r - l) / 2)), default=0); dy = min(0, foot - at(w, 0, 0, 0, 0, 36, 36, 33) - ends(k)[1])
        return worn(P, k, (a + z) / 2, 10, dy), wide
    root = normalize('NFD', b)[0]; n = len(look(root, w)[0]); mine = P[n:] if b != root and normalize('NFD', b)[1] not in FEET else []
    if mine: (a, z), (lo, hi) = size(moved_back(mine, by())), ends(mine); y = hi + at(w, 40, 38, 36, 32, 36, 36, 33) - ends(k)[0]; k = squat(k, 1080 - y - ends(k)[0]); return worn(P, k, (a + z) / 2, 0, y), wide
    top = 710 if root.isupper() else ends(P)[1] if root in 'lt' else 530; a, z = size(moved_back(P, by())) if root in 'ØøÆæ' else rows(moved_back(P, by()), top - 130, top + 12); up = 180 if root.isupper() else top - 530; return worn(P, k, (a + z) / 2, 0, up), wide

def beside(a, b, w, look): (P, wide), (Q, far) = look(a, w), look(b, w); air = at(w, *KERN[a + b][italic.ON]) if a + b in KERN else 0; return P + moved(Q, wide + air), wide + air + far
def sign(c, w, look):
    if c in '✝☦': return cross(c, w)
    if c == '‒': P, _ = look('–', w); from .letters import wider_as_before; wide = wider_as_before(look, '0', w)[1]; side = at(w, 44, 42, 40, 36, 34, 34, 16); return [stretched(P[0], side - 265 * by(), wide - side - 265 * by())], wide
    if c == '₨': return beside('R', 's', w, look)
    if c == '₤': P, wide = look('£', w); f, d = at(w, 1, .96, .92, .72, .6, .58, .5), at(w, 58, 64, 68, 72, 76, 76, 80); return P[:-1] + [thinned(P[-1], f, d), thinned(P[-1], f, -d)], wide
    if c == '₱':
        P, wide = look('P', w); s = by(); lo, hi = ends(P[1:]); t = min(at(w, 22, 46, 54, 66, 80, 80, 80), (hi - lo) * .2); gap = (hi - lo - 2 * t) / 3; l, r = size(moved_back(P, s)); over = at(w, 56, 56, 56, 54, 50, 48, 40); more = 34 + over - l
        return moved(P + moved_back([box(l - over, y, r + over * .6, y + t) for y in (lo + gap, lo + 2 * gap + t)], -s), more), r + over * .6 + more + 34
    if c == '‽':
        P, wide = look('?', w); s = by(); foot, top = ends(P[:1]); l, r = rows(moved_back(P[:1], s), foot, foot + 1); d = (r - l) * (1 - at(w, 1, 1, 1, .92, .8, .76, .7)) / 2; return P + moved_back([box(l + d, foot, r - d, top - 9)], -s), wide
    if c == '⁂': P, wide = look('*', w); a, z = ends(P); d = z - a + at(w, 34, 40, 44, 48, 50, 50, 50); step = wide * .94; return moved(P, step / 2, 0) + [g for x in (0, step) for g in moved(P, x - d * by(), -d)], wide + step
    if c == '฿': P, wide = look('₿', w); half = lambda g, h: [[((p + r) / 2, y) for (p, y), (r, _) in zip(e, f)] for e, f in zip(g, h)]; return P[:-4] + [half(P[-4], P[-2]), half(P[-3], P[-1])], wide
    if c == '₼': P, wide = look('Ψ', w); s = by(); return [[[(wide - x + (710 - 2 * FLOOR) * s, 710 - y) for x, y in e] for e in g] for g in P], wide
    if c == '\u0375': P, wide = look('′', w); dy = -150 - ends(P)[0]; return moved(P, dy * by(), dy), wide
    if c == '‖': P, wide = look('|', w); l, r = size(moved_back(P, by())); d = r - l + at(w, 90, 90, 90, 84, 80, 80, 64); return P + moved(P, d), wide + d
    if c in '⟨⟩':
        P, _ = look('|', w); l, r = size(moved_back(P, by())); lo, hi = ends(look('(', w)[0]); t = r - l; m = (lo + hi) / 2; d = (hi - lo) / 2 * .404; a = at(w, 60, 58, 56, 48, 44, 44, 24); wide = 2 * a + d + t; p = [(a + d, hi), (a + d + t, hi), (a + t, m), (a + d + t, lo), (a + d, lo), (a, m)]
        p = p if c == '⟨' else [(wide - x, y) for x, y in p[::-1]]; return [[[(x + (y - FLOOR) * by(), y) for x, y in e] for e in zip(p, p[1:] + p[:1])]], wide
    P, wide = look('đ', w); a, z = size(moved_back(look('d', w)[0], by())); return P + [stretched(look('dong.bar', w)[0][0], a, z)], wide
def joint(c, w, look):
    if c in 'Ҡҡ':
        P, wide = look('K' if c == 'Ҡ' else 'к', w); Q, _ = look('Ъ' if c == 'Ҡ' else 'ъ', w); dx = low(Q[:1]) - low(P[:1]); return moved(P, dx) + Q[-1:], wide + dx
    P, wide = look('H' if c == 'Ҥ' else 'н', w); Q, far = look('Г' if c == 'Ҥ' else 'г', w); dx = low(P[1:2]) - low(Q[:1]); return P + moved(Q[1:], dx), dx + far
def poly(*p): return [[a, b] for a, b in zip(p, p[1:] + p[:1])]
def box(a, b, c, d): return poly((a, b), (a, d), (c, d), (c, b))
def zero(w, look):
    P, wide = look('0', w); s = by(); Q = moved_back(P, s); l, r = size(Q); inner = [g for g in Q if size([g])[1] - size([g])[0] < r - l - 20]; a, b = size(inner); lo, hi = ends(inner); m = (l + r) / 2; x = min(at(w, 34, 68, 65, 59, 68, 74, 104), (b - a) * .31); y = min(at(w, 96, 168, 162, 146, 124, 120, 112), (hi - lo) * .4)
    return P + moved_back([poly((m - x, 355 + y / 3), (m, 355 + y), (m + x, 355 + y / 3), (m, 355 - y))], -s), wide
def cross(c, w):
    a, z = ringed.stem(w); v = z - a; b = v * at(w, 1, .92, .92, .78, .66, .62, .5)
    if c == '✝':
        s, h, far = at(w, 96, 150, 164, 196, 236, 246, 300), at(w, 18, 44, 54, 62, 70, 74, 92), at(w, 226, 240, 246, 266, 310, 324, 400); m = far + 44; up = 530 + s * .12; lo = up - s
        def line(d): x, y = s / 2 - d, far - d; return poly((m - x, d), (m - x, lo + d), (m - y, lo + d), (m - y, up - d), (m - x, up - d), (m - x, 737 - d), (m + x, 737 - d), (m + x, up - d), (m + y, up - d), (m + y, lo + d), (m + x, lo + d), (m + x, d))
        return [line(0), [e[::-1] for e in line(h)[::-1]]], 2 * m
    v, b = min(v * .92, 176), min(b * .92, 84); arm = at(w, 204, 204, 204, 214, 262, 280, 360); m = arm + v / 2 + 44; top, low = arm * .5 + v / 2, arm * .58 + v / 2; d = low * STEP * 2.0785
    return [box(m - v / 2, -60, m + v / 2, 797), box(m - arm - v / 2, 500 - b, m + arm + v / 2, 500), box(m - top, 690 - b, m + top, 690), poly((m - low, 175 + d - b / 2), (m - low, 175 + d + b / 2), (m + low, 175 - d + b / 2), (m + low, 175 - d - b / 2))], 2 * m
def wed(c, w, look):
    if c in marks.DRAWN or c in (marks.LINE, marks.TAILED) or marks.new(c): return marks.put(c, w, look)
    if c in ringed.ALL: return ringed.drawn(c, w)
    if c in icons.SIGNS:
        P, wide = icons.draw(c, w); s = by() if c in icons.MATHS else 0
        if c in '×~≅': far = look('+', w)[1]; l, r = size(P); P, wide = moved(P, (far - l - r) / 2), far
        return moved_back(P, -s) if not s else [[[(x + (y - FLOOR) * s, y) for x, y in e] for e in g] for g in P], wide
    if c == 'zero.zero': return zero(w, look)
    if c in BELOW: k, wide = look(BELOW[c], w); lo, hi = ends(k); dy = small(w) - lo - hi; return moved(k, dy * by(), dy), wide
    if c in ENDS: return beside(*ENDS[c], w, look)
    if c in DOTTED: return beside(*DOTTED[c], w, look)
    return (sign if c in SIGNS else joint if c in JOINTS else accent)(c, w, look)
