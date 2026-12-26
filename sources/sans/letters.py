from math import atan2, cos, degrees, hypot, pi, sin
from unicodedata import normalize
from mono.needs import PARTED, RAISED, SUNK
from mono.lean import leaned
from . import italic, light, shapes, signs
from .pen import G, Pen
from .world import SAME
from .rules import EMPTY, LOOSE, OPEN, characters

OWN = set('.,:;…‘’“”\'"&@*?%+=×§−±÷≠‰¿~≈')
STAGES = 100, 300, 400, 700, 900, 1000
AGED = (100, -4), (318, 0), (469, 0), (771, 0), (900, 0), (1000, 0)
FLAT = {'x': 70, 'X': 45, 'Z': 90, 'z': 40, 'k': 40, 'K': 25, 'V': 28, 'v': 28, 'A': 18, 'W': 14, 'w': 20, 'M': 14, 'N': 10, 'y': 18, 'к': 40, 'қ': 40, 'Қ': 25, 'И': 10, 'и': 10, 'м': 14, 'У': 18, 'Λ': 18, 'Δ': 18, 'λ': 24, 'χ': 40, 'Ж': 50, 'ж': 50, 'Σ': 40}
STEMS_FIRST = {**dict.fromkeys('kKкқҚЖж', 1), **dict.fromkeys('MNИим', 2)}
CROWD = {'e': -80, 'E': -60, 'S': -60, 's': -40, 'Z': -60, 'z': -30, 'B': -40, 'G': -50, 'a': -30, 'g': -40, 'R': -20, 'ә': -80, 'Ә': -60, 'З': -60, 'з': -50, 'ε': -50, 'Э': -50, 'Є': -50, 'э': -40, 'є': -40, 'в': -30, 'Ө': -40, 'ө': -60, 'Θ': -40, 'Я': -20, 'ξ': -40, 'Ξ': -30}
DOTTED = 'ij.:;!?…•÷¿'
FINE = 20
LIFTED = dict.fromkeys('≡≅∝∓∈∉∋⊂⊃⊆⊇∘⋅', 55)
HOOK = 24, 54, 70, 98, 106, 110
RAISED_ = 20, 52, 66, 98, 110, 116
THINNER = {**dict.fromkeys('←↑→↓↔↕↖↗↘↙⇤⇥', 8.5), **dict.fromkeys('↝↩↪↰↱↳↴↵△▽', 10), **dict.fromkeys('⇧▷◁', 12), **dict.fromkeys('¨·∶•', 6)}
ROOM = {100: (6, 4), 300: (6, 4), 400: (6, 4), 700: (7, 5), 900: (4, 3), 1000: (5, 3)}

def shared(c): return c not in SAME and c in 'ªºℇ∉ℕℤℚℝℂ' or c not in SAME and not c.isalpha() and c not in OWN and len(normalize('NFD', c)) == 1 and c.isprintable() and c != ' '
SHARED = {c for c in map(chr, characters()) if shared(c)}
ACCENTED = [c for c in map(chr, characters()) if c not in SAME and len(normalize('NFD', c)) == 2 and c not in SHARED and normalize('NFD', c)[1] in signs.MARKS]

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
    if c in STEMS_FIRST: stems = STEMS_FIRST[c]; A = drawn(c, x, .8)[0][:stems] + A[stems:]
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
def plain(c, w, narrow=False):
    P, wide = rough(c, w, narrow)
    if italic.ON and c in 'wW' and len(P) == 4: P = italic.whole(P)
    return smooth(P) if c in SHARED or w > 700 or c in '~?' else P, wide

def hook(w, x):
    s = Pen(w, even(w)); v, h, r = along(w, *HOOK), along(w, 22, 50, 64, 82, 86, 88), along(w, 46, 46, 48, 52, 54, 56); foot = along(w, -196, -196, -196, -204, -208, -210) + h / 2
    s.flow(v, h, (x, along(w, 9, 22, 26, 26, 26, 26), -108), (x - r, -92, -90), (x - r + along(w, 58, 58, 62, 80, 88, 92), foot, 0), (x + along(w, 46, 50, 54, 70, 78, 82), foot, 0)); return s.P
def hat(k, w, up):
    g = [(184, 592), (283, 718), (317, 718), (416, 592), (388, 592), (300, 703), (212, 592)]; g = g if up else [(600 - x, 1310 - y) for x, y in g]
    x, y = k[0][0][0]; i = min(range(7), key=lambda i: (g[i][0] - x) ** 2 + (g[i][1] - y) ** 2); g = g[i:] + g[:i]; return [[[a, b] for a, b in zip(g, g[1:] + g[:1])]]
def crown(m, w):
    k = marked(lambda old: signs.mark(m, old), min(w, 540) if m == '\u0306' else w)
    if m == '\u030b' and w > 700: h = len(k) // 2; d = .24 * (w - 700); return moved(k[:h], -d) + moved(k[h:], d)
    if m == '\u0306' and w > 540: f = 1 + .62 * (w - 540) / 460; return [[[(300 + (x - 300) * f, y) for x, y in e] for e in g] for g in k]
    return hat(k, w, m == '\u0302') if m in '\u030c\u0302' and w < 300 else k
def accented(c, w):
    b, m = normalize('NFD', c); b = SAME.get(b, b); P, wide = letter_(b if m == '\u0328' else {'i': 'ı', 'j': 'ȷ'}.get(b, b), w); high = b.isupper() or b in 'hl'; top = (737 if b in 'hl' else 710) if high else 530; z = lambda x, y: x + (y - x) * max(-.2, min(1, (w - 400) / 500)); mid = lambda lo, hi: sum(signs.rows(P, lo, hi)) / 2
    if m == '\u030c' and b in 'dltL':
        k = marked(lone('ľ', 'l'), w); x = signs.rows(P, 500, 720)[1] + z(40, 34) + (z(-20, -24) if b == 't' else 0); return P + moved(k, x - signs.size(k)[0]), wide + (0 if b == 'L' else z(56, 62))
    if m == '\u0327' and b in 'GKLNRgklnr':
        k = marked(lone('ģ', 'g') if b == 'g' else lone('ņ', 'n'), w); x = mid(380, 540) if b == 'g' else mid(-20, 60); return P + moved(k, x - sum(signs.size(k)) / 2 - (20 if b == 'g' else 0)), wide
    if m == '\u0326': return P + moved(marked(lambda old: signs.mark(m, old), w), mid(-20, 40) - 300), wide
    if m == '\u0328': return P + hook(w, signs.rows(P, -20, 60)[1] - .56 * along(w, *HOOK) - 4 if b in 'AEaui' else mid(-20, 60) + z(3, 12)), wide
    k = crown(m, w)
    if m == '\u0327': return P + moved(k, mid(-20, 40) - 300), wide
    x = mid(100, 300) if b == 'i' else mid(200, 400) if b == 'j' else mid(top - 130, top + 12) - (z(6, 4) if b == 'a' else 0)
    return P + moved(k, x - 300, signs.RISE + (27 if b in 'hl' else 0) if high else 0), wide
def stressed(c, w):
    b, *m = normalize('NFD', c); k = marked(lambda old: signs.mark('\u0301', old), w)
    if len(m) == 2 or c == '΅':
        P, wide = plain(b, w) if c != '΅' else ([], 420); x = sum(signs.size(P)) / 2 if P else 210; two = marked(lambda old: signs.mark('\u0308', old), w); l, r = signs.size(two[:1]); a, z = signs.size(k); d = (z - a) / 2 + along(w, 22, 24, 24, 18, 14, 14)
        P = P + moved(two[:1], x - d - r) + moved(two[1:], x + d - signs.size(two[1:])[0]) + moved(k, x - (a + z) / 2, 24); lo, hi = signs.size(P); room = max(0, 30 - lo); return moved(P, room), max(wide + room, hi + room + 30)
    P, wide = plain(SAME.get(b, b), w); k = moved(k, 24 - signs.size(k)[0], signs.RISE - 178); low = min(y for g in k for e in g for _, y in e); d = max(0, signs.size(k)[1] + along(w, 40, 40, 38, 30, 26, 26) - signs.rows(P, low, 720)[0]); return moved(P, d) + k, wide + d
def letter_(c, w):
    if c in 'ΆΈΉΊΌΎΏΐΰ΅': return stressed(c, w)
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
    def draw(w): P = small(c, k, along(w, *RAISED_), y=y); l, r = signs.size(P); return moved(P, side - l), r - l + 2 * side
    return draw
def fraction(a, b):
    def draw(w):
        T, k, lean = along(w, *RAISED_), .56, .40403; up = 710 * (1 - k); A, B = small(a, k, T, 34, up), small(b, k, T); h = T * .94 * hypot(1, lean) / 2; air = along(w, 46, 46, 46, 38, 36, 36); step = 710 * k / 12; at = [710 * k * i / 12 for i in range(12)]
        x = max(signs.rows(A, up + y - 4, up + y + step + 4)[1] - (up + y) * lean for y in at) + air + h; dx = max(x + (y + step) * lean + h + air - signs.rows(B, y - 4, y + step + 4)[0] for y in at)
        bar = [(x - h, 0), (x - h + 710 * lean, 710), (x + h + 710 * lean, 710), (x + h, 0)]; P = A + [[[p, q] for p, q in zip(bar, bar[1:] + bar[:1])]] + moved(B, dx); return P, signs.size(P)[1] + 34
    return draw
def ring(w): return [disc(310, 355, 280), disc(310, 355, 280 - along(w, 26, 62, 76, 100, 112, 118), True)], 620
SMALL = {'©': sealed('C'), '®': sealed('R'), '℗': sealed('P'), 'ª': raised('a', .6, 398), 'º': raised('o', .6, 398), '¹': raised('1', .56, 312), '²': raised('2', .56, 312), '³': raised('3', .56, 312), '○': ring, '½': fraction('1', '2'), '¼': fraction('1', '4'), '¾': fraction('3', '4')}
DIGITS = 'zero one two three four five six seven eight nine'.split()
DOWN = {f'{n}.dnom': '⁰¹²³⁴⁵⁶⁷⁸⁹'[i] for i, n in enumerate(DIGITS)}
UP, SINK, HALF, SIDE = 312, 432, .56, 34
def opening(c, k, y):
    def draw(w): f = along(w, 1, 1, 1, 1.14, 1.3, 1.36); P = small(c, k, along(w, *RAISED_) / f, y=y); l, r = signs.size(P); return [[[(SIDE + (p - l) * f, q) for p, q in e] for e in g] for g in P], (r - l) * f + 2 * SIDE
    return draw
SMALL |= {c: (opening if a.isalpha() else raised)(a, HALF, UP) for c, a in RAISED.items() if c not in SMALL}
def sunk(c, by):
    def draw(w): P, wide = upright(c, w); return moved(P, 0, -by), wide
    return draw
def divided(a, w, b='0'):
    A, far = upright(a, w); B = upright(b, w)[0]; T, lean = along(w, *RAISED_), .40403; h = T * .94 * hypot(1, lean) / 2; air = along(w, 46, 46, 46, 38, 36, 36); step = 710 * HALF / 12; at = [step * i for i in range(12)]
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
def dotted(c, wide, x, y):
    def draw(w): P = upright('·', w)[0]; l, r = signs.size(P); lo, hi = [f(q for g in P for e in g for _, q in e) for f in (min, max)]; stem_ = signs.rows(upright(c, w)[0], 300, 400)[1] - upright(c, w)[1]; return moved(P, (stem_ + wide + signs.rows(upright(c, w)[0], 300, 400)[0]) / 2 + x - (l + r) / 2, y - (lo + hi) / 2), wide
    return draw
def flipped(c, over):
    def draw(w): P, wide = letter_(c, w); return [[[(p if over else wide - p, 710 - q if over else q) for p, q in e[::-1]] for e in g[::-1]] for g in P], wide
    return draw
def linked(c, high):
    def draw(w):
        P, wide = letter_(c, w); room = ROOM.get(w, ROOM[400])[0]; P, wide = moved(P, -room), wide - 2 * room; lo, hi = signs.size(P); a, b = signs.rows(P, 200, 300); Q = [q for g in P for e in g for q in e]; end = max(y for _, y in Q) if high else 0; thick = along(w, 21, 61, 74, 112, 124, 128); y = end - thick if high else 0
        ring = [(b, y), (b, y + thick), (hi + a - lo + 20, y + thick), (hi + a - lo + 20, y)]; return P + [[[p, q] for p, q in zip(ring, ring[1:] + ring[:1])]], wide
    return draw
SMALL |= {'f.roof': linked('f', True), 't.floor': linked('t', False)}
SMALL |= {c: sunk(a, SINK) for c, a in SUNK.items()} | {c: sunk(a, UP) for c, a in DOWN.items()} | {'slash.frac': slashed, 'dot.cat': dotted('l', 64, 0, 304), 'dot.cat.cap': dotted('L', 24, 44, 355), '∀': flipped('A', True), '∃': flipped('E', False)}
SPLIT = {c: ('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(v[0])], ''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(d)] for d in v[2:])) for c, v in PARTED.items()}
SMALL |= {c: parted(*v) for c, v in SPLIT.items()}
PIECES = {c: [a] for c, a in (SUNK | DOWN).items()} | {c: [a, 'slash.frac', *(f'{DIGITS["⁰¹²³⁴⁵⁶⁷⁸⁹".index(d)]}.dnom' for d in b)] for c, (a, b) in SPLIT.items()}
EXTRA = [*DOWN, 'slash.frac', 'dot.cat', 'dot.cat.cap', 'f.roof', 't.floor']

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
LOOSE_ = -290
def loose(m, w):
    if m == '\u0328': return hook(w, LOOSE_), 0
    return moved(crown(m, w), LOOSE_ - 300), 0
def spots(c, w):
    c = SAME.get(c, c)
    P, _ = letter_(c, w); high = c.isupper() or c in 'bdfhklt'; top = (737 if c in 'bdfhklt' else 710) if high else 530; mid = lambda lo, hi: sum(signs.rows(P, lo, hi)) / 2; z = lambda x, y: x + (y - x) * max(-.2, min(1, (w - 400) / 500)); room = ROOM.get(w, ROOM[400])[c.isupper()]
    if c == '◌': m = mid(200, 500); return (m, 672), (m, 40), (m, 40)
    x = mid(100, 300) if c in 'iıbhk' else mid(200, 400) if c in 'jȷ' else mid(top - 130, top + 12) - (z(6, 4) if c == 'a' else 0)
    return (x - room, top), (mid(-20, 60) - room, 0), ((signs.rows(P, -20, 60)[1] - .56 * along(w, *HOOK) - 4 if c in 'AEaui' else mid(-20, 60) + z(3, 12)) - room, 0)
def placed(c, w):
    top, low, tail = spots(c, w)
    if not italic.ON: return top, low, tail
    k = italic.WIDTH if narrow(c) else 1; return tuple((x * k, y) for x, y in (top, low, tail))
def pens(c, w): s = Pen(w); return s.z('84/194') + (4 if c.isupper() else 0), s.z('76/134')
def narrow(c): return c.islower() and len(c) == 1 or c in ('f.roof', 't.floor')
def letter(c, w):
    c = SAME.get(c, c); P, wide = upright(c, w); k = italic.WIDTH if narrow(c) else 1
    return (leaned(P, *pens(c, w), wide=k), wide * k) if italic.ON and italic.leans(c) else (moved(P, 65), wide) if italic.ON and c in '‘“' else (P, wide)
def upright(c, w):
    c = SAME.get(c, c)
    if len(c) == 1 and ord(c) in LOOSE: return loose(c, w)
    if c in SMALL: P, wide = SMALL[c](w)
    else: P, wide = letter_(c, w); P = touched(c, P, w)
    if c in LIFTED: P = moved(P, 0, LIFTED[c])
    room = 0 if not c.isalnum() or c.isdigit() else ROOM.get(w, ROOM[400])[c.isupper()]; return moved(P, -room), wide - 2 * room
def shaped(c, w, more=0, air=0, still=False):
    P, wide = letter(c, w + more)
    if not wide: return P, 0
    if still and P: flat, wide = letter(c, w); return moved(P, (sum(signs.size(flat)) - sum(signs.size(P))) / 2), wide
    return moved(P, air), wide + 2 * air
