from math import atan2, cos, degrees, hypot, pi, sin
from unicodedata import normalize
from . import light, shapes, signs
from .pen import G, Pen
from .rules import EMPTY, OPEN, characters

OWN = set('.,:;…‘’“”\'"&@*?%+=×§−±÷≠‰¿~≈')
STAGES = 100, 300, 400, 700, 900, 1000
AGED = (100, -4), (318, 0), (469, 0), (771, 0), (900, 0), (1000, 0)
FLAT = {'x': 70, 'X': 45, 'Z': 90, 'z': 40, 'k': 40, 'K': 25, 'V': 28, 'v': 28, 'A': 18, 'W': 14, 'w': 20, 'M': 14, 'N': 10, 'y': 18}
CROWD = {'e': -80, 'E': -60, 'S': -60, 's': -40, 'Z': -60, 'z': -30, 'B': -40, 'G': -50, 'a': -30, 'g': -40, 'R': -20}
DOTTED = 'ij.:;!?…•÷¿'
FINE = 20
HOOK = 24, 54, 70, 98, 106, 110
RAISED = 20, 52, 66, 98, 110, 116
THINNER = {**dict.fromkeys('←↑→↓↔↕↖↗↘↙⇤⇥', 8.5), **dict.fromkeys('↝↩↪↰↱↳↴↵△▽', 10), **dict.fromkeys('⇧▷◁', 12), **dict.fromkeys('¨·∶•', 6)}
ROOM = {100: (6, 4), 300: (6, 4), 400: (6, 4), 700: (7, 5), 900: (4, 3), 1000: (5, 3)}

def shared(c): return c in 'ªºℇ' or not c.isalpha() and c not in OWN and len(normalize('NFD', c)) == 1 and c.isprintable() and c != ' '
SHARED = {c for c in map(chr, characters()) if shared(c)}
ACCENTED = [c for c in map(chr, characters()) if len(normalize('NFD', c)) == 2 and c not in SHARED and normalize('NFD', c)[1] in signs.MARKS]

def along(w, *v): return next(v[i] + (v[i + 1] - v[i]) * (w - STAGES[i]) / (STAGES[i + 1] - STAGES[i]) for i in range(5) if w <= STAGES[i + 1])
def moved(P, dx, dy=0): return [[[(x + dx, y + dy) for x, y in e] for e in g] for g in P]
def scaled(g, k):
    xs, ys = zip(*[q for e in g for q in e]); x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [[(x + (a - x) * k, y + (b - y) * k) for a, b in e] for e in g]
def tall(g): ys = [y for e in g for _, y in e]; return max(ys) - min(ys)

def aged(w):
    if w in STAGES: return AGED[STAGES.index(w)]
    return next((p + (q - p) * (w - a) / (b - a), 0) for a, b, (p, _), (q, _) in zip(STAGES, STAGES[1:], AGED, AGED[1:]) if a < w < b)
def sign(c, w): old, ink = aged(w); return signs.shaped(c, old, ink) if ink else signs.letter(c, old)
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

def even(w): return 1 if w < 400 else .8 - .2 * max(0, 1 - abs(w - 700) / (300 if w < 700 else 200))
def drawn(c, w, joint=None): s = Pen(w, even(w) if joint is None or w < 400 else joint); f, wide = G[c]; f(s, c); return s.P, Pen(max(w, 300)).z(wide)
def opened(c, w):
    x, y, k = OPEN[w]; (A, _), (B, wide) = drawn(c, x + FLAT.get(c, 0), .8), drawn(c, y + CROWD.get(c, 0), .8)
    if c in 'kKMN': stems = 1 if c in 'kK' else 2; A = drawn(c, x, .8)[0][:stems] + A[stems:]
    P = [[[(p[0], q[1]) for p, q in zip(e, f, strict=True)] for e, f in zip(g, h, strict=True)] for g, h in zip(A, B, strict=True)]
    (a, b), (l, r) = signs.size(P), signs.size(B); out = []
    for g, h in zip(P, B):
        (lo, hi), (bl, bh) = signs.size([g]), signs.size([h]); dot = c in DOTTED and bh - bl < 300 and len(g) == 4 and all(len(e) == 4 for e in g) and abs((bh - bl) / tall(g) - 1) < .02
        f = (bh - bl) / (hi - lo) if dot else k; m = (lo + hi) / 2; out.append([[(l + (m - a) * k + (x - m) * f, y) for x, y in e] for e in g])
    return out, l + (b - a) * k + wide - r
def figure(c, w):
    P, wide = sign(c, w)
    if w <= 700: return P, wide
    l, r = signs.size(sign('0', w)[0]); room = max(0, 40 - (wide - r + l) / 2); return moved(P, room), wide + 2 * room
def rough(c, w, narrow=False):
    if ord(c) in EMPTY: return [], 250 if w > 700 else Pen(w).z('250/214')
    if c in SHARED: return figure(c, w) if c.isdigit() else sign(c, w)
    if w in OPEN and not narrow: return opened(c, w)
    if w >= 300 or c in light.SELF: return drawn(c, w)
    P, wide = drawn(c, 300); Q = inset(P, FINE * (300 - w) / 200); (a, b), (l, r) = signs.size(P), signs.size(Q)
    if b - a > 260: k = (b - a - .7 * FINE) / (r - l); Q = [[[((a + b) / 2 + (x - (l + r) / 2) * k, y) for x, y in e] for e in g] for g in Q]
    return light.AFTER.get(c, list)(Q), wide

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
def plain(c, w, narrow=False): P, wide = rough(c, w, narrow); return smooth(P) if c in SHARED or w > 700 or c in '~?' else P, wide

def hook(w, x):
    s = Pen(w, even(w)); v, h, r = along(w, *HOOK), along(w, 22, 50, 64, 82, 86, 88), along(w, 46, 46, 48, 52, 54, 56); foot = along(w, -196, -196, -196, -204, -208, -210) + h / 2
    s.flow(v, h, (x, along(w, 9, 22, 26, 26, 26, 26), -108), (x - r, -92, -90), (x - r + along(w, 58, 58, 62, 80, 88, 92), foot, 0), (x + along(w, 46, 50, 54, 70, 78, 82), foot, 0)); return s.P
def hat(k, w, up):
    g = [(184, 592), (283, 718), (317, 718), (416, 592), (388, 592), (300, 703), (212, 592)]; g = g if up else [(600 - x, 1310 - y) for x, y in g]
    x, y = k[0][0][0]; i = min(range(7), key=lambda i: (g[i][0] - x) ** 2 + (g[i][1] - y) ** 2); g = g[i:] + g[:i]; return [[[a, b] for a, b in zip(g, g[1:] + g[:1])]]
def accented(c, w):
    b, m = normalize('NFD', c); P, wide = letter_({'i': 'ı', 'j': 'ȷ'}.get(b, b), w); high = b.isupper() or b in 'hl'; top = (737 if b in 'hl' else 710) if high else 530; z = lambda x, y: x + (y - x) * max(-.2, min(1, (w - 400) / 500)); mid = lambda lo, hi: sum(signs.rows(P, lo, hi)) / 2
    if m == '\u030c' and b in 'dltL':
        k = marked(lone('ľ', 'l'), w); x = signs.rows(P, 500, 720)[1] + z(40, 34) + (z(-20, -24) if b == 't' else 0); return P + moved(k, x - signs.size(k)[0]), wide + (0 if b == 'L' else z(56, 62))
    if m == '\u0327' and b in 'GKLNRgklnr':
        k = marked(lone('ģ', 'g') if b == 'g' else lone('ņ', 'n'), w); x = mid(380, 540) if b == 'g' else mid(-20, 60); return P + moved(k, x - sum(signs.size(k)) / 2 - (20 if b == 'g' else 0)), wide
    if m == '\u0328': return P + hook(w, signs.rows(P, -20, 60)[1] - .56 * along(w, *HOOK) - 4 if b in 'AEaui' else mid(-20, 60) + z(3, 12)), wide
    k = marked(lambda old: signs.mark(m, old), w)
    if m == '\u0327': return P + moved(k, mid(-20, 40) - 300), wide
    if m in '\u030c\u0302' and w < 300: k = hat(k, w, m == '\u0302')
    x = mid(100, 300) if b == 'i' else mid(200, 400) if b == 'j' else mid(top - 130, top + 12) - (z(6, 4) if b == 'a' else 0)
    return P + moved(k, x - 300, signs.RISE + (27 if b in 'hl' else 0) if high else 0), wide
def letter_(c, w):
    if c in ACCENTED: return accented(c, w)
    P, wide = plain(c, w)
    if c not in 'æœ': return P, wide
    E, room = plain('e', w); dx = signs.size([P[-1]])[1] - signs.size(E)[0]; return P + moved(E, dx), dx + room

STEMS = {}
def stem(w):
    if w not in STEMS: a, b = signs.rows(plain('l', w, True)[0], 300, 400); STEMS[w] = b - a
    return STEMS[w]
def weight_of(t):
    lo, hi = 100, 900
    for _ in range(9): m = (lo + hi) / 2; lo, hi = (m, hi) if stem(m) < t else (lo, m)
    return round((lo + hi) / 2)
def small(c, k, t, x=0, y=0): P = sign(c, weight_of(t / k))[0] if c.isdigit() else plain(c, weight_of(t / k), True)[0]; a = signs.size(P)[0]; return [[[(x + (p - a) * k, y + q * k) for p, q in e] for e in g] for g in P]
def disc(x, y, r, hole=False):
    g = [[(x + r * a, y + r * b), (x + r * (a - .5523 * b), y + r * (b + .5523 * a)), (x + r * (.5523 * a - b), y + r * (.5523 * b + a)), (x - r * b, y + r * a)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]; return g if hole else [e[::-1] for e in g[::-1]]
def sealed(c):
    def draw(w): k = .42; P = small(c, k, along(w, 20, 44, 56, 72, 76, 78), y=355 - 355 * k); return [disc(335, 355, 305), disc(335, 355, 305 - along(w, 20, 46, 58, 78, 84, 88), True), *moved(P, 335 + (5 if c != 'C' else 0) - sum(signs.size(P)) / 2)], 670
    return draw
def raised(c, k, y, side=34):
    def draw(w): P = small(c, k, along(w, *RAISED), y=y); l, r = signs.size(P); return moved(P, side - l), r - l + 2 * side
    return draw
def fraction(a, b):
    def draw(w):
        T, k, lean = along(w, *RAISED), .56, .40403; up = 710 * (1 - k); A, B = small(a, k, T, 34, up), small(b, k, T); h = T * .94 * hypot(1, lean) / 2; air = along(w, 46, 46, 46, 38, 36, 36); step = 710 * k / 12; at = [710 * k * i / 12 for i in range(12)]
        x = max(signs.rows(A, up + y - 4, up + y + step + 4)[1] - (up + y) * lean for y in at) + air + h; dx = max(x + (y + step) * lean + h + air - signs.rows(B, y - 4, y + step + 4)[0] for y in at)
        bar = [(x - h, 0), (x - h + 710 * lean, 710), (x + h + 710 * lean, 710), (x + h, 0)]; P = A + [[[p, q] for p, q in zip(bar, bar[1:] + bar[:1])]] + moved(B, dx); return P, signs.size(P)[1] + 34
    return draw
def ring(w): return [disc(310, 355, 280), disc(310, 355, 280 - along(w, 26, 62, 76, 100, 112, 118), True)], 620
SMALL = {'©': sealed('C'), '®': sealed('R'), '℗': sealed('P'), 'ª': raised('a', .6, 398), 'º': raised('o', .6, 398), '¹': raised('1', .56, 312), '²': raised('2', .56, 312), '³': raised('3', .56, 312), '○': ring, '½': fraction('1', '2'), '¼': fraction('1', '4'), '¾': fraction('3', '4')}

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
def touched(c, P, w):
    if c in THINNER and w < 300: P = thinner(P, THINNER[c] * (300 - w) / 200)
    if c in '!¡' and w < 700: k = along(w, .75, .98, .96, 1, 1, 1); P = [scaled(g, k) if tall(g) < 200 else g for g in P]
    if c == '£': P = [[[(x, 10 if abs(y - 40) < 1 and not i else y) for x, y in e] for e in g] for i, g in enumerate(P)]
    if c == '1' and w < 300: g = P[3]; k = 1 - .62 * (300 - w) / 200; x, y = max(q[0] for e in g for q in e), min(q[1] for e in g for q in e); P = P[:3] + [[[(x + (a - x) * k, y + (b - y) * k) for a, b in e] for e in g]] + P[4:]
    return P
def letter(c, w):
    if c in SMALL: P, wide = SMALL[c](w)
    else: P, wide = letter_(c, w); P = touched(c, P, w)
    room = 0 if not c.isalnum() or c.isdigit() else ROOM.get(w, ROOM[400])[c.isupper()]; return moved(P, -room), wide - 2 * room
def shaped(c, w, more=0, air=0, still=False):
    P, wide = letter(c, w + more)
    if still and P: flat, wide = letter(c, w); return moved(P, (sum(signs.size(flat)) - sum(signs.size(P))) / 2), wide
    return moved(P, air), wide + 2 * air
