from math import atan2, degrees, hypot
from unicodedata import normalize
from mono.lean import STEP as SLANTED
from .pen import Pen
from .rules import LINES
from .signs import rows, size, split

CAP, LEAN, LOW = 710, {900: .28, 1000: .36}, {900: 538.6, 1000: 541.2}
EDGE, STEP = {900: 44, 1000: 16}, {900: 60, 1000: 32}
HANG = {900: 236, 1000: 234}
WIDE = '.:;…,‚„’‘”“\'"!¡·∶∴∵'
KIND = {**dict.fromkeys('ijįіј', 'own'), **dict.fromkeys('ᵢⁱ', 'small'), **dict.fromkeys('΅ΐΰ', 'three')}

def heavy(w): return w in LINES
def round_(g):
    if len(g) != 4 or any(len(e) != 4 for e in g): return False
    xs, ys = zip(*[p for e in g for p in e]); return abs(max(xs) - min(xs) - max(ys) + min(ys)) < 1.5
def dotted(c): return c in WIDE + '?¿÷' or c in KIND or c == '¨' or c.startswith('dot.cat') or any(m in normalize('NFD', c) for m in '\u0307\u0308')
def ring(x0, y0, x1, y1): return [[(x0, y0), (x0, y1)], [(x0, y1), (x1, y1)], [(x1, y1), (x1, y0)], [(x1, y0), (x0, y0)]]
def bar(x, wide, top, low, lean): d = (top - low) * lean; a, b = (d, 0) if lean > 0 else (0, -d); p = [(x + a, top), (x + a + wide, top), (x + b + wide, low), (x + b, low)]; return [[q, r] for q, r in zip(p, p[1:] + p[:1])]

def block(c, w, P, wide, at, V):
    G, m, k, small = LINES[w], EDGE[w], STEP[w], LOW[w]; T = CAP - small - G; low = CAP - HANG[w]; lean = LEAN[w]; drop = T - HANG[w]; mid = 355
    row = {'.': [ring(m, 0, m + V, T)], '·': [ring(m, mid - T / 2, m + V, mid + T / 2)], ':': [ring(m, 0, m + V, T), ring(m, small - T, m + V, small)], '∶': [ring(m, y - T / 2, m + V, y + T / 2) for y in (mid - 200, mid + 200)],
        '…': [ring(m + i * (V + k), 0, m + i * (V + k) + V, T) for i in range(3)], '!': [ring(m, 0, m + V, T), ring(m, T + G, m + V, CAP)], '¡': [ring(m, small - T, m + V, small), ring(m, small - CAP, m + V, small - T - G)],
        ',': [bar(m, V, T, drop, lean)], '‚': [bar(m, V, T, drop, lean)], '„': [bar(m, V, T, drop, lean), bar(m + V + k, V, T, drop, lean)], ';': [bar(m, V, T, drop, lean), ring(m + (T - drop) * lean, small - T, m + (T - drop) * lean + V, small)],
        '’': [bar(m, V, CAP, low, lean)], '‘': [bar(m, V, CAP, low, -lean)], '”': [bar(m + i * (V + k), V, CAP, low, lean) for i in (0, 1)], '“': [bar(m + i * (V + k), V, CAP, low, -lean) for i in (0, 1)], "'": [ring(m, low, m + V, CAP)], '"': [ring(m + i * (V + k), low, m + i * (V + k) + V, CAP) for i in (0, 1)],
        '∴': [ring(m, 60, m + V, 60 + T), ring(m + V + k, 60, m + 2 * V + k, 60 + T), ring(m + (V + k) / 2, 60 + T + G, m + (V + k) / 2 + V, 60 + 2 * T + G)]}
    row['∵'] = [[[(x, 120 + 2 * T + G - y) for x, y in e][::-1] for e in g][::-1] for g in row['∴']]
    if c in row:
        made = row[c]; order = {n: g for n, g in zip(sorted(range(len(P)), key=lambda n: rank(P[n])), sorted(made, key=rank))}; return [order[n] for n in range(len(P))], size(made)[1] + m
    out = list(P); rest = [g for n, g in enumerate(P) if n not in at]; centre = lambda n: sum(size([P[n]])) / 2; tops = lambda g: max(y for e in g for _, y in e)
    if c.startswith('dot.cat'): x, y = centre(at[0]), sum(q[1] for e in P[at[0]] for q in e) / 16; out[at[0]] = ring(x - V / 2, y - T / 2, x + V / 2, y + T / 2); return out, wide
    if c == '÷':
        bars = [y for g in rest for e in g for _, y in e]; x = centre(at[0])
        for n in at: up = tops(P[n]) > max(bars); y = max(bars) + G if up else min(bars) - G - T; out[n] = ring(x - V / 2, y, x + V / 2, y + T)
        return out, wide
    if c in '?¿':
        turn = c == '¿'; flip = (lambda y: 530 - y) if turn else (lambda y: y); body = [[(x, flip(y)) for x, y in e] for g in rest for e in g]; lo, hi = (pick(q[1] for e in body for q in (e[0], e[-1])) for pick in (min, max)); f = (hi - T - G) / (hi - lo); new = lambda y: flip(hi - (hi - flip(y)) * f)
        out = [g if n in at else [[(x, new(y)) for x, y in e] for e in g] for n, g in enumerate(P)]; a, b = rows([[[(x, flip(new(y))) for x, y in e] for e in g] for g in rest], T + G - 4, T + G + 6); x = (a + b) / 2; y = sorted((flip(0), flip(T))); out[at[0]] = ring(x - V / 2, y[0], x + V / 2, y[1]); return out, wide
    base = normalize('NFD', c)[0]
    if base in 'jј': out = P = [[[(x, small if small - 15 < y < small + 5 else y) for x, y in e] for e in g] for g in P]; rest = [g for n, g in enumerate(P) if n not in at]
    if KIND.get(c) == 'three':
        x = sum(centre(n) for n in at) / 2; n = next(n for n in range(max(at) + 1, len(P))); ys = [y for e in P[n] for _, y in e]; l, r = size([P[n]]); lo, hi = min(ys), max(ys); each = (V - G) / 2
        for i in at: out[i] = ring(l - G - each, lo, l - G, hi) if centre(i) < x else ring(r + G, lo, r + G + each, hi)
        return out, wide
    if KIND.get(c) or base in 'ij' and len(at) == 1:
        s = .56 if KIND.get(c) == 'small' else 1; under = [g for g in rest if tops(g) > 100 or s < 1]; top = max(map(tops, under)); a, b = rows(under, top - 60 * s, top - 20 * s); out[at[0]] = ring(a, top + G, b, top + G + T * s); return out, wide
    high = (CAP + G if base.isupper() else small) + G + T if c.isalpha() else CAP; x = sum(centre(n) for n in at) / len(at)
    low_ = max([high - T - G, *(y for g in rest for y in over(g, x - V * .8, x + V * .8) if y < high - T)]) + G
    if len(at) == 1: out[at[0]] = ring(x - V / 2, low_, x + V / 2, high); return out, wide
    each = (V - G) / 2 if base in 'iIιΙІі' else V
    for n in at: out[n] = ring(x - G / 2 - each, low_, x - G / 2, high) if centre(n) < x else ring(x + G / 2, low_, x + G / 2 + each, high)
    return out, wide
def over(g, a, b): return [q[1] for e in g for q in ([e[0], e[1]] if len(e) == 2 else [split(e, k / 12)[0][-1] for k in range(13)]) if a <= q[0] <= b]
def rank(g): xs, ys = zip(*[q for e in g for q in e]); return round((min(ys) + max(ys)) / 60), min(xs)

def eighth(g, home):
    way = lambda q: ((q[0] > mx + 1) - (q[0] < mx - 1), (q[1] > my + 1) - (q[1] < my - 1)); xs, ys = zip(*[q for e in home for q in e]); mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; out = []
    if len(g[0]) == 4:
        for e in g: out += [e, [e[3], e[3]]]
        return out
    up = sorted([e[0] for e in g], key=lambda q: q[1]); low, top = sorted(up[:2]), sorted(up[2:]); corner = []
    for e in home: a, b = way(e[0]), way(e[3]); dx, dy = a[0] + b[0], a[1] + b[1]; corner.append((top if dy > 0 else low)[dx > 0])
    for a, b in zip(corner, corner[1:] + corner[:1]): out += [[a] * 4, [a, b]]
    return out

def kay(s, V, tall, stem, reach, foot, arm, leg, joint, x=0, way=1, tuck=14):
    slope = (tall - joint) / (reach - arm); low = joint - slope * arm; lean = (foot - leg) / low; at = lambda px, y: (x + way * px, y)
    s.poly(*[at(*p) for p in ((-tuck, joint - tuck * slope), (reach - arm, tall), (reach, tall), (-tuck, low - tuck * slope))])
    def meet(f): y = (joint - slope * arm / 2 + slope * f) / (1 + slope * lean); return f - lean * y, y
    s.poly(*[at(*p) for p in (meet(foot - leg), meet(foot), (foot, 0), (foot - leg, 0))])
def why(s, S, a, w, W, lo, up, tail, DEEP=-176, X=541.2, end=130, far=250):
    at = lambda x, y: x - (X - y) * S; b = a + W; turn = degrees(atan2(1, S)); foot = X - a / (2 * S)
    s.path(f'M {a} {X} X {b} L {at(b, lo)} {lo} C {at(a, up) - far * .12} {DEEP} {180 + turn} 180 X {end} Y {tail} X {end + far * .55} C {at(a, up)} {up} 0 {turn} Z'); s.band(0, X, at(a, foot), foot, w)

def drawing(c):
    s = Pen(1000); V, K, X = 300, 306, LOW[1000]; add = lambda dx: [[[(x + dx, y) for x, y in e] for e in g] for g in s.P]
    if c in 'kкқ':
        s.box(0, 0, V, CAP if c == 'k' else X); kay(s, V, X, V, 654, 690, 336, 378, 408, V)
        if c == 'қ': s.box(V + 520, 0, V + 760, 140); s.box(V + 560, -130, V + 760, 140)
    elif c in 'KҚ':
        s.box(0, 0, K, CAP); kay(s, K, CAP, K, 650, 710, 342, 386, 490, K)
        if c == 'Қ': s.box(K + 600, 0, K + 780, 150); s.box(K + 570, -130, K + 780, 150)
    elif c in 'Жж':
        small = c == 'ж'; W = V if small else K; tall = X if small else CAP; m = 800; s.box(m - W / 2, 0, m + W / 2, tall); a = (560, 590, 300, 330, 408) if small else (580, 620, 306, 340, 490)
        for d in (1, -1): kay(s, W, tall, W, *a, m + d * W / 2, d)
    elif c in 'yУ':
        why(s, .82, 886, 296, 306, 10, 40, -36)
        if c == 'У': s.P = [[[(x * 1.04, (y + 176) * CAP / 716) for x, y in e] for e in g] for g in s.P]
    elif c == 'Æ':
        x = 700; s.box(x, 0, x + K, CAP); s.box(x, 550, 1590, CAP); s.box(x, 276, 1560, 432); s.box(x, 0, 1610, 160); s.band(0, 0, 470, CAP, 340); s.box(600, 550, x + 20, CAP); s.box(420, 276, x + 20, 432)
    else: return None
    xs = [x for g in s.P for e in g for x, _ in e]; s.P = add(16 - min(xs)); return s.P, max(xs) - min(xs) + 32

FIGURES = {'3': (160, 550), '5': (160, 294), '6': (550,), '9': (160,)}
def flush(c, P):
    lines = FIGURES.get(c, ()); near = lambda y: next((v for v in lines if abs(y - v) < 17), y); return [[[(x, near(y)) for x, y in e] for e in g] for g in P] if lines else P

def aligned(P, home):
    def level(g): xs, ys = zip(*[e[0] for e in g]); return [((x - min(xs)) / (max(xs) - min(xs) or 1), (y - min(ys)) / (max(ys) - min(ys) or 1)) for x, y in zip(xs, ys)]
    out = []
    for g, h in zip(P, home, strict=True):
        if any(len(e) == 4 for e in g + h): out.append(g); continue
        a, b, n = level(g), level(h), len(g); k = min(range(n), key=lambda k: sum(abs(a[(i + k) % n][0] - b[i][0]) + abs(a[(i + k) % n][1] - b[i][1]) for i in range(n))); out.append(g[k:] + g[:k])
    return out

def kept(P, home): return [[[e[0]] * 4 if len(f) == 4 and len(e) == 2 else e for e, f in zip(g, h, strict=True)] for g, h in zip(P, home, strict=True)]

TAILS = {900: (75, 2067, 1431, 889, 545, 360), 1000: (34, 2830, 1869, 1252, 638, 436)}
def tailed(P, w):
    l, r, low, high, top, wide = TAILS[w]; a, b = size(P[:1]); k = (b - a) / (r - l); at = lambda x: a + (x - l) * k; y0, y1 = -62, top / 2; x0, x1, W = at(low), at(high), wide * k
    return P[:2] + aligned([[[p, q] for p, q in zip(c, c[1:] + c[:1])] for c in [[(x0, y0), (x1, y1), (x1 + W, y1), (x0 + W, y0)]]], P[2:])
SLIM = {'c': .04, 'C': .02}
def slimmer(c, P, wide):
    a, b = size(P); d = (b - a) * SLIM[c]; tall = max(y for g in P for e in g for _, y in e); left = rows(P, tall * .46, tall * .54)[1]; cut = min(x for g in P for e in g if len(e) == 2 and abs(e[0][1] - e[1][1]) < .5 for x, _ in e)
    f = lambda x: x if x <= left else x - d if x >= cut else x - d * (x - left) / (cut - left); return [[[(f(x), y) for x, y in e] for e in g] for g in P], wide - d

COURSE, HIGH = {900: 128.2, 1000: 136.8}, {900: 143, 1000: 160}
BRICKS, WALLS = set('rtflzjȷιтгτπлпнцшщ'), set('EFTLZГТПЛЦШЩЏЪЬБЫЕΞΣΠΓΕΤΖҐҒҢ')
def laid(c, P, w):
    X = LOW[w]; lines = []
    if c.islower(): lines.append((X, 3.5))
    if c in BRICKS: lines += [(COURSE[w], 17), (X - COURSE[w], 17)]
    if c in WALLS: lines += [(HIGH[w], 9), (CAP - HIGH[w], 9)]
    near = lambda y: next((v for v, far in lines if abs(y - v) < far), y); P = [[[(x, near(y)) for x, y in e] for e in g] for g in P]
    if c in 'zZ': a, b = size(P); P = [[[(a if x < a + 34 else b if x > b - 34 else x, y) for x, y in e] for e in g] for g in P]; at, B = ({'z': X, 'Z': CAP}[c], (COURSE if c == 'z' else HIGH)[w]); P = P[:2] + [[[(x, B if x < a + 1 and 40 < y < B + 60 else at - B if x > b - 1 and at - B - 60 < y < at - 40 else y) for x, y in e] for e in g] for g in P[2:]]
    if c == 't': top = max(y for e in P[0] for _, y in e); P = [[[(x, CAP if y > top - 1 else y) for x, y in e] for e in g] for g in P[:1]] + P[1:]
    if c == 'f': P = [hooked(P[0], X + LINES[w], size([P[0]]))] + P[1:]
    if c in 'đħ': P = P[:-1] + [[[(x, X + 11 + LINES[w] if y < 630 else CAP - 26) for x, y in e] for e in P[-1]]]
    return P
def hooked(g, low, reach_):
    n = len(g); i = min((i for i, e in enumerate(g) if len(e) == 4), key=lambda i: hypot(g[i][0][0] - g[i][3][0], g[i][0][1] - g[i][3][1])); e = g[i]; end = e[0] if e[0][1] > e[3][1] else e[3]; stem = min(e[0][0], e[3][0]); corner = stem, low
    move = lambda q: corner if q in (e[0], e[3]) else (q[0], low) if abs(q[1] - end[1]) < 1 else q
    return [[corner] * 4 if k == i else [move(tuple(q)) for q in f] for k, f in enumerate(g)]
def settled(P):
    P = [[list(e) for e in g] for g in P]
    for g in P:
        for i in range(len(g)):
            e, f = g[i - 1], g[i]
            if len(e) != 4 or len(f) != 4: continue
            a, b, c = e[2], f[1], f[0]
            if abs(a[0] - c[0]) > 12 and abs(b[0] - c[0]) > 12 and abs(a[1] - c[1]) < abs(a[0] - c[0]) * .14 and abs(b[1] - c[1]) < abs(b[0] - c[0]) * .14 and (a[0] - c[0]) * (b[0] - c[0]) < 0:
                back, on = e[0][1] - c[1], f[3][1] - c[1]
                if back * on > 0: e[2], f[1] = (a[0], c[1]), (b[0], c[1]); lo, hi = sorted((e[0][1], c[1])); e[1] = e[1][0], min(max(e[1][1], lo), hi); lo, hi = sorted((f[3][1], c[1])); f[2] = f[2][0], min(max(f[2][1], lo), hi)
    return P

def mixed(one, two):
    def half(e, f):
        if len(e) != len(f): e, f = ([g[0]] * 4 if len(g) == 2 and g[0] == g[-1] else g for g in (e, f))
        return [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(e, f, strict=True)]
    return ([[half(e, f) for e, f in zip(g, h, strict=True)] if round_(g) == round_(h) else g for g, h in zip(one[0], two[0], strict=True)]), (one[1] + two[1]) / 2

ENDS = set('aceægsCGSJєэзәЄЭЗӘεςђ2?§')
def finished(P, c=''):
    out = []; middle = sum(size(P)) / 2
    for g in P:
        g = [list(map(tuple, e)) for e in g]; n = len(g)
        for i in range(n):
            cut = g[i]
            if len(cut) != 2 or abs(cut[0][1] - cut[1][1]) > .6 or abs(cut[0][0] - cut[1][0]) < 60 or c == '2' and cut[0][0] > middle: continue
            ends = []
            for way in (1, -1):
                j = (i + way) % n; e = g[j] if way > 0 else g[j][::-1]
                if len(e) == 2 and abs(e[0][0] - e[1][0]) < .6 and abs(e[0][1] - e[1][1]) < 70:
                    k = (j + way) % n; f = g[k] if way > 0 else g[k][::-1]
                    if len(f) == 4 and abs(f[1][0] - f[0][0]) < .08 * abs(f[3][0] - f[0][0]): ends.append((k, way, f, j, e[0]))
                elif len(e) == 4 and abs(e[1][0] - e[0][0]) < .08 * abs(e[3][0] - e[0][0]): ends.append((j, way, e, None, None))
            if len(ends) != 2: continue
            k, way, e, straight, corner = min(ends, key=lambda v: abs(v[2][3][1] - v[2][0][1])); p, q = corner or e[0], e[3]; W, H = q[0] - p[0], q[1] - p[1]
            if abs(e[2][1] - q[1]) > 3 or abs(H) > abs(W) * .75: continue
            r = (p[0] - W * .155, p[1] - H); full = [r, (r[0], r[1] + (q[1] - r[1]) * .56), (q[0] - (q[0] - r[0]) * .56, q[1]), q]; lo, hi = 0, 1
            for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if (split(full, m)[0][-1][1] - p[1]) * H < 0 else (lo, m)
            new = split(full, lo)[1]; at = new[0] = (new[0][0], p[1]); g[k] = new if way > 0 else new[::-1]; g[i] = [cut[0], at] if way > 0 else [at, cut[1]]
            if straight is not None: g[straight] = [at, at]
        out.append(g)
    return out

class Wide(Pen):
    def __init__(s, x, y, k): super().__init__(x, .8); s.high, s.k = Pen(y, .8), k
    def flow(s, V, B, *nodes, level=(0, 0), f=1):
        low = Pen((s.t + s.high.t) * 250 + 400, .8); low.flow(s.z(V), s.high.z(B), *[(None if x is None else s.z(x), None if y is None else s.high.z(y), a) for x, y, a in nodes], level=level, f=f); s.P += [[[(x * s.k, y) for x, y in e] for e in g] for g in low.P]

def seats(c, P):
    flat = lambda e: len(e) == 2 and abs(e[0][1] - e[1][1]) < .01 and abs(e[0][0] - e[1][0]) > 1; upright = lambda e: len(e) == 2 and abs(e[0][0] - e[1][0]) < .01 and abs(e[0][1] - e[1][1]) > 1; find = lambda n, test: next(i for i, e in enumerate(P[n]) if test(e))
    if c == '⌘':
        xs, ys = zip(*[q for g in P for e in g for q in e]); mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        return [(n, i, 0) for n, g in enumerate(P) for i, e in enumerate(g) if flat(e) and abs(e[0][1] - my) < .6 or upright(e) and abs(e[0][0] - mx) < .6]
    if c == '¥':
        xs = [q[0] for g in P for e in g for q in e]; mid = (min(xs) + max(xs)) / 2; post = next(n for n, g in enumerate(P) if len(g) == 4 and min(e[0][1] for e in g) < 1); top = max(e[0][1] for e in P[post])
        return [(post, find(post, lambda e: flat(e) and abs(e[0][1] - top) < .01), 1.5)] + [(n, find(n, lambda e: upright(e) and abs(e[0][0] - mid) < .6), 1.5) for n, g in enumerate(P) if len(g) > 4 and min(q[0] for e in g for q in e) < mid - 9]
    if c == '1': n = next(i for i, g in enumerate(P) if sorted(map(len, g)) == [2, 2, 2, 4]); low = min(e[0][1] for e in P[n]); far = max(e[0][0] for e in P[n]); return [(n, find(n, lambda e: flat(e) and abs(e[0][1] - low) < .01), 1.5), (n, find(n, lambda e: upright(e) and abs(e[0][0] - far) < .01), 1.5)]
    if c == '2': ys = [e[0][1] for e in P[1] if flat(e)]; return [(1, find(1, lambda e: flat(e) and abs(e[0][1] - y) < .01), 1.5) for y in (max(ys), min(ys))]
    if c == '3': n = next(i for i, g in enumerate(P) if len(g) == 4 and all(len(e) == 2 for e in g)); far = max(e[0][0] for e in P[n]); return [(n, find(n, lambda e: upright(e) and abs(e[0][0] - far) < .01), 1.5)]
    return []
def sewn(P, at, by, deep=10):
    P = list(P)
    for n, i, slim in sorted(at, key=lambda v: -v[1]):
        g = P[n]; a, b = g[i][0], g[i][-1]; far = hypot(b[0] - a[0], b[1] - a[1]); u = (b[0] - a[0]) / far, (b[1] - a[1]) / far; o = (-u[1], u[0]) if abs(u[1]) > .5 else ((1 if u[0] > 0 else -1) * by, 1 if u[0] > 0 else -1)
        p, q = (a[0] + u[0] * slim + o[0] * deep, a[1] + u[1] * slim + o[1] * deep), (b[0] - u[0] * slim + o[0] * deep, b[1] - u[1] * slim + o[1] * deep); P[n] = g[:i] + [[a, p], [p, q], [q, b]] + g[i + 1:]
    return P

def flat(e): return [e[0]] if len(e) == 2 else [tuple(sum(k * p[j] for k, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), e)) for j in (0, 1)) for t in (i / 24 for i in range(24))]
def turns(ring, x, y):
    n = 0
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        if (b <= y) != (d <= y) and (a + (y - b) * (c - a) / (d - b) > x): n += 1 if d > b else -1
    return n
def under(rings, n, x, y): return sum(turns(r, x, y) for i, r in enumerate(rings) if i != n) != 0
def way(points):
    a = points[0]; b = next((p for p in points[1:] if hypot(p[0] - a[0], p[1] - a[1]) > .3), None)
    if b is None: return None
    far = hypot(b[0] - a[0], b[1] - a[1]); return (b[0] - a[0]) / far, (b[1] - a[1]) / far
def near(q, a, b): x, y = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((q[0] - a[0]) * x + (q[1] - a[1]) * y) / (x * x + y * y or 1))); return hypot(a[0] + x * t - q[0], a[1] + y * t - q[1])
def tucks(P, home, only=None, still=False):
    ring = lambda G: [[q for e in g for q in flat(e)] for g in G]; R, H = ring(P), ring(home); turn = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])); main = turn(max(H, key=lambda r: abs(turn(r)), default=[(0, 0)])) > 0
    for n, (g, h) in enumerate(zip(P, home)):
        if len(P) < 2 or (turn(H[n]) > 0) != main or round_(h): continue
        live = [i for i, e in enumerate(h) if max(hypot(q[0] - e[0][0], q[1] - e[0][1]) for q in e) > .3]
        for j, i in enumerate(live):
            for ahead in (True, False):
                k = i if ahead else live[j - 1]
                if only is not None and (n, k, ahead) not in only: continue
                def ends(s): e, f = s[i], s[live[j - 1]]; return (e, f[::-1]) if ahead else (f[::-1], e)
                def seen(rings, e, along, out, at=None):
                    u = way(e); q = at or e[0]
                    if u is None: return False
                    side = (1 if main else -1) * (1 if ahead else -1); return not under(rings, n, q[0] + u[0] * along + u[1] * side * out, q[1] + u[1] * along - u[0] * side * out)
                e, f = ends(g); q, v = e[0], way(f)
                if only is not None and v is not None and len(f) == 2 and min(abs(v[0]), abs(v[1])) > .3 and (still or not seen(R, e, .5, .3)): yield (n, k, ahead), (q[0] - v[0] * 12, q[1] - v[1] * 12), 12 / hypot(e[-1][0] - q[0], e[-1][1] - q[1]), 0; continue
                if still: continue
                if v is None or max(map(len, (e, f))) > 2 and not (level(f) or level(e)) or not seen(R, e, .5, .3): continue
                if only is None and (seen(H, ends(h)[0], 3, .6) or seen(H, ends(h)[0], 1.2, .5) or min(near(q, a, b) for m, r in enumerate(R) if m != n for a, b in zip(r, r[1:] + r[:1])) < .6): continue
                go = next((s * t / 4 for t in range(1, 97) for s in (1, -1) if not seen(R, e, .5, .3, (q[0] + v[0] * s * t / 4, q[1] + v[1] * s * t / 4))), None)
                rest = lambda t: cut(e, t)[1]; at = next((t / 100 for t in range(1, 60) if not seen(R, rest(t / 100), 0, .3)), None)
                if at is None or len(f) > 2 and go is not None or go is None and not level(e): continue
                lo, hi = at - .01, at
                for _ in range(8): m = (lo + hi) / 2; lo, hi = (m, hi) if seen(R, rest(m), 0, .3) else (lo, m)
                if go is None:
                    p = cut(e, hi)[1][0]; past = lambda t: (lambda z: (z[0] - p[0] - (z[1] - p[1]) * SLANTED) * (q[0] - p[0]) > 0)(cut(f, t)[1][0]); end = next((t / 400 for t in range(1, 200) if not past(t / 400)), None)
                    if end: yield (n, k, ahead), cut(f, end)[1][0], hi, end
                    continue
                if only is None and (abs(go) < 1.7 or go < 0 and min(abs(v[0]), abs(v[1])) < .3): continue
                go += 1 if go > 0 else -1; yield (n, k, ahead), (q[0] + v[0] * go, q[1] + v[1] * go), min(.9, hi + 1 / max(hypot(e[-1][0] - q[0], e[-1][1] - q[1]), 2)), 0
def level(e): return len(e) == 2 and abs(e[0][1] - e[1][1]) < .01
def cut(e, t):
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    if len(e) == 2: m = mix(*e); return [e[0], m], [m, e[1]]
    a, b, c, d = e; p, q, r = mix(a, b), mix(b, c), mix(c, d); x, y = mix(p, q), mix(q, r); m = mix(x, y); return [a, p, x, m], [m, y, r, d]
def tucked(P, home, at, still):
    if not at: return P
    made = {k: v for k, *v in tucks(P, home, at, still)}; out = []
    for n, g in enumerate(P):
        g = [list(e) for e in g]; new = {}
        for i, e in enumerate(g):
            for ahead in (True, False):
                if (n, i, ahead) not in at: continue
                b = e if ahead else e[::-1]; q, t, end = made.get((n, i, ahead), (b[0], 0, 0)); rest = cut(b, t)[1]; g[i] = rest if ahead else rest[::-1]; new[i, ahead] = [q, rest[0]] if ahead else [rest[0], q]
                if (n, i, ahead) in made:
                    k = i
                    while True:
                        k = (k + (-1 if ahead else 1)) % len(g)
                        if len(g[k]) == 2 and hypot(g[k][0][0] - g[k][1][0], g[k][0][1] - g[k][1][1]) < .01: g[k] = [q, q]; continue
                        if end: rest = cut(g[k][::-1] if ahead else g[k], end)[1]; g[k] = rest[::-1] if ahead else rest; break
                        z = -1 if ahead else 0; old = g[k][z]; g[k][z] = q
                        if len(g[k]) == 4: w = 2 if ahead else 1; g[k][w] = (g[k][w][0] + q[0] - old[0], g[k][w][1] + q[1] - old[1])
                        break
        out.append([x for i, e in enumerate(g) for x in ([new[i, True]] if (i, True) in new else []) + [e] + ([new[i, False]] if (i, False) in new else [])])
    return out
def drawn(P, by):
    side = max(x - y * SLANTED for e in P[0] for x, y in e); return [[[(x - by, y) if side - (x - y * SLANTED) < 2 else (x, y) for x, y in e] for e in P[0]], *P[1:]]
def unlooped(P):
    out = []
    for g in P:
        g = [list(e) for e in g]
        for flip in (False, True):
            for i, e in enumerate(g):
                e = e[::-1] if flip else e; j = (i + (-1 if flip else 1)) % len(g); stem = g[j][::-1] if flip else g[j]
                if len(e) < 4 or len(stem) > 2 or abs(stem[0][0] - stem[1][0]) > .01: continue
                x, y = e[3]; side = 1 if e[0][0] > x else -1; t = next((k / 400 for k in range(1, 399) if (cut(e, k / 400)[1][0][0] - x) * side <= .5), None)
                if t is None: continue
                q = x, cut(e, t)[1][0][1]
                if (q[1] - y) * (stem[1][1] - y) <= 0: continue
                a, b = e[0]; part = [e[0], (a + (x - a) * .45, b), (a + (x - a) * .75, b + (q[1] - b) * .5), q]; g[i] = part[::-1] if flip else part; g[j] = [g[j][0], q] if flip else [q, g[j][1]]
        out.append(g)
    return out
