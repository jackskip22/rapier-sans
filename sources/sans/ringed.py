from functools import cache
import pathops
from . import italic, signs, wed
from .signs import rows, size

R, MID, UP, RIGHT = 400, 355, .01, .0125
NAMES = 'zero one two three four five six seven eight nine'.split()
WHITE = [*map(chr, range(0x24ea, 0x24eb)), *map(chr, range(0x2460, 0x2474)), *map(chr, range(0x3251, 0x3260)), *map(chr, range(0x32b1, 0x32c0))]
FULL = [chr(0x24ff), *map(chr, range(0x2776, 0x2780)), *map(chr, range(0x24eb, 0x24f5))]
LARGE, SMALL, LEAST = ({f'{n}.{k}': str(i) for i, n in enumerate(NAMES)} for k in ('ring1', 'ring2', 'ring3'))
FIGURES = {n: (d, k) for k, part in enumerate((LARGE, SMALL, LEAST)) for n, d in part.items()}
SIZE, STEM = (.64, .46, .34), ((.76, 116), (.76, 84), (.76, 70))
TIGHT = 1, .94, .95
MORE = {f'ring.{i}': str(i) for i in range(51, 100)}
SIDES = {f'{n}.{k}': (str(i), j) for j, k in enumerate(('left', 'centre', 'right')) for i, n in enumerate(NAMES)}
SIGNS = {c: str(i) for i, c in enumerate(WHITE)} | MORE
SOLID = {c: str(i) for i, c in enumerate(FULL)}
EXTRA = ['ring', *FIGURES, *MORE, *SIDES]
ALL = {*EXTRA, *SIGNS, *SOLID}
def part(d, n): return f'{NAMES[int(d)]}.ring{n}'
PIECES = {c: ['ring', *(part(d, len(s)) for d in s)] for c, s in SIGNS.items()} | {c: ([] if j else ['ring']) + [part(d, 3)] for c, (d, j) in SIDES.items()}

NARROW = lambda w: wide(w), lambda w: wed.at(w, 1, 1, .98, .95, .99, 1.03, 1.46), lambda w: wed.at(w, 1, 1, .98, .9, .94, .96, 1.3)
def wide(w): return wed.at(w, 1, 1, 1, 1, 1.24, 1.3, 1.62)
def disc(cx, r, f, back=False):
    k = .5522847; g = [[(cx + f * r * a, MID + r * b), (cx + f * r * (a - k * b), MID + r * (b + k * a)), (cx + f * r * (k * a - b), MID + r * (k * b + a)), (cx - f * r * b, MID + r * a)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]; return g if back else [e[::-1] for e in g[::-1]]
def ring(w):
    a, b = stem(w); f = wide(w); v = min((b - a) * .62, 64); c = centre(w); return [disc(c, R, f), disc(c, R - v, (R * f - v * (1 + (f - 1) * .7)) / (R - v), True)], 2 * c
def stem(w):
    from .letters import upright
    return rows(upright('l', w)[0], 300, 400)
def centre(w): return (R + 20) * wide(w) + 20
def figure(d, n, w): return cut(d, n, w, italic.ON)
@cache
def cut(d, n, w, on):
    from .letters import small
    a, b = stem(w); f = NARROW[n](w) * (TIGHT[n] * wed.at(w, 1, 1, .99, .95, .95, .95, 1) ** (n == 1) if on else 1); k = SIZE[n]; share, most = STEM[n]; kept = signs.CALM, signs.OPENING; signs.CALM, signs.OPENING = wed.at(w, 0, 0, 0, 0, .23, .23, .23), wed.at(w, 0, 0, 0, 0, 1, 1, 1)
    try: P = small(d, k, min((b - a) * share, most) / f ** .5)
    finally: signs.CALM, signs.OPENING = kept
    l, r = size(P); s = wed.by(); P = [[[((x - l) * f + (y - 355 * k) * s, y) for x, y in e] for e in g] for g in P]; l, r = size(P); return wed.moved(P, -l), r - l
def middle(P):
    from mono.laws import shape
    s = shape(P); l, b, r, t = s.bounds; return (l + r) / 2, (b + t) / 2, s.centroid.x, s.centroid.y
def set_(s, w):
    n = len(s) - 1; gap = wed.at(w, 26, 26, 26, 22, 18, 18, 18) * (1, 1, .7)[n]; x = 0; out = []
    for d in s: P, far = figure(d, n, w); out.append(wed.moved(P, x)); x += far + gap
    a, b, u, v = middle(sum(out, [])); k = 1 / 3 if s == '7' else 1 / 2; return [wed.moved(P, centre(w) + RIGHT * 2 * R - a - (u - a) / 2, MID + UP * 2 * R - b - (v - b) * k) for P in out]
def third(d, j, w):
    P, far = figure(d, 2, w); step = figure('0', 2, w)[1] + wed.at(w, 26, 26, 26, 22, 18, 18, 18) * .7; k = SIZE[2] * 355; return wed.moved(P, centre(w) + RIGHT * R + (j - 1) * step - far / 2, MID + UP * 2 * R - k)
def whole(P):
    path = pathops.Path(); pen = path.getPen(); out = []
    for g in P:
        pen.moveTo(g[0][0])
        for e in g: pen.lineTo(e[1]) if len(e) == 2 else pen.curveTo(*e[1:])
        pen.closePath()
    for c in pathops.simplify(path, fix_winding=True, keep_starting_points=True).contours:
        at = first = None; g = []
        for kind, pts in c.segments:
            if kind == 'moveTo': at = first = pts[0]; continue
            if kind not in ('lineTo', 'curveTo'): continue
            if len(pts) == 1 and max(abs(p - q) for p, q in zip(at, pts[0])) < 2: continue
            g.append([at, *pts]); at = pts[-1]
        if max(abs(p - q) for p, q in zip(at, first)) < 2: g[-1][-1] = first
        else: g.append([at, first])
        out.append(g)
    return out
def drawn(c, w):
    if c == 'ring': return ring(w)
    if c in FIGURES: d, n = FIGURES[c]; return figure(d, n, w)
    if c in SIDES: d, j = SIDES[c]; P = third(d, j, w); return (ring(w)[0] + P, 2 * centre(w)) if not j else (wed.moved(P, -2 * centre(w)), 0)
    if c in SIGNS: return ring(w)[0] + sum(set_(SIGNS[c], w), []), 2 * centre(w)
    return [disc(centre(w), R, wide(w))] + [g for P in set_(SOLID[c], w) for g in whole(P)], 2 * centre(w)
