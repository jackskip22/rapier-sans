from functools import cache
from math import atan2, cos, degrees, hypot, pi, radians, sin, tan
from unicodedata import normalize
from mono.needs import PARTED, RAISED, SUNK
from mono.lean import FLOOR, STEP, circle, leaned
from mono.laws import shape
from mono import shared as common
from mono.heights import BOXES, LONG, SHORT, SLANTS, arrowed, barred
from shapely.geometry import LineString
from . import anew, approved, black, italic, light, shapes, signs, stroke, swing, thin, floats
from .pen import G, K, LEAN, RISE, Pen, angle, now, sized
from .world import SAME
from . import marks, ringed
from .bolder import DOT, heavier
from .wed import TIED, made, wed
from .rules import EMPTY, LOOSE, OPEN, SPACE, SPACES, characters, inked, old as before

OWN = set('.,:;…‘’“”\'"&@*?%+=×§−±÷≠‰¿~≈≅∫∓')
STAGES = 100, 300, 400, 700, 880, 900, 1000
AGED = (100, -4), (318, 0), (469, 0), (771, 0), (900, 0), (1000, 0), (1300, 0)
FLAT = {'x': 70, 'X': 45, 'ҳ': 70, 'Ҳ': 45, 'Җ': 50, 'җ': 50, 'Z': 90, 'z': 40, 'k': 40, 'K': 25, 'V': 28, 'v': 28, 'A': 18, 'W': 14, 'w': 20, 'M': 14, 'N': 10, 'y': 18, 'к': 40, 'қ': 40, 'Қ': 25, 'И': 10, 'и': 10, 'м': 14, 'У': 18, 'Λ': 18, 'Δ': 18, 'λ': 24, 'χ': 40, 'Ж': 50, 'ж': 50, 'Σ': 40}
ROUNDER = {'\u030a': 1.3, '\u0327': 1.35, **dict.fromkeys('\u0302\u030c', 1.35)}
BLADE = {'\u0300': (226, -126, 0), '\u0301': (226, 126, 0), '\u030b': (196, 126, 252)}
def blade(m, k):
    wide, lean, step = BLADE[m]; out = []
    for n, g in enumerate(k):
        ys = [y for e in g for _, y in e]; low, high = min(ys), max(ys); mid = 300 + (n - (len(k) - 1) / 2) * step
        row = {y: sum(f(x for e in g for x, v in e if abs(v - y) < 1) for f in (min, max)) / 2 for y in (low, high)}
        out.append([[(mid + (lean if y > (low + high) / 2 else -lean) / 2 + (wide if x > row[high if y > (low + high) / 2 else low] else -wide) / 2, y) for x, y in e] for e in g])
    return out
ULTRA = dict.fromkeys('fƒtrl', -62) | {'≈': -420, '≅': -420, 'ς': -130, 'ζ': -130, 'ξ': -100, 'δ': -70, '±': -60, '∓': -60, 'Ә': -170, 'ә': -40}
STEMS_FIRST = {**dict.fromkeys('kKкқҚЖжҖҗ', 1), **dict.fromkeys('MNИим', 2)}
CROWD = {'e': -80, 'E': -60, 'S': -60, 's': -40, 'Z': -60, 'z': -30, 'B': -40, 'G': -50, 'a': -30, 'g': -40, 'R': -20, 'ә': -80, 'Ә': -60, 'З': -60, 'з': -50, 'ε': -50, 'Э': -50, 'Є': -50, 'э': -40, 'є': -40, 'в': -30, 'Ө': -40, 'ө': -60, 'Θ': -40, 'Я': -20, 'ξ': -40, 'Ξ': -30}
DOTTED = 'ij.:;!?…•÷¿'
FINE = 20
LIFTED = dict.fromkeys('≡∝≅∈∉∋⊂⊃⊆⊇∘⋅<>', 55) | {'¬': 76, '∞': 83, '~': 22, '≈': 22}
HOOK = 22, 54, 70, 98, 106, 110, 150
RAISED_ = 20, 52, 66, 98, 110, 116, 150
STRONG = {'©': (7, 9, 13), '®': (6, 7, 9), '℗': (6, 6, 6), 'Ⓓ': (6, 6, 6), 'ª': (7, 9, 9), 'º': (7, 9, 6), '™': (5, 5, 3), '@': (10, 11, 16), '€': (0, 7, 6), '$': (6, 16, 14)}
THINNER = dict.fromkeys('¨·∶•', 6)
ROOM = {100: (9, 4), 300: (9, 4), 400: (9, 4), 700: (7, 5), 880: (4, 3), 900: (5, 3), 1000: (0, 0)}

def floated(c): return floats.CASED.get(c, c) in floats.ALL
LONE = dict(zip('ˆˇ˘˙˚˛˜˝', '\u0302\u030c\u0306\u0307\u030a\u0328\u0303\u030b'))
def shared(c): return c not in LONE and c != '₾' and not made(c) and (c not in SAME and c in 'ªº∉ℕℤℚℝℂ' or c not in SAME and not c.isalpha() and c not in OWN and len(normalize('NFD', c)) == 1 and c.isprintable() and c != ' ')
SHARED = {c for c in map(chr, characters()) if shared(c)}
ACCENTED = [c for c in map(chr, characters()) if c not in SAME and len(normalize('NFD', c)) == 2 and c not in SHARED and (normalize('NFD', c)[1] in signs.MARKS or made(c)) or c not in SAME and len(normalize('NFD', c)) == 3 and made(c)]

def strong(P, c, w):
    a, b, d = STRONG[c]; d = along(w, 0, 0, 0, a, b, b, d)
    if not d: return P
    ends = [(min(v), max(v)) for v in zip(*[q for g in P for e in g for q in e])]; fit = lambda q: tuple(min(max((v - (lo + hi) / 2) * (hi - lo) / (hi - lo + 2 * d) + (lo + hi) / 2, lo), hi) for v, (lo, hi) in zip(q, ends)); near = lambda v, u: min(max(v, u - d), u + d)
    lines = [[q for e in g for q in ([e[0]] if len(e) == 2 else [signs.split(e, k / 12)[0][-1] for k in range(12)])] for g in P]; Q = [[[(near(x, u), near(y, v)) for (x, y), (u, v) in zip(e, f)] for e, f in zip(g, h)] for g, h in zip(thinner(P, -d), P)]
    def covered(x, y, r): return sum((a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(r, r[1:] + r[:1])) % 2 == 1
    for g, h, own in zip(Q, P, lines):
        for i, e in enumerate(h):
            (x, y), (u, v) = e[0], e[-1]; far = hypot(u - x, v - y)
            if len(e) != 2 or far < 9: continue
            t, m = ((u - x) / far, (v - y) / far), ((x + u) / 2, (y + v) / 2)
            if any(covered(m[0] - s * t[1] * 2, m[1] + s * t[0] * 2, r) for r in lines if r is not own for s in (1, -1)) and len(h[i - 1]) == 4 and len(h[(i + 1) % len(h)]) == 4:
                for (px, py), k, n in ((e[0], 0, i - 1), (e[1], 1, (i + 1) % len(h))): q = g[i][k]; s = (q[0] - px) * t[0] + (q[1] - py) * t[1]; q = px + s * t[0], py + s * t[1]; g[i][k] = q; g[n][-1 if k == 0 else 0] = q
    return [[[fit(q) for q in e] for e in g] for g in Q]
def along(w, *v): return next(v[i] + (v[i + 1] - v[i]) * (w - STAGES[i]) / (STAGES[i + 1] - STAGES[i]) for i in range(6) if w <= STAGES[i + 1])
def moved(P, dx, dy=0): return [[[(x + dx, y + dy) for x, y in e] for e in g] for g in P]
def scaled(g, k):
    xs, ys = zip(*[q for e in g for q in e]); x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [[(x + (a - x) * k, y + (b - y) * k) for a, b in e] for e in g]
def tall(g): ys = [y for e in g for _, y in e]; return max(ys) - min(ys)

def aged(w):
    if w in STAGES: return AGED[STAGES.index(w)]
    return next((p + (q - p) * (w - a) / (b - a), 0) for a, b, (p, _), (q, _) in zip(STAGES, STAGES[1:], AGED, AGED[1:]) if a < w < b)
CALM = {'¤': 700}
def sign(c, w):
    old, ink = aged(min(w, CALM.get(c, w))); signs.INK[1] = w == 900
    try: return signs.shaped(c, old, ink) if ink else signs.letter(c, old)
    finally: signs.INK[1] = False
def marked(draw, w):
    old, signs.INK[0] = aged(w)
    try: return draw(old)
    finally: signs.INK[0] = 0
def lone(accented, plain_):
    def draw(old): own = signs.hand('.', old)[:3]; return signs.draw(accented, old, signs.LOOK, own)[len(signs.draw(plain_, old, signs.LOOK, own)):]
    return draw

def inset(P, d):
    def way(a, b): n = hypot(b[0] - a[0], b[1] - a[1]); return ((b[0] - a[0]) / n, (b[1] - a[1]) / n) if n > 1e-6 else None
    def first(e): return next((v for v in (way(e[0], q) for q in e[1:]) if v), None)
    def last(e): return next((v for v in (way(q, e[-1]) for q in e[-2::-1]) if v), None)
    lift = lambda y: d * max(-1, min(1, (y - 265) / 165)); out = []
    for g in P:
        n = len(g); into, leave = [first(e) for e in g], [last(e) for e in g]
        for i in range(n): into[i] = into[i] or into[(i + 1) % n]; leave[i] = leave[i] or leave[i - 1]
        def corner(i):
            u, v = leave[i - 1], into[i]; a, b = (u[1], -u[0]), (v[1], -v[0]); k = max(.35, 1 + a[0] * b[0] + a[1] * b[1]); x, y = g[i][0]; m, r = (a[0] + b[0]) / k, (a[1] + b[1]) / k
            return x + d * m, y + d * r + lift(y) + r * abs(lift(y + (62 if r > 0 else -62)) - lift(y)) / 2
        at, made = [corner(i) for i in range(n)], []
        for i, e in enumerate(g):
            p, q = at[i], at[(i + 1) % n]
            if len(e) == 2 and (q[0] - p[0]) * (e[1][0] - e[0][0]) + (q[1] - p[1]) * (e[1][1] - e[0][1]) < 0: at[i] = at[(i + 1) % n] = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        for i, e in enumerate(g):
            p, q = at[i], at[(i + 1) % n]
            if len(e) == 2: made.append([p, q]); continue
            sx, sy = (max(.2, min(2, (q[j] - p[j]) / (e[3][j] - e[0][j]) if abs(e[3][j] - e[0][j]) > 8 else 1)) for j in (0, 1))
            made.append([p, (p[0] + (e[1][0] - e[0][0]) * sx, p[1] + (e[1][1] - e[0][1]) * sy), (q[0] + (e[2][0] - e[3][0]) * sx, q[1] + (e[2][1] - e[3][1]) * sy), q])
        out.append(made)
    return out

def even(w): return 1 if w <= 700 else .8
def drawn(c, w, joint=None): new = joint is None; s = Pen(w, even(w) if joint is None or w < 400 else joint, new); f, wide = G[c]; f(s, c); return s.P, Pen(max(w, 300), 0, new).z(wide)
def opened(c, w):
    x, y, k = OPEN[w]; (A, _), (B, wide) = drawn(c, x + FLAT.get(c, 0), .8), drawn(c, y + CROWD.get(c, 0) + (w == 1000) * ULTRA.get(c, 0), .8)
    if c in STEMS_FIRST: stems = STEMS_FIRST[c]; A = drawn(c, x, .8)[0][:stems] + A[stems:]
    P = [[[(p[0], q[1]) for p, q in zip(e, f, strict=True)] for e, f in zip(g, h, strict=True)] for g, h in zip(A, B, strict=True)]
    (a, b), (l, r) = signs.size(P), signs.size(B); out = []
    for g, h in zip(P, B):
        (lo, hi), (bl, bh) = signs.size([g]), signs.size([h]); dot = c in DOTTED and bh - bl < 300 and len(g) == 4 and all(len(e) == 4 for e in g) and abs((bh - bl) / tall(g) - 1) < .02
        f = (bh - bl) / (hi - lo) if dot else k; m = (lo + hi) / 2; out.append([[(l + (m - a) * k + (x - m) * f, y) for x, y in e] for e in g])
    if c in 'Mм': out = hung(out)
    if c == 'N': out = strung(out)
    if c == 'ẞ': p = [e[0] for e in out[1]]; p[5] = p[4][0] - (p[4][1] - p[5][1]) * (p[1][0] - p[0][0]) / (p[1][1] - p[0][1]), p[5][1]; out[1] = ringed_(*p)
    if c in 'Ии': out = mirrored(strung(mirrored(out)))
    return ruled(out), l + (b - a) * k + wide - r
def strung(P):
    (l, a), (c, r) = (signs.size([g]) for g in P[:2]); V = [e[0] for e in P[2]]; top, f, yl = V[1][1], V[2][0] - V[1][0], V[0][1]; up = (top - (a - l - f) * yl / (r - l - f) + yl) / 2
    return [[[(x, up if y else 0) for x, y in e] for e in P[0]], [[(x, top if y > top / 2 else top - up) for x, y in e] for e in P[1]], ringed_((l, yl), (l, top), (l + f, top), (r, top - yl), (r, 0), (r - f, 0))]
def ringed_(*p): return [[p[i - 1], p[i]] for i in (*range(1, len(p)), 0)]
def mirrored(P): return [[[(-x, y) for x, y in e[::-1]] for e in g[::-1]] for g in P]
def hung(P):
    A, B, V = ([e[0] for e in g] for g in P); (l, r), (a, b) = ([f(x for x, _ in g) for f in (min, max)] for g in (A, B)); s = (V[0][1] - V[8][1]) / (V[8][0] - l); top = V[1][1]; f = V[2][0] - V[1][0]; m = (l + b) / 2
    up = (top - (r - l - f) * s + V[0][1]) / 2; V = [(l, V[0][1]), (l, top), (l + f, top), (m, top - (m - l - f) * s)]; foot = P[2][8][0]; V += [*[(l + b - x, y) for x, y in V[2::-1]], (l + b - foot[0], foot[1]), foot]
    return [*[[[(x, up if y > 9 else y) for x, y in e] for e in g] for g in P[:2]], [[p, q] for p, q in zip(V, V[1:] + V[:1])]]
def ruled(P):
    out, (l, r) = [], signs.size(P)
    for g in P:
        p = [e[0] for e in g]; n = len(p); way = [(q[0] - o[0], q[1] - o[1]) for o, q in zip(p, p[1:] + p[:1])]; slant = [i for i, v in enumerate(way) if min(map(abs, v)) > 20]
        if n == 4 and all(len(e) == 2 for e in g): i = max(range(2), key=lambda i: hypot(*way[i]) + hypot(*way[i + 2])); slant = [i, i + 2] if {i, i + 2} <= {*slant} else []
        if n in (4, 5) and len(slant) == 2 and all(len(e) == 2 for e in g):
            i, k = slant; (ax, ay), (bx, by) = way[i], way[k]
            if ax * bx + ay * by < 0 < abs(ax * by - ay * bx) < .16 * hypot(ax, ay) * hypot(bx, by):
                far = lambda i: max(abs(p[j % n][0] - (l + r) / 2) for j in (i, i + 1)); i, k = (i, k) if far(i) < far(k) else (k, i); u = way[k]; a, b = p[i], p[(i + 1) % n]; m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                def met(o, v): t = ((o[0] - m[0]) * v[1] - (o[1] - m[1]) * v[0]) / (u[0] * v[1] - u[1] * v[0]); return m[0] + u[0] * t, m[1] + u[1] * t
                p[i], p[(i + 1) % n] = met(a, way[i - 1]), met(b, way[(i + 1) % n]); g = [[p[j], p[(j + 1) % n]] for j in range(n)]
        out.append(g)
    return out
def curved(P):
    out = []
    for g in P:
        h = []
        for e in g:
            if len(e) == 4:
                a, b, c, d = e; x, y = d[0] - a[0], d[1] - a[1]
                if abs(x) > 2 and abs(y) > 2:
                    for p, q in (((x, 0), (0, y)), ((0, y), (x, 0))):
                        u, v = [abs(m[0] - n[0]) + abs(m[1] - n[1]) for m, n in ((b, a), (d, c))]; far = [abs(sum(r)) for r in (p, q)]
                        if abs((b[1] - a[1]) if p[0] else (b[0] - a[0])) < .01 and abs((d[1] - c[1]) if q[0] else (d[0] - c[0])) < .01 and .58 < u / far[0] < .64 and .58 < v / far[1] < .64: e = [a, (a[0] + p[0] * K, a[1] + p[1] * K), (d[0] - q[0] * K, d[1] - q[1] * K), d]
            h.append(e)
        out.append(h)
    return out
def short(P, wide): l, r = signs.size(P); d = (r - l) * .16; return [[[(l + (x - l) * .84, y) for x, y in e] for e in g] for g in P], wide - d
ACROSS, ALONG = {100: 100, 300: 300, 400: 391, 609: 629, 800: 610, 900: 725, 1000: 735}, {100: 100, 300: 300, 400: 385, 609: 720, 800: 800, 900: 880, 1000: 925}
def at_(table, w): k = [*table]; b = next((v for v in k[1:] if w <= v), k[-1]); a = k[k.index(b) - 1]; return table[a] + (table[b] - table[a]) * (w - a) / (b - a)
KEPT = [False]
def celled(w): return not KEPT[0] and 600 < w < 700
def wider_as_before(look, *a):
    was, KEPT[0] = KEPT[0], True
    try: return look(*a)
    finally: KEPT[0] = was
def figure(c, w, shut=False):
    was, signs.CELL[0] = signs.CELL[0], celled(w)
    try: P, wide = figure_cut(c, w, shut)
    finally: signs.CELL[0] = was
    if w >= 300 or KEPT[0]: return P, wide
    P = moved(P, (signs.FIGURE - wide) / 2); l, r = signs.size(P); over = (r - l - signs.FIGURE + 2 * NEAREST) / 2
    if c == '0' and over > 0: P = breathed(P, -over)
    return P, signs.FIGURE
def figure_cut(c, w, shut):
    wide = sign('0', w)[1]; x, y = at_(ACROSS, w), at_(ALONG, w) - along(w, 0, 0, 0, 0, 20, 25, 50) * (c in '3569')
    if celled(w): x, y = FIGURES
    P = [[[(p[0], q[1]) for p, q in zip(e, f, strict=True)] for e, f in zip(g, h, strict=True)] for g, h in zip(figure_(c, x), figure_(c, y), strict=True)]
    if w <= 700: d = (wide - sign('0', x)[1]) / 2; w = min(w, inked(700)); return moved(opener(P, c == '9', w) if c in '69' and not shut else five(P) if c == '5' else P, d), wide
    (l, r), (a, b) = signs.size(sign('0', w)[0]), signs.size(figure_('0', x))
    if c in '69': P = rounded(P, c == '9', along(w, 0, 0, 0, .3, .95, 1, 1))
    side = 16 if w == 1000 else max(40, (wide - r + l) / 2); k = (r - l) / (b - a); P = [[[(side + (x - a) * k, y) for x, y in e] for e in g] for g in P]; P = fuller(P, {900: 3, 1000: 31}.get(w, -2)); return opener(P, c == '9', w) if c in '69' and not shut else five(P) if c == '5' else P, r - l + 2 * side
def fuller(P, d):
    sense = thin.turn(thin.flat(max(P, key=lambda g: abs(thin.turn(thin.flat(g)))))) > 0; side = lambda v: 0 if abs(v[1]) < .17 else d if (v[1] > 0) == sense else -d; out = []
    for g in P:
        n = len(g); into = [thin.leaves(e) for e in g]; from_ = [thin.arrives(e) for e in g]
        for i in range(n): into[i] = into[i] or into[(i + 1) % n]; from_[i] = from_[i] or from_[i - 1]
        at = []
        for i in range(n):
            u, v, (x, y) = from_[i - 1], into[i], g[i][0]; a, b, c = side(u), side(v), u[0] * v[1] - u[1] * v[0]
            if abs(c) < .15: at.append((x + (a + b) / 2, y)); continue
            t = (b - a) * v[1] / c; at.append((x + a + t * u[0], y + t * u[1]))
        out.append([[p, q] if len(e) == 2 else [p, *((m[0] + (h[0] - o[0]) * ((q[0] - p[0]) / (e[3][0] - e[0][0]) if abs(e[3][0] - e[0][0]) > 2 else 1), m[1] + (h[1] - o[1]) * ((q[1] - p[1]) / (e[3][1] - e[0][1]) if abs(e[3][1] - e[0][1]) > 2 else 1)) for m, o, h in ((p, e[0], e[1]), (q, e[3], e[2]))), q] for e, p, q in zip(g, at, at[1:] + at[:1])])
    (l, r), (a, b) = signs.size(P), signs.size(out); return [[[(l + (x - a) * (r - l) / (b - a), y) for x, y in e] for e in g] for g in out]
def figure_(c, w): P = curved(sign(c, w)[0]); return shouldered(P, inked(700) if signs.CELL[0] else w) if c == '0' else waisted(P, w) if c == '8' else P
def shouldered(P, w):
    l, r = signs.size(P); m, grow = (l + r) / 2, along(w, 1.045, 1.055, 1.066, 1.055, 1.02, 1.01, 1); out = []
    for g in P:
        a, b = signs.size([g]); ys = [y for e in g for _, y in e]; y0 = (min(ys) + max(ys)) / 2; k = along(w, *[common.SHOULDER] * 4, .67, .64, K) + (0 if b - a > .98 * (r - l) else along(w, .016, .036, .036, .036, .05, .05, 0)); add = (r - l) * (grow - 1) / 2; f = 1 + 2 * add / (b - a); h = []
        for p, u, v, q in g: p, q = ((m + (x - m) * f, y) for x, y in (p, q)); side = abs(p[1] - y0) < 1; h.append([p, (p[0], p[1] + (q[1] - p[1]) * k) if side else (p[0] + (q[0] - p[0]) * K, p[1]), (q[0] + (p[0] - q[0]) * K, q[1]) if side else (q[0], q[1] + (p[1] - q[1]) * k), q])
        out.append(h)
    return out
def five(P):
    bowl, stem, bar = P; V, (l, r), B, (low, top) = stem[2][1][0] - stem[0][0][0], signs.size([bowl]), bar[0][1][1] - bar[0][0][1], (min(p[1] for e in bowl for p in e), 468); l -= common.BOWL[0]; r += common.BOWL[1]; m, y = (l + r) / 2, (low + top) / 2
    ray = tan(radians(common.RAY)) * (top - low) / (r - l); lean = tan(radians(common.STEM)); arc = lambda x, h: [(m, h), (m + (x - m) * K, h), (x, y + (h - y) * K), (x, y)]
    def cut(C, way):
        at = lambda t, i: sum(k * p[i] for k, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), C)); s, t = 0, 1
        for _ in range(50): k = (s + t) / 2; s, t = (k, t) if (at(k, 1) - y) * way > (m - at(k, 0)) * ray else (s, k)
        return signs.split(C, s)[0]
    over, under, high, deep = cut(arc(l, low), -1), cut(arc(l + V, low + B), -1), cut(arc(l, top), 1), cut(arc(l + V, top - B), 1); back = lambda e: e[::-1]
    ring = [[over[3], under[3]], back(under), arc(r - V, low + B), back(arc(r - V, top - B)), deep, [deep[3], high[3]], back(high), arc(r, top), back(arc(r, low)), over]
    b, by = deep[3]; xr = b + (710 - by) * lean; x = xr - V; a = (x - (710 - y - m * ray) * lean) / (1 + ray * lean)
    end = r - (r - l) * common.BAR; box = lambda *p: [[q, n] for q, n in zip(p, (*p[1:], p[0]))]
    return [ring, box((a, y + (m - a) * ray), (x, 710), (xr, 710), (b, by)), box((x, 710 - B), (x, 710), (end, 710), (end, 710 - B))]
def waisted(P, w):
    f_, h_ = along(w, .56, .52, .5, .5, .5, .5, .5), along(w, 0, .7, 1, 1, 1, 1, 1)
    l, r = signs.size(P); m, out = (l + r) / 2, []; tall = {id(g): [f(y for e in g for _, y in e) for f in (min, max)] for g in P}; low = min(a for a, _ in tall.values())
    for pair in (sorted((g for g in P if (sum(tall[id(g)]) < 750) == under), key=lambda g: tall[id(g)][0] - tall[id(g)][1]) for under in (True, False)):
        under = tall[id(pair[0])][0] == low; half = (r - l) / 2 * common.SEAT * (1 if under else common.HEAD); lo, hi = tall[id(pair[0])]; y = (lo + hi) / 2 + (hi - lo) * (common.SINKS if under else common.RISES); first = signs.size([pair[0]])
        for i, g in enumerate(pair):
            a, b = signs.size([g]); lo, hi = tall[id(g)]; h = half - (a - first[0]); at = lambda p: (m, hi if p[1] > (lo + hi) / 2 else lo) if abs(p[0] - (a + b) / 2) < 1 else (m + h * (1 if p[0] > m else -1), y); new = []
            for p, *_, q in g:
                p, q = at(p), at(q); top = max(p[1], q[1]) > y + 1; kv, kh = (.62, f_) if top == under else (.6, .6); kv, kh = (kv + (.62 - kv) * h_, kh + (.6 - kh) * h_) if i else (kv, kh); n = lambda s, t: (s[0], s[1] + (t[1] - s[1]) * kv) if s[1] == y else (s[0] + (t[0] - s[0]) * kh, s[1]); new.append([p, n(p, q), n(q, p), q])
            out.append((P.index(g), new))
    return [g for _, g in sorted(out, key=lambda t: t[0])]
def opener(P, over, w):
    grow, far = max(0, min(1, (w - 410) / 199)), max(0, min(1, (w - 609) / 291))
    if not grow: return P
    x0, x1 = signs.size(P); turn = (lambda p: (x0 + x1 - p[0], 710 - p[1])) if over else (lambda p: p); A, H, G = [[[turn(p) for p in e] for e in g] for g in P]; drop, slim, deep = 8 * grow + 8 * far, 4 * grow + 8 * far, 58
    l, m, r, high, low, side = A[0][0][0], A[0][-1][0], A[1][-1][0], A[0][-1][1] - drop, A[2][-1][1], A[0][0][1]; at = lambda t, C, i: sum(k * p[i] for k, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), C))
    n = lambda p, q, flank, kv, kh: [p, (p[0], p[1] + (q[1] - p[1]) * kv), (q[0] + (p[0] - q[0]) * kh, q[1]), q] if flank else [p, (p[0] + (q[0] - p[0]) * kh, p[1]), (q[0], q[1] + (p[1] - q[1]) * kv), q]
    a, b = H[0][0][0], H[1][-1][0]; lo, hi = H[0][-1][1] - slim, H[2][-1][1] - drop + slim; y = (lo + hi) / 2; H = [n((a, y), (m, lo), 1, .6, .6), n((m, lo), (b, y), 0, .6, .6), n((b, y), (m, hi), 1, .6, .6), n((m, hi), (a, y), 0, .6, .6)]
    u, v = -900, high
    for _ in range(50):
        z = (u + v) / 2; C = [(l, side), (l + (a - l) * .7, z), (m - (m - l) * .44, high), (m, high)]; s, t = 0, 1
        for _ in range(40): k = (s + t) / 2; s, t = (k, t) if at(k, C, 0) < a else (s, k)
        u, v = (z, v) if at(s, C, 1) < high - deep else (u, z)
    A = [C, n((m, high), (r, (high + low) / 2), 0, K, K), n((r, (high + low) / 2), (m, low), 1, K, K), A[3]]; top = G[4][-1][1] + slim; foot = y - 110 * far
    G[4] = [G[4][0], (G[4][1][0], G[4][1][1] + slim * .4), (G[4][2][0], top), (m, top)]; G[5] = n((m, top), (a, high - deep + 14), 0, .62, .6); G[6] = [(a, high - deep + 14), (a, foot)]; G[7] = [(a, foot), G[7][-1]]
    return [[[turn(p) for p in e] for e in g] for g in (A, H, G)]
def rounded(P, over, t):
    l, r = signs.size(P); turn = (lambda p: (l + r - p[0], 710 - p[1])) if over else (lambda p: p); P = [[[turn(p) for p in e] for e in g] for g in P]; low, high = (f(y for g in P for e in g for _, y in e) for f in (min, max)); mid = (low + high) / 2
    def bowed(e):
        a, b = e[0], e[-1]; side = a if abs(a[0] - l) < 1 else b if abs(b[0] - l) < 1 else None
        if not side: return e
        if len(e) == 2: return [(x, y + (mid - y) * t) if abs(x - l) < 1 else (x, y) for x, y in e]
        far = b if side is a else a; y = side[1] + (mid - side[1]) * t; new = [(l, y), (l, y + (far[1] - y) * K), (far[0] + (l - far[0]) * K, far[1]), far]; return new if side is a else new[::-1]
    return [[[turn(p) for p in bowed(e)] for e in g] for g in P]
def rough(c, w, narrow=False):
    if ord(c) in EMPTY: return [], Pen(w).z('250/214') if w <= 400 else (SPACE if w > 700 else .43) * upright('n', w)[1]
    if c in SHARED: return figure(c, w) if c.isdigit() else short(*sign(c, w)) if c == '-' else (lambda P, wide: (curved(P), wide))(*sign(c, w)) if c == '€' else (lambda P, wide: (kept(sign(c, 300)[0], P), wide))(*sign(c, w)) if w < 300 and c in 'ℂℚ∈∋∉' else sign(c, w)
    if w == 1000 and not narrow and (own := black.drawing(c)): return black.aligned(own[0], opened(c, 900)[0]), own[1]
    if w == 1000 and not narrow and c in 'sS?':
        x, y, k = OPEN[w]; s = black.Wide(x, y + CROWD.get(c, 0), k); f, wide = G[c]; f(s, c); a, b = signs.size(s.P[:1]); return moved(s.P, 16 - a), b - a + 32
    if w in OPEN and not narrow: P, wide = opened(c, w); return (black.settled(P) if w == 1000 or c in 'Ззε' else P), wide
    if w >= 300 or c in light.SELF: return drawn(c, w)
    P, wide = drawn(c, 300); share, sx = (300 - w) / 200, 1; (a, b) = signs.size(P)
    for _ in range(3):
        Q = thin.slimmed(P, share, sx); (l, r) = signs.size(Q)
        if b - a <= 260: break
        sx = (b - a - .7 * FINE * share) / (r - l)
    if b - a > 260: Q = [[[((a + b) / 2 + (x - (l + r) / 2) * sx, y) for x, y in e] for e in g] for g in Q]
    return light.AFTER.get(c, list)(kept(P, Q)), wide

def kept(P, Q):
    from shapely.geometry import LineString, Point
    unit, line = (lambda a, b: thin.unit(a, b) or (1, 0)), thin.flat
    def others(R, n): return thin.solid([g for i, g in enumerate(R) if i != n])[0]
    out = [[list(e) for e in g] for g in Q]
    for n, (g, h) in enumerate(zip(P, Q)):
        if len(P) == 1 or not all(len(e) == 2 for e in g) or len(g) != 4: continue
        home = None; round_ = thin.turn(line(h)) > 0
        for i, (e, f) in enumerate(zip(g, h)):
            if hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]) > .85 * hypot(g[i - 1][1][0] - g[i - 1][0][0], g[i - 1][1][1] - g[i - 1][0][1]): continue
            home = home or (others(P, n), others(Q, n)); mid = lambda e: ((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2)
            if home[0].is_empty or not home[0].contains(Point(mid(e))): continue
            t = unit(*f); o = (t[1], -t[0]) if round_ else (-t[1], t[0]); m = mid(f); way = LineString([(m[0] - 400 * o[0], m[1] - 400 * o[1]), (m[0] + 400 * o[0], m[1] + 400 * o[1])]).intersection(home[1]); spans = [sorted((x - m[0]) * o[0] + (y - m[1]) * o[1] for x, y in (s.coords[0], s.coords[-1])) for s in (way.geoms if hasattr(way, 'geoms') else [way]) if s.length > 1]
            spans = [s for s in spans if s[1] > 0 and s[0] < 45]
            if not spans: continue
            a, b = min(spans); go = (max(a, -40) + min(b, a + 90)) / 2
            if a < -4 and b - a > 90 or go <= 0: continue
            before, after = unit(*h[i - 1]), unit(*h[(i + 1) % 4]); p = f[0][0] + before[0] * go / (before[0] * o[0] + before[1] * o[1]), f[0][1] + before[1] * go / (before[0] * o[0] + before[1] * o[1]); k = -(after[0] * o[0] + after[1] * o[1]); q = f[1][0] - after[0] * go / k, f[1][1] - after[1] * go / k
            out[n][i] = [p, q]; out[n][i - 1][1] = p; out[n][(i + 1) % 4][0] = q
    return out

def smooth(P, most=22):
    P = [[list(map(tuple, e)) for e in g] for g in P]; still = lambda e: all(hypot(q[0] - e[0][0], q[1] - e[0][1]) <= .01 for q in e); far = lambda q, c: hypot(q[0] - c[0], q[1] - c[1])
    for g in P:
        for i in range(len(g)):
            e, f = g[i - 1], g[i]; c = f[0]
            if still(e) or still(f): continue
            u, v = [q for q in e if far(q, e[-1]) > .01][-1], [q for q in f if far(q, c) > .01][0]; a, b = atan2(c[1] - u[1], c[0] - u[0]), atan2(v[1] - c[1], v[0] - c[0]); d = (b - a + pi) % (2 * pi) - pi
            if not .1 < abs(degrees(d)) < most or len(e) == 2 and len(f) == 2: continue
            m = b if len(f) == 2 else a if len(e) == 2 else a + d / 2
            if len(e) == 4: h = far(u, c); g[i - 1] = [e[0], e[1], (c[0] - cos(m) * h, c[1] - sin(m) * h), e[3]]
            if len(f) == 4: h = far(v, c); g[i] = [c, (c[0] + cos(m) * h, c[1] + sin(m) * h), f[2], f[3]]
    return P
def braced(P):
    (l, o), (_, a), (x, t), (_, top), (r, _), (_, b), (y, h), _ = (e[0] for e in P[-1]); w = (x - l + r - y) / 2; d = (a - h + t - b) / 2; p = [(l, o), (l, h + d), (l + w, t), (l + w, top), (r, top), (r, t - d), (r - w, h), (r - w, o)]
    return [*P[:-1], [[p[i], p[(i + 1) % 8]] for i in range(8)]]
def pointed(P):
    p = [e[0] for e in P[0]]; mean = lambda a, b: (a + b) / 2; i = max(range(7), key=lambda i: abs(p[i][0] - p[(i + 1) % 7][0]) < .1 and abs(p[i - 1][0] - p[(i + 2) % 7][0]) < 1 and abs(p[i - 1][0] - p[i][0]) > 99); p = p[i:] + p[:i]
    (x, y0), (_, y1), (far, end), (_, low), (at, m), (_, up), (_, start) = p; k = (end - y1) / (far - x); v = mean(abs(end - low), abs(y1 + k * (at - x) - m)); s = 1 if end > low else -1; at = x + (m + s * v - y1) / k; p = [(x, y0), (x, y1), (far, end), (far, end - s * v), (at, m), (far, start + s * v), (far, start)]
    return [[[p[i], p[(i + 1) % 7]] for i in range(7)], *P[1:]]
def plain(c, w, narrow=False):
    P, wide = rough(c, w, narrow)
    if italic.ON and c in 'wW' and len(P) == 4: P = italic.whole(P)
    return smooth(P) if c in SHARED or w > 700 or w < 300 or c in '~?sS&' else P, wide

def hook(w, x):
    if w == 1000: P = hook(900, 0); return [[[(x + p * 1.3, y) for p, y in e] for e in g] for g in P]
    s = Pen(w, even(w)); cut = along(w, 0, 8, 8, 8, 8, 8, 8); flat = lambda q: (q[0] + (cut - q[1]) * tan(radians(18)), cut) if q[1] > -20 else q; v, h, r = along(w, *HOOK), along(w, 22, 50, 64, 82, 86, 88, 114.4), along(w, 46, 46, 48, 52, 54, 56, 72.8); foot = along(w, -196, -196, -196, -204, -208, -210, -210) + h / 2
    s.flow(v, h, (x, along(w, 9, 22, 26, 26, 26, 26, 26), -108), (x - r, -92, -90), (x - r + along(w, 58, 58, 62, 80, 88, 92, 119.6), foot, 0), (x + along(w, 46, 50, 54, 70, 78, 82, 106.6), foot, 0)); k = lambda a, b: (a[0] + .3 * (b[0] - a[0]), a[1] + .3 * (b[1] - a[1]))
    return [[[flat(e[0]), k(flat(e[0]), e[2]), *e[2:]] if len(e) == 4 and e[0][1] > -20 else [*e[:2], k(flat(e[3]), e[1]), flat(e[3])] if len(e) == 4 and e[3][1] > -20 else [flat(q) for q in e] for e in g] for g in s.P]
def seat(w): return marks.bent(w) * .7
def hat(k, w, up):
    g = [(184, 592), (283, 718), (317, 718), (416, 592), (388, 592), (300, 703), (212, 592)]; g = g if up else [(600 - x, 1310 - y) for x, y in g]
    x, y = k[0][0][0]; i = min(range(7), key=lambda i: (g[i][0] - x) ** 2 + (g[i][1] - y) ** 2); g = g[i:] + g[:i]; return [[[a, b] for a, b in zip(g, g[1:] + g[:1])]]
def onward(P):
    def quarter(e):
        p, q, r, z = e; up = p[1] > z[1]; out = lambda i: not min(p[i], z[i]) - .01 <= q[i] <= max(p[i], z[i]) + .01 or not min(p[i], z[i]) - .01 <= r[i] <= max(p[i], z[i]) + .01
        if not out(0) and not out(1): return e
        k = lambda a, b: a + .6 * (b - a); return [p, (p[0], k(p[1], z[1])), (k(z[0], p[0]), z[1]), z] if up else [p, (k(p[0], z[0]), p[1]), (z[0], k(z[1], p[1])), z]
    return [[quarter(e) if len(e) == 4 else e for e in g] for g in P]
def waved(w):
    P = letter_('~', min(w, 700))[0]; l, r, _, _ = floats.size(P); wide, thick = along(w, 262, 293, 315, 357, 385, 389, 640), along(w, 18, 50, 64, 80, 86, 88, 96); lo, hi = along(w, 610, 598, 594, 592, 592, 592, 596), along(w, 714, 724, 730, 736, 742, 744, 744)
    k = 1
    for _ in range(30): Q = floats.mapped(floats.ribbon(floats.mapped(P, lambda x: x, lambda y: y * k), thick), lambda x: 300 + (x - (l + r) / 2) * wide / (r - l), lambda y: y); b, t = floats.size(Q)[2:]; k *= (hi - lo - thick) / max(1, t - b - thick)
    out = []
    for g in Q:
        g = [[(x, y + lo - b) for x, y in e] for e in g]
        for i, e in enumerate(g):
            if len(e) == 2: y = (e[0][1] + e[1][1]) / 2; g[i] = [(e[0][0], y), (e[1][0], y)]; g[i - 1][-1] = g[i][0]; g[(i + 1) % len(g)][0] = g[i][1]
        out.append(g)
    return out
def crown(m, w, b=''): return moved(marks.OVER[m](w), 300, marks.FOOT + marks.at(w, marks.AIR)) if m in marks.OVER else waved(w) if m == '\u0303' else onward(crowned(m, w, b)) if m == '\u0306' else crowned(m, w, b)
def crowned(m, w, b):
    k = marked(lambda old: signs.mark(m, old), min(w, 540) if m == '\u0306' else min(w, 900) if m in '\u030a\u0327' else w)
    if m == '\u0304' and w > 700: f = {880: 1.25, 900: 1.3, 1000: 1.4 if b and b in 'iI' else 1.9}[w]; return [[[(300 + (x - 300) * f, y) for x, y in e] for e in g] for g in k]
    if w == 1000 and m in BLADE: return blade(m, k)
    if w == 1000 and m in ROUNDER: f = ROUNDER[m]; return [[[(300 + (x - 300) * f, y) for x, y in e] for e in g] for g in k]
    if m == '\u030b' and w > 700: h = len(k) // 2; d = .24 * (before(w) - 700); return moved(k[:h], -d) + moved(k[h:], d)
    if m == '\u0306' and w > 540: f = 1 + .62 * (before(w) - 540) / 460; return [[[(300 + (x - 300) * f, y) for x, y in e] for e in g] for g in k]
    return hat(k, w, m == '\u0302') if m in '\u030c\u0302' and w < 300 else k
def accented(c, w):
    b, m = normalize('NFD', c); b = SAME.get(b, b); P, wide = letter_(b if m == '\u0328' else {'i': 'ı', 'j': 'ȷ'}.get(b, b), w); high = b.isupper() or b in 'hl'; top = (737 if b in 'hl' else 710) if high else 530; z = lambda x, y: x + (y - x) * max(-.2, min(1, (w - 400) / 500)); mid = lambda lo, hi: sum(signs.rows(P, lo, hi)) / 2
    if m == '\u030c' and b in 'dltL':
        k = marked(lone('ľ', 'l'), w); x = signs.rows(P, 500, 720)[1] + z(40, 34) + (z(-20, -24) if b == 't' else 0); return P + moved(k, x - signs.size(k)[0]), wide + (0 if b == 'L' else z(56, 62))
    if m == '\u0327' and b in 'GKLNRgklnr':
        k = marked(lone('ģ', 'g') if b == 'g' else lone('ņ', 'n'), w); x = mid(380, 540) if b == 'g' else mid(-20, 60); return P + moved(k, x - sum(signs.size(k)) / 2 - (20 if b == 'g' else 0)), wide
    if m == '\u0326': return P + moved(marked(lambda old: signs.mark(m, old), w), mid(-20, 40) - 300), wide
    if m == '\u0328': return P + hook(w, signs.rows(P, -20, 60)[1] - seat(w) if b in 'AEaui' else mid(-20, 60) + z(3, 12)), wide
    k = crown(m, w, b)
    if m == '\u0327': return P + moved(k, mid(-20, 40) - 300), wide
    x = mid(100, 300) if b == 'i' else mid(200, 400) if b == 'j' else mid(top - 130, top + 12) - (z(6, 4) if b == 'a' else 0)
    return P + moved(k, x - 300, signs.RISE + (27 if b in 'hl' else 0) if high else 0), wide
def stressed(c, w):
    b, *m = normalize('NFD', c); k = crown('\u0301', w)
    if len(m) == 2 or c == '΅':
        P, wide = plain(b, w) if c != '΅' else ([], 420); x = sum(signs.size(P)) / 2 if P else 210; two = marked(lambda old: signs.mark('\u0308', old), w); l, r = signs.size(two[:1]); a, z = signs.size(k); d = (z - a) / 2 + along(w, 22, 24, 24, 18, 14, 14, 14)
        P = P + moved(two[:1], x - d - r) + moved(two[1:], x + d - signs.size(two[1:])[0]) + moved(k, x - (a + z) / 2, 24); lo, hi = signs.size(P); room = max(0, 30 - lo); return moved(P, room), max(wide + room, hi + room + 30)
    P, wide = plain(SAME.get(b, b), w); k = moved(k, 24 - signs.size(k)[0], signs.RISE - 178); low = min(y for g in k for e in g for _, y in e); d = max(0, signs.size(k)[1] + along(w, 40, 40, 38, 30, 26, 26, 26) - signs.rows(P, low, 720)[0]); return moved(P, d) + k, wide + d
def seated_round(P):
    xs, ys = zip(*[signs.split(e, t / 24)[0][-1] for g in P for e in g for t in range(25)]); low, high, m = min(ys), max(ys), (min(xs) + max(xs)) / 2; k = 562 / (high - low)
    return [[[(m + (x - m) * k, -16 + (y - low) * k) for x, y in e] for e in g] for g in P]
def letter_(c, w):
    if c in 'ΆΈΉΊΌΎΏΐΰ΅': return stressed(c, w)
    if c in ACCENTED: return accented(c, w)
    P, wide = plain(c, w)
    if c == 's' and 400 < w < 880: P = seated_round(P)
    if black.heavy(w) and len(c) == 1 and c.isalpha(): P = black.laid(c, P, w)
    if black.heavy(w) and c in black.ENDS: P = black.finished(P, c)
    if c not in 'æœ': return P, wide
    E, room = letter_('e', w); dx = signs.size([P[-1]])[1] - signs.size(E)[0]; return P + moved(E, dx), dx + room

STEMS = {}
def stem(w):
    if w not in STEMS: a, b = signs.rows(plain('l', w, True)[0], 300, 400); STEMS[w] = b - a
    return STEMS[w]
def weight_of(t):
    lo, hi = 100, 900
    for _ in range(9): m = (lo + hi) / 2; lo, hi = (m, hi) if stem(m) < t else (lo, m)
    return round((lo + hi) / 2)
def small(c, k, t, x=0, y=0): m = weight_of(t / k); P = (signs.letter(c, 771 + (m - 700) * .645) if m > 700 else sign(c, m))[0] if c in SHARED and not c.isdigit() else curved((signs.letter(c, 771 + (m - 700) * .645) if m > 700 else sign(c, m))[0]) if c.isdigit() else plain(c, weight_of(t / k), True)[0]; a = signs.size(P)[0]; return [[[(x + (p - a) * k, y + q * k) for p, q in e] for e in g] for g in P]
def lapped(P):
    bar, leg = P; top = max(y for e in leg for _, y in e); deep = (max(y for e in bar for _, y in e) - top) / 2; i = next(i for i, e in enumerate(leg) if len(e) == 2 and all(abs(y - top) < .01 for _, y in e)); a, b = leg[i]; u, v = (a[0], top + deep), (b[0], top + deep); return [bar, [*leg[:i], [a, u], [u, v], [v, b], *leg[i + 1:]]]
def little(c, w, x=0, y=0): P = little_(c, w, x, y); return lapped(P) if c == '7' else P
def little_(c, w, x, y):
    P = small(c, HALF, along(w, *RAISED_), x, y)
    if w < 700: return P
    Q = signs.letter(c, along(w, 0, 0, 0, 1010, 1140, 1160, 1300))[0]; (a, b), (l, h) = signs.size(P), signs.size(Q); return [[[(a + (p - l) * (b - a) / (h - l), y + q * HALF) for p, q in e] for e in g] for g in Q]
def disc(x, y, r, hole=False):
    g = [[(x + r * a, y + r * b), (x + r * (a - .5523 * b), y + r * (b + .5523 * a)), (x + r * (.5523 * a - b), y + r * (.5523 * b + a)), (x - r * b, y + r * a)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]; return g if hole else [e[::-1] for e in g[::-1]]
def oval(x, y, rx, ry, hole=False): return [[(x + (a - x) * rx / ry, b) for a, b in e] for e in disc(x, y, ry, hole)]
def degree(w): v, h, f, side = (along(w, *each) for each in ((22, 58, 72, 96, 122, 136, 160), (22, 58, 72, 96, 98, 100, 108), (1, 1, 1, 1, 1.26, 1.58, 2.12), (54, 46, 41, 36, 33, 31, 16))); x = side + 156 * f; return [oval(x, 570, 156 * f, 156), oval(x, 570, 156 * f - v, 156 - h, True)], 2 * x
def sealed(c):
    q = .76 if c == 'R' else 1; k, R = (.58 if c == 'C' else .5) * q, 371 * q; mid = 726 - R
    def draw(w):
        f = ringed.wide(w); v, t = (along(w, *each) * (1 - (1 - q) * along(w, 0, .5, .7, 1, 1, 1, 1)) for each in ((22, 50, 62, 92, 100, 104, 122), (22, 50, 64, 94, 108, 114, 134))); P = strong(small(c, k, t, y=mid - 355 * k), {'C': '©', 'R': '®', 'P': '℗', 'D': 'Ⓓ'}[c], w); m, x = sum(signs.size(P)) / 2, R * f + 36
        return [oval(x, mid, R * f, R), oval(x, mid, R * f - v * (1 + (f - 1) * .7), R - v, True), *[[[(x + (a - m) * f + (0 if c == 'C' else 6 * q), b) for a, b in e] for e in g] for g in P]], 2 * x
    return draw
def trade(w):
    k, t = .5, along(w, 22, 46, 56, 78, 84, 88, 108); P, Q = (small(c, k, t, y=710 * (1 - k)) for c in 'TM'); Q = posted(Q); side, gap = along(w, 30, 28, 26, 24, 20, 20, 12), along(w, 60, 56, 52, 44, 38, 38, 36); (a, b), (l, r) = signs.size(P), signs.size(Q); return moved(P, side - a) + moved(Q, side + b - a + gap - l), 2 * side + b - a + gap + r - l
def raised(c, k, y, side=34):
    def draw(w): P = little(c, w, y=y) if c.isdigit() else small(c, k, along(w, *RAISED_), y=y); l, r = signs.size(P); return moved(P, side - l), r - l + 2 * side
    return draw
def wide_a(k, T, y):
    A, B = plain('a', 900)[0], plain('a', 1000)[0]; t = (T / k - 195) / 109; P = [[[(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(e, f, strict=True)] for e, f in zip(g, h, strict=True)] for g, h in zip(A, B, strict=True)]; P = swing.cut(P, 900 + 100 * t); return [[[(p * k, y + q * k) for p, q in e] for e in g] for g in P]
def ordinal(c, a):
    def draw(w):
        T = along(w, *RAISED_); f = 1 if a == 'a' and w >= 800 else along(w, 1, 1, 1, 1.14, 1.3, 1.36, 1.36); P = wide_a(.6, T, 398) if a == 'a' and w >= 800 else strong(small(a, .6, T / f, y=398), c, w); l, r = signs.size(P); return [[[(34 + (p - l) * f, q) for p, q in e] for e in g] for g in P], (r - l) * f + 68
    return draw
def number(w):
    P, wide = letter_('N', w); T = along(w, *RAISED_); f = along(w, 1, 1, 1, 1.14, 1.3, 1.36, 1.36); o = small('o', .66, T * 1.1 / f, y=262); l, r = signs.size(o); x = signs.size(P)[1] + along(w, 60, 60, 60, 50, 44, 40, 34); far = x + (r - l) * f; h = T * .92; y = min(118, 222 - h)
    return P + [[[(x + (p - l) * f, q) for p, q in e] for e in g] for g in o] + [[[p, q] for p, q in zip(bar, bar[1:] + bar[:1])] for bar in [[(x, y), (x, y + h), (far, y + h), (far, y)]]], far + 34
def fraction(a, b):
    def draw(w):
        T, k, lean = along(w, *RAISED_), .56, .40403; up = 710 * (1 - k); A, B = little(a, w, 34, up), little(b, w); h = T * .94 * hypot(1, lean) / 2; air = along(w, 46, 46, 46, 38, 36, 36, 36); step = 710 * k / 12; at = [710 * k * i / 12 for i in range(12)]
        x = max(signs.rows(A, up + y - 4, up + y + step + 4)[1] - (up + y) * lean for y in at) + air + h; dx = max(x + (y + step) * lean + h + air - signs.rows(B, y - 4, y + step + 4)[0] for y in at)
        bar = [(x - h, 0), (x - h + 710 * lean, 710), (x + h + 710 * lean, 710), (x + h, 0)]; P = A + [[[p, q] for p, q in zip(bar, bar[1:] + bar[:1])]] + moved(B, dx); return P, signs.size(P)[1] + 34
    return draw
SMALL = {'©': sealed('C'), 'Ⓓ': sealed('D'), '®': sealed('R'), '℗': sealed('P'), '™': trade, '°': degree, 'ª': ordinal('ª', 'a'), 'º': ordinal('º', 'o'), '№': number, '¹': raised('1', .56, 312), '²': raised('2', .56, 312), '³': raised('3', .56, 312), '½': fraction('1', '2'), '¼': fraction('1', '4'), '¾': fraction('3', '4')}
DIGITS = 'zero one two three four five six seven eight nine'.split()
DOWN = {f'{n}.dnom': '⁰¹²³⁴⁵⁶⁷⁸⁹'[i] for i, n in enumerate(DIGITS)}
UP, SINK, HALF, SIDE = 312, 432, .56, 34
def opening(c, k, y):
    def draw(w): T = along(w, *RAISED_); f = 1 if c == 'a' and w >= 800 else along(w, 1, 1, 1, 1.14, 1.3, 1.36, 1.36); P = wide_a(k, T, y) if c == 'a' and w >= 800 else small(c, k, min(T / f, 92 if c == 's' else 999), y=y); l, r = signs.size(P); return [[[(SIDE + (p - l) * f, q) for p, q in e] for e in g] for g in P], (r - l) * f + 2 * SIDE
    return draw
SMALL |= {c: (opening if a.isalpha() else raised)(a, HALF, UP) for c, a in RAISED.items() if c not in SMALL}
def sunk(c, by):
    def draw(w): P, wide = upright(c, w); return moved(P, 0, -by), wide
    return draw
def divided(a, w, b='0'):
    A, far = upright(a, w); B = upright(b, w)[0]; T, lean = along(w, *RAISED_), .40403; h = T * .94 * hypot(1, lean) / 2; air = along(w, 46, 46, 46, 38, 36, 36, 36); step = 710 * HALF / 12; at = [step * i for i in range(12)]
    x = max(signs.rows(A, UP + y - 4, UP + y + step + 4)[1] - (UP + y) * lean for y in at) + air + h; dx = max(x + (y + step) * lean + h + air - signs.rows(B, UP + y - 4, UP + y + step + 4)[0] for y in at)
    return A, far, [[[p, q] for p, q in zip(bar, bar[1:] + bar[:1])] for bar in [[(x - h, 0), (x - h + 710 * lean, 710), (x + h + 710 * lean, 710), (x + h, 0)]]], dx
def slashed(w):
    each = [(divided(a, w, '⁰'), divided('⁰', w, a)) for a in '⁰¹²³⁴⁵⁶⁷⁸⁹']; at = lambda d: d[2][0][0][0][0]; far = each[0][0][1]; top = max((d for d, _ in each), key=at); gap = at(top) + max(d[3] - at(d) for _, d in each) - far; wide = max(24, gap)
    return moved(top[2], (wide - gap) / 2 - far), wide
def parted(a, b):
    def draw(w):
        A, far, bar, dx = divided(a, w, (b or '⁰')[0]); P = A + bar
        if not b: return P, signs.size(P)[1] + SIDE
        for c in b: B, wide = upright(c, w); P = P + moved(B, dx, -UP); dx += wide - 22
        return P, dx + 22
    return draw
def dotted(c, room, x, y):
    def draw(w): wide = along(w, *room); P = upright('·', w)[0]; l, r = signs.size(P); lo, hi = [f(q for g in P for e in g for _, q in e) for f in (min, max)]; stem_ = signs.rows(upright(c, w)[0], 300, 400)[1] - upright(c, w)[1]; return moved(P, (stem_ + wide + signs.rows(upright(c, w)[0], 300, 400)[0]) / 2 + x - (l + r) / 2, y - (lo + hi) / 2), wide
    return draw
def flipped(c, over):
    def draw(w): P, wide = wider_as_before(letter_, c, w); return [[[(p if over else wide - p, 710 - q if over else q) for p, q in e[::-1]] for e in g[::-1]] for g in P], wide
    return draw
def struck(c, level=(), upright=(), lean=0):
    def draw(w):
        P, wide = letter_(c, w); (a, z), t = signs.size(P), along(w, 20, 50, 60, 78, 78, 70, 70); out = along(w, 40, 40, 40, 38, 36, 36, 30); mid = (a + z) / 2; way = thin.turn(thin.flat(max(P, key=lambda g: abs(thin.turn(thin.flat(g)))))) > 0; bars = [((a - out, y - t / 2), (z + out, y - t / 2), (z + out, y + t / 2), (a - out, y + t / 2)) for y in level]
        t = along(w, 22, 58, 72, 100, 110, 112, 120); f = along(w, 1, 1, 1, 1.1, 1.3, 1.4, 1.6) if len(upright) > 1 else 1; bars += [((mid + x * f - lean - t / 2, -66), (mid + x * f - lean + t / 2, -66), (mid + x * f + lean + t / 2, 776), (mid + x * f + lean - t / 2, 776)) for x in upright]; side = max(0, out - a + along(w, 40, 34, 30, 26, 20, 20, 12)) if level else 0
        return moved(P + [[[p, q] for p, q in zip(b, b[1:] + b[:1])][::1] if way else [[q, p] for p, q in zip(b, b[1:] + b[:1])][::-1] for b in bars], side), wide + 2 * side
    return draw
def linked(c, high):
    def draw(w):
        P, wide = letter_(c, w); room = ROOM.get(w, ROOM[400])[0]; P, wide = moved(P, -room), wide - 2 * room; lo, hi = signs.size(P); a, b = signs.rows(P, 200, 300); Q = [q for g in P for e in g for q in e]; end = max(y for _, y in Q) if high else 0; thick = along(w, 21, 61, 74, 112, 124, 128, 166.4); y = end - thick if high else 0
        ring = [(b, y), (b, y + thick), (hi + a - lo + 20, y + thick), (hi + a - lo + 20, y)]; return P + [[[p, q] for p, q in zip(ring, ring[1:] + ring[:1])]], wide
    return draw
SMALL |= {'f.roof': linked('f', True), 't.floor': linked('t', False)}
def undotted(c): return lambda w: (lambda P, wide: ([g for g, h in zip(P, raw(c, 400)[0], strict=True) if not black.round_(h)], wide))(*raw(c, w))
SMALL |= {'isuper.line': undotted('ⁱ'), 'isub.line': undotted('ᵢ')}
SMALL |= {c: sunk(a, SINK) for c, a in SUNK.items()} | {c: sunk(a, UP) for c, a in DOWN.items()} | {'slash.frac': slashed, 'dot.cat': dotted('l', (64, 64, 64, 96, 80, 80, 152), 0, 304), 'dot.cat.cap': dotted('L', (24,) * 7, 44, 355), '∀': flipped('A', True), '∃': flipped('E', False), '∂': flipped('6', False), '₩': struck('W', (355,)), '₦': struck('N', (272, 438)), '₵': struck('C', upright=(0,)), '₡': struck('C', upright=(-70, 70), lean=120), '₲': struck('G', upright=(0,))}
def low(c):
    def draw(w):
        far, C = sign(c, w)[1], letter_(',', w)[0]; a, b = signs.size(C); step = letter_('”', w)[1] - letter_('’', w)[1]; x = (far - (b - a) - step * (c == '„')) / 2 - a; return sum((moved(C, x + step * i) for i in range(1 + (c == '„'))), []), far
    return draw
SMALL |= {c: low(c) for c in '‚„'}
SPLIT = {c: ('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(v[0])], ''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(d)] for d in v[2:])) for c, v in PARTED.items()}
SMALL |= {c: parted(*v) for c, v in SPLIT.items()}
PIECES = {c: [a] for c, a in (SUNK | DOWN).items()} | {c: [a, 'slash.frac', *b] for c, (a, b) in SPLIT.items()}
EXTRA = [*DOWN, 'slash.frac', 'dot.cat', 'dot.cat.cap', 'f.roof', 't.floor', 'zero.zero', 'i.dot', 'iogonek.line', 'ij.line', 'isuper.line', 'isub.line', marks.LINE, *marks.LOW, *ringed.EXTRA, *floats.CASED]
SAME['i.dot'] = 'i'
PIECES |= ringed.PIECES | marks.composed()

def thinner(P, d):
    out = []; far = lambda e: hypot(e[-1][0] - e[0][0], e[-1][1] - e[0][1]); u = lambda a, b: ((b[0] - a[0]) / (hypot(b[0] - a[0], b[1] - a[1]) or 1), (b[1] - a[1]) / (hypot(b[0] - a[0], b[1] - a[1]) or 1))
    for whole in P:
        empty = [len(e) == 2 and far(e) <= .01 for e in whole]; g = [e for e, z in zip(whole, empty) if not z]; n = len(g); at, made, full, i = [], [], [], 0
        for e, f in zip(g[-1:] + g, g):
            p, q = u(e[-2], e[-1]), u(f[0], f[1]); a, b = (p[1], -p[0]), (q[1], -q[0]); k = max(.35, 1 + a[0] * b[0] + a[1] * b[1]); x, y = f[0]; at.append((x + d * (a[0] + b[0]) / k, y + d * (a[1] + b[1]) / k))
        for j, e in enumerate(g):
            p, q = at[j], at[(j + 1) % n]
            if len(e) == 2: made.append([p, q]); continue
            k = hypot(q[0] - p[0], q[1] - p[1]) / (far(e) or 1); made.append([p, (p[0] + (e[1][0] - e[0][0]) * k, p[1] + (e[1][1] - e[0][1]) * k), (q[0] + (e[2][0] - e[3][0]) * k, q[1] + (e[2][1] - e[3][1]) * k), q])
        for z in empty:
            if z: full.append([at[i % n], at[i % n]])
            else: full.append(made[i]); i += 1
        out.append(full)
    return out
def trimmed(P, d):
    box = lambda P: [f(q[i] for g in P for e in g for q in e) for f in (min, max) for i in (0, 1)]; Q = thinner(P, d); (a, b, l, r), (p, q, s, t) = box(P), box(Q)
    return [[[(a + (x - p) * (l - a) / (s - p), b + (y - q) * (r - b) / (t - q)) for x, y in e] for e in g] for g in Q]
def parted_bars(P, home):
    bars = [i for i, g in enumerate(home) if all(len(e) == 2 for e in g)]; ys = lambda i: [q[1] for e in home[i] for q in e]; mid = sum(sum(ys(i)) / len(ys(i)) for i in bars) / len(bars); inner = lambda y: abs(y - mid) < min(max(ys(i)) - min(ys(i)) for i in bars) / 2
    return [[[(x, v if i in bars and inner(v) else y) for (x, y), (_, v) in zip(e, f)] for e, f in zip(g, h)] for i, (g, h) in enumerate(zip(P, home))]
def touched(c, P, w):
    home = P
    if c in '≤≥™' and w < 300: n = 1 if c != '™' else 2; k = (300 - w) / 200; P = trimmed(P[:n], 10.5 * k) + P[n:] if n == 1 else P[:n] + trimmed(P[n:], 11 * k)
    if c in THINNER and w < 300: P = thinner(P, THINNER[c] * (300 - w) / 200)
    if c in '@€$': P = strong(P, c, w)
    if c == '™': P = strong(P[:2], c, w) + strong(P[2:], c, w)
    if c == '€' and w > 600: P = parted_bars(P, home)
    if c in '≤≥': P = pointed(P)
    if c in '≤≥' and w in (880, 900): ys = [e[0][1] for e in P[0]]; far = max(e[0][0] for e in P[0]) if c == '≤' else min(e[0][0] for e in P[0]); ends = sorted(e[0][1] for e in P[0] if abs(e[0][0] - far) < .1); bar = 4 + ends[1] - ends[0]; P = moved(P[:1], 0, bar + 34 - min(ys)) + [[[(x, bar if y > 9 else y) for x, y in e] for e in P[1]]]
    if c == '£': P = [[[(x, 10 if abs(y - 40) < 1 and not i else y) for x, y in e] for e in g] for i, g in enumerate(P)]
    if c == '1' and w < 300: g = P[3]; k = 1 - .62 * (300 - w) / 200; x, y = max(q[0] for e in g for q in e), min(q[1] for e in g for q in e); P = P[:3] + [[[(x + (a - x) * k, y + (b - y) * k) for a, b in e] for e in g]] + P[4:]
    return P
LOOSE_ = -290
def loose(m, w):
    if m == '\u0328': return hook(w, LOOSE_), 0
    if m in ('\u0331', 'dong.bar'): P = crown('\u0304', w) if m == '\u0331' else crowned('\u0304', w, ''); up = [y for g in P for e in g for _, y in e]; return moved(P, LOOSE_ - 300, 530 - min(up) - max(up)), 0
    return moved(crown(m, w), LOOSE_ - 300), 0
def spots(c, w):
    c = SAME.get(c, c)
    P, _ = letter_(c, w); high = c.isupper() or c in 'bdfhklt'; top = (737 if c in 'bdfhklt' else 710) if high else 530; mid = lambda lo, hi: sum(signs.rows(P, lo, hi)) / 2; z = lambda x, y: x + (y - x) * max(-.2, min(1, (w - 400) / 500)); room = ROOM.get(w, ROOM[400])[c.isupper()]
    if c == '◌': m = mid(200, 500); return (m, 672), (m, 40), (m, 40)
    x = mid(100, 300) if c in 'iıbhk' else mid(200, 400) if c in 'jȷ' else mid(top - 130, top + 12) - (z(6, 4) if c == 'a' else 0)
    return (x - room, top), (mid(-20, 60) - room, 0), ((signs.rows(P, -20, 60)[1] - seat(w) if c in 'AEaui' else mid(-20, 60) + z(3, 12)) - room, 0)
def placed(c, w):
    if w == 800: return tuple(tuple((p + q) / 2 for p, q in zip(*pair)) for pair in zip(placed(c, 700), placed(c, 880)))
    top, low, tail = spots(c, w)
    if not italic.ON: return top, low, tail
    k = slim(c, w); return tuple((x * k, y) for x, y in (top, low, tail))
def pens(c, w):
    if w == 1000 or w == 900 and c in '2457': return 0, 0
    s = Pen(before(w)); return (s.z('84/194') + (2 if c.isupper() else 0)) , s.z('76/134')
def slim(c, w): return italic.WIDTH if narrow(c) and w < 1000 else 1
def narrow(c): return c.islower() and len(c) == 1 or c in ('f.roof', 't.floor', 'i.dot', 'iogonek.line')
@cache
def seams(c, on, text=None):
    if c in '¥123': return black.seats(c, raw(c, 400)[0])
    P, start, out = raw(c, 400)[0], 0, []; text = str(DIGITS.index(c[:-5])) if c.endswith('.dnom') else ''.join(d for d in normalize('NFKD', c) if d in '0123456789⁄') if len(c) == 1 else ''
    if not any(d in text for d in '123'): return out
    for d in text: n = 1 if d == '⁄' else len(sign(d, 400)[0]); out += [(start + i, e, slim) for i, e, slim in black.seats(d, P[start:start + n])]; start += n
    return out
def dots(c): return spotted(c, italic.ON, now.text)[0]
def homes(c): return spotted(c, italic.ON, now.text)[1]
@cache
def spotted(c, on, text):
    P = raw(c, 400)[0] if black.dotted(c) else []
    back = len(P) if normalize('NFD', c)[0] in 'Mм' else 0
    return [i - back for i, g in enumerate(P) if black.round_(g)], P
def dots_in(c, P): return [i % len(P) for i in dots(c)]
def eight(c, P):
    at = dots(c) and dots_in(c, P); home = dict(zip(at, dots(c))); return [black.eighth(g, homes(c)[home[i]]) if i in home else g for i, g in enumerate(P)] if at else P
BARE = {'i': 'ı', 'j': 'ȷ', 'і': 'ı', 'ј': 'ȷ', 'į': 'iogonek.line', 'ĳ': 'ij.line', 'ⁱ': 'isuper.line', 'ᵢ': 'isub.line', 'ị': marks.LINE}
OVER = 8
@cache
def tops(w, text, on): return *(max(y for g in lettered(c, w)[0] for e in g for _, y in e) for c in 'uo'), signs.rows(lettered('l', w)[0], 300, 400)
def stood(P, w, t=False, above=0, arm=False):
    flat, high, (a, b) = tops(w, now.text, italic.ON); near = lambda y: flat - 6 < y < flat + 1.2; level = [(e[0][1], abs(e[1][0] - e[0][0])) for g in P for e in g if len(e) == 2 and abs(e[0][1] - e[1][1]) < .01]
    flats = {y for y, _ in level if near(y)}; tops_ = (lambda y: y > above) if above else lambda y: any(abs(y - v) < .6 for v in flats)
    d = high - OVER - max((y for y, _ in level if near(y)), default=flat); rise = (1 - RISE) * d if t else 0
    under = {y for y, long in level if flat - (b - a) * 1.2 < y < flat - (b - a) * .4 and long > 8} if arm or any(tops_(y) and long > (b - a) * 1.25 for y, long in level) else (); lean = STEP if italic.ON else 0
    return [[[(x + d * lean, y + d) if tops_(y) or any(abs(y - u) < .6 for u in under) else (x, y + rise * (y > flat + 60)) for x, y in e] for e in g] for g in P]
def twin(c): return SAME[c] if c in SAME and SAME[c] in floats.ALL else c
def letter(c, w):
    c = twin(c)
    if c == '|': P, wide = lettered(c, w); (lo, hi), (a, b) = ((min(v), max(v)) for v in ([y for g in Q for e in g for _, y in e] for Q in (P, lettered('[', w)[0]))); lean = STEP if italic.ON else 0; up = lambda y: a + (y - lo) * (b - a) / (hi - lo); return [[[(x + (up(y) - y) * lean, up(y)) for x, y in e] for e in g] for g in P], wide
    if c in floats.ROUND + floats.ARROWS + floats.AT: P, wide = lettered(c, w); ys = [y for g in P for e in g for _, y in e]; return moved(P, 0, (side_of(w) - min(ys) - max(ys)) / 2), wide
    if c in floats.CASED: P, wide = letter(floats.CASED[c], w); return moved(P, 0, floats.LIFT - side_of(w) / 2), wide
    P, wide = lettered(c, w); own = SAME.get(c, c)
    return (stood(P, w, own in {'t', 'ţ', 'ț', 'ŧ', 't.floor'}, {'z': 265, 'м': 20, 'и': 265}.get(own, 0), root_(c) == 'r'), wide) if w < 880 and c not in 'ªº' and SAME.get(c, c).islower() and (len(c) == 1 or narrow(c)) else (P, wide)
def armed(P):
    out_, in_ = (min(x for e in g for x, _ in e) for g in P[:2]); mid = next(e[0][1] for e in P[0] if abs(e[0][0] - out_) < .5); foot = min(y for e in P[2] for _, y in e)
    near = lambda q: ((out_ if q[0] < (out_ + in_) / 2 else in_), mid) if abs(q[1] - foot) < .5 else q; g = [[near(q) for q in e] for e in P[2]]
    P = [*P[:2], [[e[0], (e[0][0], e[1][1]) if e[0][1] == mid else e[1], (e[3][0], e[2][1]) if e[3][1] == mid else e[2], e[3]] if len(e) == 4 else e for e in g]]
    return P
def lettered(c, w): P, wide = even_(c, w); return (armed(P) if SAME.get(c, c) == 'б' and not italic.ON else P), wide
PAST = {'Ω': lambda y: y < .4, 'ζ': lambda y: y > 701}
def kept_in(g, past):
    g = [list(e) for e in g]
    for i, e in enumerate(g):
        if len(e) == 4 and past(e[0][1]) and not past(e[3][1]):
            lo, hi = 0, 1; mix = lambda p, q, u: (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            for _ in range(40):
                u = (lo + hi) / 2; a, b, c = mix(e[0], e[1], u), mix(e[1], e[2], u), mix(e[2], e[3], u); d, f = mix(a, b, u), mix(b, c, u); at = mix(d, f, u); lo, hi = (u, hi) if past(at[1]) else (lo, u)
            g[i] = [at, f, c, e[3]]; g[i - 1] = [mix(g[i - 2][0], at, .5), at]; g[i - 2] = [g[i - 2][0], g[i - 1][0]]
    return g
def even_(c, w):
    P, wide = grown(c, w); b = SAME.get(c, c)
    if w != 100 or not (b.isalnum() and len(b) == 1 or narrow(b)) or made(b) or b in ringed.ALL: return P, wide
    P = stroke.evened(P, lambda u: 22, 60, .7, 2.1, True); return ([kept_in(g, PAST[b]) for g in P] if italic.ON and b in PAST else P), wide
def leant(g):
    def on(p, q): dx, dy = q[0] - p[0], q[1] - p[1]; return (p[0] + dy * STEP, q[1]) if abs(dx) < .3 * abs(dy) else q
    return [[e[0], on(e[0], e[1]), on(e[3], e[2]), e[3]] if len(e) == 4 else e for e in g]
def grown(c, w):
    c = SAME.get(c, c)
    if made(c): return wed(c, w, lettered)
    if at := seams(c, italic.ON, now.text): P, wide = bent(c, w); at = [(n, i + sum(m == n and (j < i or j == i and a) for m, j, a in (corners(c) if italic.ON and italic.leans(c) else ())), slim) for n, i, slim in at]; return black.sewn(P, at, STEP if italic.ON and italic.leans(c) else 0), wide
    if w != 800: P, wide = bent(c, w); return eight(c, P), wide
    (P, wide) = halfway(c); at = dots(c) and dots_in(c, P); P, A, B = list(P), lettered(c, 700)[0], lettered(c, 900)[0]
    for i in at:
        shift = 0 if not c.isalpha() else sum(signs.size([P[i]])) / 2 - (sum(signs.size([A[i]])) + sum(signs.size([B[i]]))) / 4; P[i] = leant(moved(black.mixed(([A[i]], 0), ([B[i]], 0))[0], shift)[0]) if italic.ON else moved(black.mixed(([A[i]], 0), ([B[i]], 0))[0], shift)[0]
    if not at and c not in black.WIDE: return P, wide
    l, r = signs.rows(halfway('l')[0], 300, 400); return blocked(c, P, wide, at, r - l)
def blocked(c, P, wide, at, V):
    alone = c in black.WIDE; out = list(P); rings = range(len(P)) if alone else at; less = 0; columns = []
    for i in sorted(rings, key=lambda i: sum(signs.size([P[i]]))):
        g = P[i]; ys = [q for e in g for _, q in e]; low, top = min(ys), max(ys); y = (low + top) / 2; edge = lambda t: across(g, low + (top - low) * t); (a, b), (l0, r0), (l1, r1) = edge(.5), edge(.25), edge(.75)
        if b - a <= V + .01: continue
        lean = (l1 + r1 - l0 - r0) / (top - low); x = (a + b) / 2; k = V / (b - a); less = b - a - V; n = 0
        if alone:
            if not columns or x - columns[-1] > V * .7: columns.append(x)
            n = next(m for m, q in enumerate(columns) if abs(x - q) <= V * .7)
        out[i] = [[(x + (q - y) * lean + (p - x - (q - y) * lean) * k - (n + .5) * less * alone, q) for p, q in e] for e in g]
    return out, wide - less * len(columns) * alone
def across(g, y):
    xs = []
    for e in g:
        line = [e[0], e[-1]] if len(e) == 2 else [tuple(sum(w * p[i] for w, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), e)) for i in (0, 1)) for t in (j / 64 for j in range(65))]
        for (a, b), (c, d) in zip(line, line[1:]):
            if min(b, d) <= y <= max(b, d) and b != d: xs.append(a + (c - a) * (y - b) / (d - b))
    return min(xs), max(xs)
def halfway(c):
    if black.dotted(c) and not c.isalpha() or c in black.WIDE: return black.mixed(bent(c, 700), bent(c, 900))
    P, wide = black.mixed(bent(c, 700), bent(c, 880)); Q = bent(c, 900)[0]; A = bent(c, 700)[0]
    if root_(c) in 'frt': lean = STEP if italic.ON else 0; P = [[[(p[0] + ((a[1] + q[1]) / 2 - p[1]) * lean, (a[1] + q[1]) / 2) for p, a, q in zip(*es)] for es in zip(*gs)] for gs in zip(P, A, Q)]
    if root_(c) in 'Mм': P = [abreast(P[0]), *P[1:]]
    if c == '™': P = [*P[:-1], abreast(P[-1])]
    return P, wide
def abreast(g):
    p = [e[0] for e in g]
    def meet(o, u, q, v): (a, b), (c, d) = ((y[0] - x[0], y[1] - x[1]) for x, y in (u, v)); t = ((q[0] - o[0]) * d - (q[1] - o[1]) * c) / (a * d - b * c); return o[0] + a * t, o[1] + b * t
    p[11], p[8] = meet(p[10], (p[2], p[3]), p[12], (p[0], p[1])), meet(p[9], (p[4], p[3]), p[7], (p[6], p[5])); return ringed_(*p)
def root_(c): return normalize('NFD', SAME.get(c, c))[0]
def flush(P):
    (a, y), (b, _) = P[0][5][1], P[1][0][0]; d = max(0, b + 1.5 - a); g = [list(e) for e in P[0]]
    if d: g[5][1] = g[6][0] = a + d, y; g[6][1] = g[6][1][0] + d, g[6][1][1]
    return [g, *P[1:]]
def under(P): bar, leg = P; at = bar[2][1][0], leg[0][0][1]; return [bar, [[at, *leg[0][1:]], *leg[1:-1], [leg[-1][0], at]]]
def tilted(P, V, B, k):
    spot = lambda p: complex(p[0] * k + (p[1] - FLOOR) * STEP, p[1]); out = []
    for g, h in zip(P, leaned(P, V, B, wide=k), strict=True):
        ring = []
        for e, f in zip(g, h, strict=True):
            if len(e) == 4 and hypot(e[3][0] - e[0][0], e[3][1] - e[0][1]) > 1 and circle(g) is None:
                a, b, c, d = map(spot, e); p, q = complex(*f[0]), complex(*f[3]); u, v = b - a, d - c; m = (u.conjugate() * v).imag; near = abs(q - p) / abs(d - a); parts = lambda z: ((z.conjugate() * v).imag / m, (u.conjugate() * z).imag / m)
                if abs(u) > .01 and abs(v) > .01 and abs(m) > .1 * abs(u) * abs(v):
                    s, t = [n / o if o > .3 and near * .8 < n / o < near * 1.25 else near for n, o in zip(parts(q - p), parts(d - a))]
                else: s = t = near
                b, c = p + u * s, q - v * t; f = [f[0], (b.real, b.imag), (c.real, c.imag), f[3]]
            ring.append(f)
        out.append(ring)
    return out
def joined(P, c, w, k):
    (A, _, G), (a, h, g) = (tilted(figure(c, w, True)[0], *pens(c, w), k), P); p = G[0][0]
    return [[[p, *a[0][1:]], *a[1:3], [a[3][0], *A[3][1:3], p]], h, [[p, G[0][1]], [G[0][1], G[1][1], *g[1][2:]], *g[2:7], [g[7][0], p]]]
def bare(c, w, P, k): P = black.kept(joined(tilted(P, *pens(c, w), k), c, w, k) if c in '69' and w > 410 else tilted(P, *pens(c, w), k), P); P = flush(P) if c == '5' and w < 900 else under(P) if c == '7' and w < 900 else P; return black.drawn(P, 8) if c in 'æœ' and w == 900 else P
@cache
def corners(c):
    if c in floats.CASED: return corners(floats.CASED[c])
    was, out = now.text, set()
    for text in (0, 1): sized(text); out |= tucks_(c)
    sized(was); return out
def tucks_(c): return set() if c == '7' or made(c) else {k for w in (100, 300, 400, 700, 880, 900) if any(pens(c, w)) for P in [upright(c, w)[0]] for k, *_ in black.tucks(bare(c, w, P, slim(c, w)), P)}
def bent(c, w):
    if c in floats.CASED: return letter(c, w)
    if w == 800: return halfway(SAME.get(c, c))
    c = SAME.get(c, c)
    if made(c): return wed(c, w, bent)
    P, wide = upright(c, w); k = slim(c, w)
    return (black.tucked(bare(c, w, P, k), P, corners(c), not any(pens(c, w))), wide * k) if italic.ON and italic.leans(c) else ((moved(P, 65), wide) if w < 1000 else (moved(P, 88), wide + 48)) if italic.ON and c in '‘“' else (P, wide)
def pole(w): a, b = signs.rows(plain('l', w)[0], 300, 400); return b - a
def stalked(P, w):
    l, r = signs.size(P[:1]); a, b = signs.size(P[1:2]); ys = [[y for e in g for _, y in e] for g in P[:2]]; low, top, m = min(ys[0]), max(ys[0]), (l + r) / 2; H = top - low; k = tan(radians(LEAN)); wide = (a - l if w <= 700 else ((a - l) * (min(ys[1]) - low)) ** .5) / cos(radians(LEAN)); ax = lambda y: m + (low + H / 2 - y) * k; n = min(1, max(0, (w - inked(400)) / (inked(700) - inked(400)))); u, v = low + (.333 + .044 * n) * H, low - (.035 + .02 * n) * H
    p = [(ax(v) - wide / 2, v), (ax(u) - wide / 2, u), (ax(u) + wide / 2, u), (ax(v) + wide / 2, v)]; return P[:2] + black.aligned([[[x, y] for x, y in zip(p, p[1:] + p[:1])]], P[2:])
def middled(P, w):
    V = (lambda v: v[1] - v[0])(signs.size(P[:1])); l = signs.size(P[2:3])[0]; r = max(e[0][0] for e in P[1] if abs(e[0][1]) < 1); d = (V - r + l) / 2
    return [P[0], *[[[(x + (d if abs(x - r) < .6 else -d if abs(x - l) < .6 else 0) * (y < 500), y) for x, y in e] for e in g] for g in P[1:3]], *P[3:]] if w <= 700 and abs(d) < 12 else P
def upright(c, w): P, wide = standing(c, w); b = normalize('NFD', c)[0]; P = middled(P, w) if b == 'm' else P; return (swing.cut(P, w) if b == 'a' and c != 'æ' else braced(P) if c in ('z', 'Z') else posted(P) + P[3:] if b in 'Mм' else P), wide
def posted(P):
    (l, a), (b, r) = (signs.size([g]) for g in P[:2]); V = [e[0] for e in P[2]]; at = lambda x, p, q: p[1] + (x - p[0]) * (q[1] - p[1]) / (q[0] - p[0])
    low = min(y for e in P[0] for _, y in e); return [ringed_((l, low), *V[1:6], (r, low), (b, low), (b, at(b, V[6], V[7])), V[7], V[8], (a, at(a, V[8], V[0])), (a, low))]
@cache
def period(w, text): g = raw('.', w)[0][0]; ys = [y for e in g for _, y in e]; return max(ys) - min(ys), min(ys)
def spotless(c, P, w):
    size, low = period(w, now.text)[0], 0; out = list(P)
    for i in dots_in(c, P) if dots(c) and c not in 'ᵢⁱ' and not c.startswith('dot.cat') else ():
        xs, ys = zip(*[q for e in P[i] for q in e]); l, r, b, t = min(xs), max(xs), min(ys), max(ys); y = low if b < 40 and c != '÷' else t - size if c in '¡¿' else max(b, (b + t - size) / 2) if normalize('NFD', c)[-1] in '\u0307\u0308\u0301\u0300\u0304\u030c' or c in '¨˙' else (b + t - size) / 2
        out[i] = [[((l + r - size) / 2 + (p - l) * size / (r - l), y + (q - b) * size / (t - b)) for p, q in e] for e in P[i]]
    return out
def standing(c, w):
    P, wide = raw(c, w)
    if not black.heavy(w): P = spotless(c, P, w)
    if c == 'Q': P = stalked(P, w)
    if c == 'B' and w > 700:
        low = max(y for e in P[1] for _, y in e); waist = [x for e in P[0] for x, y in e if abs(y - low) < 1]
        P = [[[(x, y - 24 if waist and abs(y - low) < 1 and x < min(waist) + 1 else y) for x, y in e] for e in P[0]], *P[1:]]
    if not black.heavy(w) or len(c) == 1 and ord(c) in LOOSE and not dots(c): return P, wide
    if c in 'γүұ': P = [[[(x, black.LOW[w] if abs(y - 530) < .01 else y) for x, y in e] for e in g] for g in P]
    if w == 900 and normalize('NFD', c)[0] in 'yуУ': g = P[1]; (x, y), (u, v) = g[1]; q = u + (x - u) * 4 / (y - v), v + 4; P = [P[0], [g[0], [g[1][0], q], [q, g[2][1]], *g[3:]], *P[2:]]
    if c == 'Ŋ' and w == 1000: P = P[:3] + [[[(x, 0 if -60 < y < 5 else y) for x, y in e] for e in g] for g in P[3:]]
    if c in 'Ыы': a, b = signs.size(P[:-1])[1], signs.size(P[-1:])[0]; d = a + {900: 80, 1000: 32}[w] - b; P, wide = P[:-1] + moved(P[-1:], d), wide + d
    if dots(c) or c in black.WIDE: P, wide = black.block(c, w, P, wide, dots(c) and dots_in(c, P), pole(w))
    if c == '″': d = max(abs(e[0][0] - e[1][0]) for e in P[0] if abs(e[0][1] - e[1][1]) < .01) + black.STEP[w]; l = min(range(2), key=lambda i: signs.size([P[i]])[0]); far = signs.size([P[1 - l]])[0]; P = [P[l] if i == l else moved([P[1 - l]], signs.size([P[l]])[0] + d - far)[0] for i in range(2)]; wide += signs.size([P[1 - l]])[0] - far
    if w == 1000 and P and c not in LEFT_ and c not in floats.SQUARE and not c.startswith('dot.cat') and not (len(c) == 1 and ord(c) in LOOSE) and not c.isdigit(): l, r = signs.size(P); P, wide = moved(P, 16 - l), r - l + 32
    return level(c, P, w) if c in signs.MATH else (P, wide)
def level(c, P, w): wide = floating('+', w)[1]; return moved(P, (wide - sum(signs.size(P))) / 2), wide
LEFT_ = '—_'
def footed(P):
    flag = min(x for g in P for e in g for x, y in e if y > 300)
    return [[[(max(x, flag) if y < 300 else x, y) for x, y in e] for e in g] for g in P]
def side_of(w): return max(y for g in letter('x', w)[0] for e in g for _, y in e)
def bar_of(P): return min(max(v) - min(v) for v in ([y for e in g for _, y in e] for g in P))
def floating(c, w):
    side, t = side_of(w), floats.THICK[0] or bar_of(letter('H', w)[0])
    own = (wed('~', w, lettered) if c in '~≈' else letter_(c, w))[0] if c in '÷~≈' else None; wide = letter('0', w)[1] - floats.closer(w)
    return floats.square(c, side, t, wide, own), wide
def raw(c, w):
    c = SAME.get(c, c)
    if c in floats.SQUARE: return floating(c, w)
    P, wide = drawn_raw(c, w)
    if c == 'Я' and 300 <= w <= 700: R, far = drawn_raw('R', w); leg = sorted(e[0] for e in R[-1]); a, z = ([q for q in leg if (q[1] > 9) == up] for up in (False, True)); P = P[:-1] + [[[(far - (z if y > 9 else a)[far - x > sum(q[0] for q in (z if y > 9 else a)) / 2][0], (z if y > 9 else a)[0][1]) for x, y in e] for e in P[-1]]]
    if c == 'δ': r = max(x for e in P[0] for x, _ in e); P = [*P[:2], *[[[(r if abs(x - r) < 6 else x, y) for x, y in e] for e in g] for g in P[2:]]]
    if c == 'ϗ' and w > 700:
        (ax, ay), (bx, by) = P[1][3][0], P[1][2][0]; (x, y), (u, v) = P[2][0][0], P[2][3][0]; k, m = (by - ay) / (bx - ax), (v - y) / (u - x); at = (ay - y + m * x - k * ax) / (m - k); q = at, ay + k * (at - ax) + 1; P = [*P[:2], [[q, P[2][0][1]], P[2][1], P[2][2], [P[2][3][0], q]]]
    if c in '€₴' and w <= 700: ys = [y for g in P for e in g for _, y in e]; b, t = min(ys), max(ys); P = [[[(x, -16 + (y - b) * 742 / (t - b)) for x, y in e] for e in g] for g in P]
    if c == 'ß' and w <= 700: d = -16 - min(y for g in P[1:] for e in g for _, y in e); P = P[:1] + [[[(x, y + d if y < 170 else y) for x, y in e] for e in g] for g in P[1:]]
    return (floats.settled(c, P, side_of(w), floats.THICK[0] or bar_of(letter('H', w)[0])), wide) if c in floats.ALL else (P, wide)
def drawn_raw(c, w):
    if len(c) == 1 and ord(c) in LOOSE or c == 'dong.bar': return loose(c, w)
    if c in LONE: P = loose(LONE[c], w)[0]; l, r = signs.size(P); side = Pen(max(w, 300)).z('44/34'); return moved(P, side - l), r - l + 2 * side
    if c in SMALL: P, wide = SMALL[c](w)
    else: P, wide = letter_(c, w); P = touched(c, P, w)
    if c == '1': P = footed(P)
    if c in LIFTED: P = moved(P, 0, LIFTED[c])
    if c in signs.MATH and w < 900: return level(c, P, w)
    room = 0 if not c.isalnum() or c.isdigit() else ROOM.get(w, ROOM[400])[c.isupper()]; return moved(P, -room), wide - 2 * room
FIGURES = 634, 785
AIR, LOOSER, LEANING = 4.5, 4, 4
def aired_by(c, w): return 0 if c in FIGURE_WIDE or w > inked(700) else AIR * (w == inked(700)) + (0 if now.text else LOOSER) + LEANING * italic.ON
FIGURE_WIDE = {*'0123456789‒∂', 'zero.zero'}
BREADTH, BROAD = 40, {*'023456789', 'zero.zero'}
NEAREST = 28
def breathed(P, by):
    def wider(g): l, r = signs.size([g]); m, k = (l + r) / 2, 1 + 2 * by / (r - l); return [[(m + (x - m) * k, y) for x, y in e] for e in g]
    return [wider(g) for g in P]
def assembled(c, P, w, more, air, still):
    out, start = [], 0
    for piece in PIECES[c]:
        own = letter(piece, w + more)[0]; (x, y), (u, v) = P[start][0][0], own[0][0][0]; out += moved(shaped(piece, w, more, air, still)[0], x - u - heavier(piece, own, w + more)[1] / 2, y - v); start += len(own)
    return out
def dotted_bold(c, P):
    if floats.CASED.get(c, c) != '÷': return P
    m = (min(y for g in P for e in g for _, y in e) + max(y for g in P for e in g for _, y in e)) / 2; out = P[:1]
    for g in P[1:]: l, r, b, t = floats.size([g]); k = DOT / (t - b); y0 = t if t > m + 30 and b > m else b; out += floats.mapped([g], lambda x: (l + r) / 2 + (x - (l + r) / 2) * k, lambda y: y0 + (y - y0) * k)
    return out
CARRIED = {'\u0307': 'ċ', '\u0308': 'ö', '\u0323': 'ḍ'}
def marked_bold(m, P, w, more, air, still):
    if m not in CARRIED: return P
    c = CARRIED[m]; k = shaped(c, w, more, air, still)[0][len(shaped(normalize('NFD', c)[0], w, more, air, still)[0]):]; return moved(k, (sum(signs.size(P)) - sum(signs.size(k))) / 2)
RELEASED = [False]
def shaped(c, w, more=0, air=0, still=False):
    c = twin(c)
    if len(c) == 1 and marks.new(SAME.get(c, ' ')): c = SAME[c]
    base = c if c in LONG else floats.CASED.get(c, c)
    if not RELEASED[0] and anew.anew(base):
        x = side_of(w); own = lambda a: shaped(a, w, more, air, still)[0]; lift = floats.LIFT - x / 2 if c != base else 0
        if base in BOXES:
            met = sorted(a[0] + (b[0] - a[0]) * (100 - a[1]) / (b[1] - a[1]) for g in own('H') for e in g for a, b in [(e[0], e[-1])] if (a[1] - 100) * (b[1] - 100) < 0)
            return moved(anew.drawn(base, w, x, stem=met[1] - met[0]), anew.LEFT + air), anew.LEFT + anew.BOX + anew.RIGHT + 2 * air
        if base in '•◦': return moved(anew.drawn(base, w, x), anew.AIR + air), anew.DOT + 2 * (anew.AIR + air)
        Q = anew.drawn(base, w + more, x, barred(own('e')) if arrowed(base) else 0)
        if base in SLANTS:
            P, wide = shaped('→', w, more, air, still); l, r, *_ = floats.size(P); a, b, *_ = floats.size(Q); return moved(Q, l - a, lift), wide - (r - l) + b - a
        RELEASED[0] = True
        try: P, wide = shaped({**SHORT, **LONG}.get(base, base), w, more, air, still)
        finally: RELEASED[0] = False
        l, r, *_ = floats.size(P); a, b, *_ = floats.size(Q); room = max(0, b - a + 40 - wide) if base in anew.WIDER else 0; return moved(Q, (l + r - a - b + room) / 2, lift), wide + room
    if w == inked(700) and not more and (own := approved.whole(SAME.get(c, c), now.text, italic.ON) or approved.whole(c, now.text, italic.ON)): return moved(own[0], air), own[1] + 2 * air
    if floated(c) and not floats.THICK[0]:
        floats.THICK[0] = bar_of(shaped('H', w, more, air, still)[0])
        try:
            if (base := floats.CASED.get(c, c)) in floats.SQUARE:
                P, wide = letter(c, w + more); P = dotted_bold(c, P) if w == inked(700) else P; cell = shaped('0', w, more, air, still)[1] - floats.closer(w); return moved(P, (cell - wide) / 2), cell
            return shaped(c, w, more, air, still)
        finally: floats.THICK[0] = None
    if len(c) == 1 and (wide := SPACES.get(ord(c))): return [], shaped(wide, w, more, air, still)[1] if isinstance(wide, str) else wide
    if c in marks.DRAWN: return marks.loose(c, w + more), 0
    if c in TIED: return wed(c, w, lambda b, v: shaped(b, v, more, air, still))
    P, wide = letter(c, w + more)
    extra = aired_by(c, w)
    if w == inked(700) and c in PIECES: return assembled(c, P, w, more, air, still), wide and wide + 2 * (air + extra)
    if c == '\u0323' and w == 100: (l, r), (b, t) = signs.size(P), marks.tall(P); k = 44 / (t - b); return [[[((l + r) / 2 + (x - (l + r) / 2) * k, (b + t) / 2 + (y - (b + t) / 2) * k) for x, y in e] for e in g] for g in P], 0
    if not wide: return marked_bold(c, P, w, more, air, still) if w == inked(700) and P else P, 0
    if w == inked(700) and P: Q, grown_ = heavier(c, P, w + more); P, wide = moved(Q, grown_ / 2), wide + grown_
    if still and P: flat, wide = letter(c, w); return moved(P, (sum(signs.size(flat)) - sum(signs.size(P))) / 2 + air + extra), wide + 2 * (air + extra)
    if still: wide = letter(c, w)[1]
    if P: air += extra
    return moved(P, air), wide + 2 * air
