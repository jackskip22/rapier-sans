from functools import cache
from math import atan2, cos, degrees, hypot, pi, radians, sin, tan
from unicodedata import normalize
from mono.needs import PARTED, RAISED, SUNK
from mono.lean import STEP, leaned
from . import black, italic, light, shapes, signs
from .pen import G, Pen
from .world import SAME
from .rules import EMPTY, LOOSE, OPEN, characters, old as before

OWN = set('.,:;…‘’“”\'"&@*?%+=×§−±÷≠‰¿~≈≅∫∓')
STAGES = 100, 300, 400, 700, 880, 900, 1000
AGED = (100, -4), (318, 0), (469, 0), (771, 0), (900, 0), (1000, 0), (1300, 0)
FLAT = {'x': 70, 'X': 45, 'ҳ': 70, 'Ҳ': 45, 'Җ': 50, 'җ': 50, 'Z': 90, 'z': 40, 'k': 40, 'K': 25, 'V': 28, 'v': 28, 'A': 18, 'W': 14, 'w': 20, 'M': 14, 'N': 10, 'y': 18, 'к': 40, 'қ': 40, 'Қ': 25, 'И': 10, 'и': 10, 'м': 14, 'У': 18, 'Λ': 18, 'Δ': 18, 'λ': 24, 'χ': 40, 'Ж': 50, 'ж': 50, 'Σ': 40}
ROUNDER = {'\u030a': 1.3, '\u0327': 1.35, '\u0303': 1.8, **dict.fromkeys('\u0302\u030c', 1.35)}
BLADE = {'\u0300': (226, -126, 0), '\u0301': (226, 126, 0), '\u030b': (196, 126, 252)}
def blade(m, k):
    wide, lean, step = BLADE[m]; out = []
    for n, g in enumerate(k):
        ys = [y for e in g for _, y in e]; low, high = min(ys), max(ys); mid = 300 + (n - (len(k) - 1) / 2) * step
        row = {y: sum(f(x for e in g for x, v in e if abs(v - y) < 1) for f in (min, max)) / 2 for y in (low, high)}
        out.append([[(mid + (lean if y > (low + high) / 2 else -lean) / 2 + (wide if x > row[high if y > (low + high) / 2 else low] else -wide) / 2, y) for x, y in e] for e in g])
    return out
ULTRA = dict.fromkeys('ftrl', -62) | {'≈': -420, '≅': -420, 'ς': -130, 'ζ': -130, 'ξ': -100, 'δ': -70, '±': -60, '∓': -60, 'Ә': -170, 'ә': -40}
STEMS_FIRST = {**dict.fromkeys('kKкқҚЖжҖҗ', 1), **dict.fromkeys('MNИим', 2)}
CROWD = {'e': -80, 'E': -60, 'S': -60, 's': -40, 'Z': -60, 'z': -30, 'B': -40, 'G': -50, 'a': -30, 'g': -40, 'R': -20, 'ә': -80, 'Ә': -60, 'З': -60, 'з': -50, 'ε': -50, 'Э': -50, 'Є': -50, 'э': -40, 'є': -40, 'в': -30, 'Ө': -40, 'ө': -60, 'Θ': -40, 'Я': -20, 'ξ': -40, 'Ξ': -30}
DOTTED = 'ij.:;!?…•÷¿'
FINE = 20
LIFTED = dict.fromkeys('≡∝≅∈∉∋⊂⊃⊆⊇∘⋅<>', 55) | {'¬': 76, '∞': 83, '~': 22, '≈': 22}
HOOK = 22, 54, 70, 98, 106, 110, 150
RAISED_ = 20, 52, 66, 98, 110, 116, 150
STRONG = {'©': (7, 9, 13), '®': (6, 7, 9), '℗': (6, 6, 6), 'ª': (7, 9, 13), 'º': (7, 9, 18), '™': (5, 6, 9), '@': (10, 11, 16), '€': (6, 9, 9)}
THINNER = {**dict.fromkeys('←↑→↓↔↕↖↗↘↙⇤⇥', 8.5), **dict.fromkeys('↝↩↪↰↱↳↴↵△▽', 10), **dict.fromkeys('⇧▷◁', 12), **dict.fromkeys('¨·∶•', 6)}
ROOM = {100: (6, 4), 300: (6, 4), 400: (6, 4), 700: (7, 5), 880: (4, 3), 900: (5, 3), 1000: (0, 0)}

LONE = dict(zip('ˆˇ˘˙˚˛˜˝', '\u0302\u030c\u0306\u0307\u030a\u0328\u0303\u030b'))
def shared(c): return c not in LONE and (c not in SAME and c in 'ªºℇ∉ℕℤℚℝℂ' or c not in SAME and not c.isalpha() and c not in OWN and len(normalize('NFD', c)) == 1 and c.isprintable() and c != ' ')
SHARED = {c for c in map(chr, characters()) if shared(c)}
ACCENTED = [c for c in map(chr, characters()) if c not in SAME and len(normalize('NFD', c)) == 2 and c not in SHARED and normalize('NFD', c)[1] in signs.MARKS]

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
CALM = {'⏎': 600, '✕': 600, '✖': 500, '¤': 700, '⎋': 700, '⌫': 550, '⌦': 550}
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

def even(w): return 1 if w < 400 else .8 if w >= 880 else .8 - .2 * max(0, 1 - abs(w - 700) / (300 if w < 700 else 200))
def drawn(c, w, joint=None): s = Pen(w, even(w) if joint is None or w < 400 else joint); f, wide = G[c]; f(s, c); return s.P, Pen(max(w, 300)).z(wide)
def opened(c, w):
    x, y, k = OPEN[w]; (A, _), (B, wide) = drawn(c, x + FLAT.get(c, 0), .8), drawn(c, y + CROWD.get(c, 0) + (w == 1000) * ULTRA.get(c, 0), .8)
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
    P = black.flush(c, P); l, r = signs.size(sign('0', w)[0])
    if w == 1000: a, b = signs.size(P); return moved(P, 16 - l if b - a < r - l - 60 else 16 + (r - l - a - b) / 2), r - l + 32
    room = max(0, 40 - (wide - r + l) / 2); return moved(P, room), wide + 2 * room
def rough(c, w, narrow=False):
    if ord(c) in EMPTY: return [], 320 if w == 1000 else 250 if w > 700 else Pen(w).z('250/214')
    if c in SHARED: return figure(c, w) if c.isdigit() else sign(c, w)
    if w == 1000 and not narrow and (own := black.drawing(c)): return black.aligned(own[0], opened(c, 900)[0]), own[1]
    if w == 1000 and not narrow and c in 'sS?':
        x, y, k = OPEN[w]; s = black.Wide(x, y + CROWD.get(c, 0), k); f, wide = G[c]; f(s, c); a, b = signs.size(s.P[:1]); return moved(s.P, 16 - a), b - a + 32
    if w in OPEN and not narrow: P, wide = opened(c, w); return (black.settled(P) if w == 1000 or c in 'Ззε' else P), wide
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
    return smooth(P) if c in SHARED or w > 700 or w < 300 or c in '~?sS&' else P, wide

def hook(w, x):
    if w == 1000: P = hook(900, 0); return [[[(x + p * 1.3, y) for p, y in e] for e in g] for g in P]
    s = Pen(w, even(w)); flat = lambda q: (q[0] + (8 - q[1]) * tan(radians(18)), 8) if q[1] > -20 else q; v, h, r = along(w, *HOOK), along(w, 22, 50, 64, 82, 86, 88, 114.4), along(w, 46, 46, 48, 52, 54, 56, 72.8); foot = along(w, -196, -196, -196, -204, -208, -210, -210) + h / 2
    s.flow(v, h, (x, along(w, 9, 22, 26, 26, 26, 26, 26), -108), (x - r, -92, -90), (x - r + along(w, 58, 58, 62, 80, 88, 92, 119.6), foot, 0), (x + along(w, 46, 50, 54, 70, 78, 82, 106.6), foot, 0)); return [[[flat(q) for q in e] for e in g] for g in s.P]
def seat(w): return along(w, 12, *[.56 * v + 4 for v in HOOK[1:]])
def hat(k, w, up):
    g = [(184, 592), (283, 718), (317, 718), (416, 592), (388, 592), (300, 703), (212, 592)]; g = g if up else [(600 - x, 1310 - y) for x, y in g]
    x, y = k[0][0][0]; i = min(range(7), key=lambda i: (g[i][0] - x) ** 2 + (g[i][1] - y) ** 2); g = g[i:] + g[:i]; return [[[a, b] for a, b in zip(g, g[1:] + g[:1])]]
def crown(m, w, b=''):
    k = marked(lambda old: signs.mark(m, old), min(w, 540) if m == '\u0306' else min(w, 900) if m in '\u030a\u0327' else 700 if m == '\u0303' and w == 1000 else w)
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
def letter_(c, w):
    if c in 'ΆΈΉΊΌΎΏΐΰ΅': return stressed(c, w)
    if c in ACCENTED: return accented(c, w)
    P, wide = plain(c, w)
    if c in black.SLIM: P, wide = black.slimmer(c, P, wide)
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
def small(c, k, t, x=0, y=0): m = weight_of(t / k); P = (signs.letter(c, 771 + (m - 700) * .645) if m > 700 else sign(c, m))[0] if c in SHARED else plain(c, weight_of(t / k), True)[0]; a = signs.size(P)[0]; return [[[(x + (p - a) * k, y + q * k) for p, q in e] for e in g] for g in P]
def little(c, w, x=0, y=0):
    P = small(c, HALF, along(w, *RAISED_), x, y)
    if w < 700: return P
    Q = signs.letter(c, along(w, 0, 0, 0, 1010, 1140, 1160, 1300))[0]; (a, b), (l, h) = signs.size(P), signs.size(Q); return [[[(a + (p - l) * (b - a) / (h - l), y + q * HALF) for p, q in e] for e in g] for g in Q]
def disc(x, y, r, hole=False):
    g = [[(x + r * a, y + r * b), (x + r * (a - .5523 * b), y + r * (b + .5523 * a)), (x + r * (.5523 * a - b), y + r * (.5523 * b + a)), (x - r * b, y + r * a)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]; return g if hole else [e[::-1] for e in g[::-1]]
def sealed(c):
    def draw(w): k = along(w, .42, .42, .42, .4, .37, .37, .35); P = strong(small(c, k, along(w, 20, 44, 56, 72, 76, 78, 101.4), y=355 - 355 * k), {'C': '©', 'R': '®', 'P': '℗'}[c], w); return [disc(335, 355, 305), disc(335, 355, 305 - along(w, 20, 46, 58, 86, 102, 106, 122), True), *moved(P, 335 + (5 if c != 'C' else 0) - sum(signs.size(P)) / 2)], 670
    return draw
def raised(c, k, y, side=34):
    def draw(w): P = little(c, w, y=y) if c.isdigit() else small(c, k, along(w, *RAISED_), y=y); l, r = signs.size(P); return moved(P, side - l), r - l + 2 * side
    return draw
def ordinal(c, a):
    def draw(w): f = along(w, 1, 1, 1, 1.14, 1.3, 1.36, 1.36); P = strong(small(a, .6, along(w, *RAISED_) / f, y=398), c, w); l, r = signs.size(P); return [[[(34 + (p - l) * f, q) for p, q in e] for e in g] for g in P], (r - l) * f + 68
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
def ring(w): return [disc(310, 355, 280), disc(310, 355, 280 - along(w, 26, 62, 76, 100, 112, 118, 153.4), True)], 620
SMALL = {'©': sealed('C'), '®': sealed('R'), '℗': sealed('P'), 'ª': ordinal('ª', 'a'), 'º': ordinal('º', 'o'), '№': number, '¹': raised('1', .56, 312), '²': raised('2', .56, 312), '³': raised('3', .56, 312), '○': ring, '½': fraction('1', '2'), '¼': fraction('1', '4'), '¾': fraction('3', '4')}
DIGITS = 'zero one two three four five six seven eight nine'.split()
DOWN = {f'{n}.dnom': '⁰¹²³⁴⁵⁶⁷⁸⁹'[i] for i, n in enumerate(DIGITS)}
UP, SINK, HALF, SIDE = 312, 432, .56, 34
def opening(c, k, y):
    def draw(w): f = along(w, 1, 1, 1, 1.14, 1.3, 1.36, 1.36); P = small(c, k, min(along(w, *RAISED_) / f, 92 if c == 's' else 999), y=y); l, r = signs.size(P); return [[[(SIDE + (p - l) * f, q) for p, q in e] for e in g] for g in P], (r - l) * f + 2 * SIDE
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
def dotted(c, wide, x, y):
    def draw(w): P = upright('·', w)[0]; l, r = signs.size(P); lo, hi = [f(q for g in P for e in g for _, q in e) for f in (min, max)]; stem_ = signs.rows(upright(c, w)[0], 300, 400)[1] - upright(c, w)[1]; return moved(P, (stem_ + wide + signs.rows(upright(c, w)[0], 300, 400)[0]) / 2 + x - (l + r) / 2, y - (lo + hi) / 2), wide
    return draw
def flipped(c, over):
    def draw(w): P, wide = letter_(c, w); return [[[(p if over else wide - p, 710 - q if over else q) for p, q in e[::-1]] for e in g[::-1]] for g in P], wide
    return draw
def linked(c, high):
    def draw(w):
        P, wide = letter_(c, w); room = ROOM.get(w, ROOM[400])[0]; P, wide = moved(P, -room), wide - 2 * room; lo, hi = signs.size(P); a, b = signs.rows(P, 200, 300); Q = [q for g in P for e in g for q in e]; end = max(y for _, y in Q) if high else 0; thick = along(w, 21, 61, 74, 112, 124, 128, 166.4); y = end - thick if high else 0
        ring = [(b, y), (b, y + thick), (hi + a - lo + 20, y + thick), (hi + a - lo + 20, y)]; return P + [[[p, q] for p, q in zip(ring, ring[1:] + ring[:1])]], wide
    return draw
SMALL |= {'f.roof': linked('f', True), 't.floor': linked('t', False)}
SMALL |= {c: sunk(a, SINK) for c, a in SUNK.items()} | {c: sunk(a, UP) for c, a in DOWN.items()} | {'slash.frac': slashed, 'dot.cat': dotted('l', 64, 0, 304), 'dot.cat.cap': dotted('L', 24, 44, 355), '∀': flipped('A', True), '∃': flipped('E', False)}
SPLIT = {c: ('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(v[0])], ''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(d)] for d in v[2:])) for c, v in PARTED.items()}
SMALL |= {c: parted(*v) for c, v in SPLIT.items()}
PIECES = {c: [a] for c, a in (SUNK | DOWN).items()} | {c: [a, 'slash.frac', *b] for c, (a, b) in SPLIT.items()}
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
def trimmed(P, d):
    box = lambda P: [f(q[i] for g in P for e in g for q in e) for f in (min, max) for i in (0, 1)]; Q = thinner(P, d); (a, b, l, r), (p, q, s, t) = box(P), box(Q)
    return [[[(a + (x - p) * (l - a) / (s - p), b + (y - q) * (r - b) / (t - q)) for x, y in e] for e in g] for g in Q]
def parted_bars(P, home):
    bars = [i for i, g in enumerate(home) if all(len(e) == 2 for e in g)]; ys = lambda i: [q[1] for e in home[i] for q in e]; mid = sum(sum(ys(i)) / len(ys(i)) for i in bars) / len(bars); inner = lambda y: abs(y - mid) < min(max(ys(i)) - min(ys(i)) for i in bars) / 2
    return [[[(x, v if i in bars and inner(v) else y) for (x, y), (_, v) in zip(e, f)] for e, f in zip(g, h)] for i, (g, h) in enumerate(zip(P, home))]
def touched(c, P, w):
    home = P
    if c in '≤≥™' and w < 300: n = 1 if c != '™' else 2; k = (300 - w) / 200; P = trimmed(P[:n], 10.5 * k) + P[n:] if n == 1 else P[:n] + trimmed(P[n:], 11 * k)
    if c in '≤≥' and w in (880, 900): y = max(q[1] for e in P[1] for q in e); lift = y + 34 - min(q[1] for e in P[0] for q in e); P = moved(P[:1], 0, lift) + P[1:]
    if c in THINNER and w < 300: P = thinner(P, THINNER[c] * (300 - w) / 200)
    if c in '!¡' and w < 700: k = along(w, .75, .98, .96, 1, 1, 1, 1); P = [scaled(g, k) if tall(g) < 200 else g for g in P]
    if c in '@€': P = strong(P, c, w)
    if c == '™': P = strong(P[:2], c, w) + strong(P[2:], c, w)
    if c == '€' and w > 600: P = parted_bars(P, home)
    if c == '£': P = [[[(x, 10 if abs(y - 40) < 1 and not i else y) for x, y in e] for e in g] for i, g in enumerate(P)]
    if c == '1' and w < 300: g = P[3]; k = 1 - .62 * (300 - w) / 200; x, y = max(q[0] for e in g for q in e), min(q[1] for e in g for q in e); P = P[:3] + [[[(x + (a - x) * k, y + (b - y) * k) for a, b in e] for e in g]] + P[4:]
    return P
LOOSE_ = -290
def loose(m, w):
    if m == '\u0328': return hook(w, LOOSE_), 0
    if m == '\u0331': P = crown('\u0304', w); up = [y for g in P for e in g for _, y in e]; return moved(P, LOOSE_ - 300, 530 - min(up) - max(up)), 0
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
    s = Pen(before(w)); return s.z('84/194') + (4 if c.isupper() else 0), s.z('76/134')
def slim(c, w): return italic.WIDTH if narrow(c) and w < 1000 else 1
def narrow(c): return c.islower() and len(c) == 1 or c in ('f.roof', 't.floor')
@cache
def seams(c, on):
    if c in '¥⌘123': return black.seats(c, raw(c, 400)[0])
    P, start, out = raw(c, 400)[0], 0, []; text = str(DIGITS.index(c[:-5])) if c.endswith('.dnom') else ''.join(d for d in normalize('NFKD', c) if d in '0123456789⁄') if len(c) == 1 else ''
    if not any(d in text for d in '123'): return out
    for d in text: n = 1 if d == '⁄' else len(sign(d, 400)[0]); out += [(start + i, e, slim) for i, e, slim in black.seats(d, P[start:start + n])]; start += n
    return out
def dots(c): return spotted(c, italic.ON)[0]
def homes(c): return spotted(c, italic.ON)[1]
@cache
def spotted(c, on): P = raw(c, 400)[0] if black.dotted(c) else []; return [i for i, g in enumerate(P) if black.round_(g)], P
def eight(c, P):
    at = dots(c); return [black.eighth(g, homes(c)[i]) if i in at else g for i, g in enumerate(P)] if at else P
def letter(c, w):
    c = SAME.get(c, c)
    if at := seams(c, italic.ON): P, wide = bent(c, w); at = [(n, i + sum(m == n and (j < i or j == i and a) for m, j, a in (corners(c) if italic.ON and italic.leans(c) else ())), slim) for n, i, slim in at]; return black.sewn(P, at, STEP if italic.ON and italic.leans(c) else 0), wide
    if w != 800: P, wide = bent(c, w); return eight(c, P), wide
    (P, wide), at = halfway(c), dots(c); P, A, B = list(P), letter(c, 700)[0], letter(c, 900)[0]
    for i in at:
        shift = 0 if not c.isalpha() else sum(signs.size([P[i]])) / 2 - (sum(signs.size([A[i]])) + sum(signs.size([B[i]]))) / 4; P[i] = moved(black.mixed(([A[i]], 0), ([B[i]], 0))[0], shift)[0]
    return P, wide
def halfway(c):
    if black.dotted(c) and not c.isalpha() or c in black.WIDE: return black.mixed(bent(c, 700), bent(c, 900))
    P, wide = black.mixed(bent(c, 700), bent(c, 880)); Q = bent(c, 900)[0]; A = bent(c, 700)[0]
    if root_(c) in 'ft': P = [[[(p[0], (a[1] + q[1]) / 2) for p, a, q in zip(*es)] for es in zip(*gs)] for gs in zip(P, A, Q)]
    return P, wide
def root_(c): return normalize('NFD', SAME.get(c, c))[0]
def flush(P):
    (a, y), (b, _) = P[0][5][1], P[1][0][0]; d = max(0, b + 1.5 - a); g = [list(e) for e in P[0]]
    if d: g[5][1] = g[6][0] = a + d, y; g[6][1] = g[6][1][0] + d, g[6][1][1]
    return [g, *P[1:]]
def under(P): bar, leg = P; at = bar[2][1][0], leg[0][0][1]; return [bar, [[at, *leg[0][1:]], *leg[1:-1], [leg[-1][0], at]]]
def bare(c, w, P, k): P = black.kept(leaned(P, *pens(c, w), wide=k), P); P = flush(P) if c == '5' and w < 900 else under(P) if c == '7' and w < 900 else P; return black.drawn(P, 8) if c in 'æœ' and w == 900 else P
@cache
def corners(c): return set() if c == '7' else {k for w in (100, 300, 400, 700, 880, 900) if any(pens(c, w)) for P in [upright(c, w)[0]] for k, *_ in black.tucks(bare(c, w, P, slim(c, w)), P)}
def bent(c, w):
    if w == 800: return halfway(SAME.get(c, c))
    c = SAME.get(c, c); P, wide = upright(c, w); k = slim(c, w)
    return (black.tucked(bare(c, w, P, k), P, corners(c), not any(pens(c, w))), wide * k) if italic.ON and italic.leans(c) else ((moved(P, 65), wide) if w < 1000 else (moved(P, 88), wide + 48)) if italic.ON and c in '‘“' else (P, wide)
def pole(w): a, b = signs.rows(plain('l', w)[0], 300, 400); return b - a
def upright(c, w):
    P, wide = raw(c, w)
    if not black.heavy(w) or len(c) == 1 and ord(c) in LOOSE and not dots(c): return P, wide
    if c == 'Q': P = black.tailed(P, w)
    if w == 900 and normalize('NFD', c)[0] in 'yуУ': g = P[1]; (x, y), (u, v) = g[1]; q = u + (x - u) * 4 / (y - v), v + 4; P = [P[0], [g[0], [g[1][0], q], [q, g[2][1]], *g[3:]], *P[2:]]
    if c == 'Ŋ' and w == 1000: P = P[:3] + [[[(x, 0 if -60 < y < 5 else y) for x, y in e] for e in g] for g in P[3:]]
    if c in 'Ыы': a, b = signs.size(P[:-1])[1], signs.size(P[-1:])[0]; d = a + {900: 80, 1000: 32}[w] - b; P, wide = P[:-1] + moved(P[-1:], d), wide + d
    if dots(c) or c in black.WIDE: P, wide = black.block(c, w, P, wide, dots(c), pole(w))
    if c == '″': d = max(abs(e[0][0] - e[1][0]) for e in P[0] if abs(e[0][1] - e[1][1]) < .01) + black.STEP[w]; l = min(range(2), key=lambda i: signs.size([P[i]])[0]); far = signs.size([P[1 - l]])[0]; P = [P[l] if i == l else moved([P[1 - l]], signs.size([P[l]])[0] + d - far)[0] for i in range(2)]; wide += signs.size([P[1 - l]])[0] - far
    if w == 1000 and P and c not in LEFT_ and not (len(c) == 1 and ord(c) in LOOSE) and not c.isdigit(): l, r = signs.size(P); P, wide = moved(P, 16 - l), r - l + 32
    return level(c, P, w) if c in signs.MATH else (P, wide)
def level(c, P, w): wide = upright('+', w)[1]; return moved(P, (wide - sum(signs.size(P))) / 2), wide
LEFT_ = '—_'
def raw(c, w):
    c = SAME.get(c, c)
    if len(c) == 1 and ord(c) in LOOSE: return loose(c, w)
    if c in LONE: P = loose(LONE[c], w)[0]; l, r = signs.size(P); side = Pen(max(w, 300)).z('44/34'); return moved(P, side - l), r - l + 2 * side
    if c in SMALL: P, wide = SMALL[c](w)
    else: P, wide = letter_(c, w); P = touched(c, P, w)
    if c == '↔': d = along(w, 0, 0, 0, 60, 110, 120, 150); P, wide = [[[(x + (d if x < 300 else 3 * d) - d, y) for x, y in e] for e in g] for g in P], wide + 2 * d
    if c in LIFTED: P = moved(P, 0, LIFTED[c])
    if c in signs.MATH and w < 900: return level(c, P, w)
    room = 0 if not c.isalnum() or c.isdigit() else ROOM.get(w, ROOM[400])[c.isupper()]; return moved(P, -room), wide - 2 * room
def shaped(c, w, more=0, air=0, still=False):
    P, wide = letter(c, w + more)
    if not wide: return P, 0
    if still and not P: return letter(c, w)
    if still: flat, wide = letter(c, w); return moved(P, (sum(signs.size(flat)) - sum(signs.size(P))) / 2), wide
    return moved(P, air), wide + 2 * air
