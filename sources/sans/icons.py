from mono.heights import SHORT
from math import acos, asin, cos, degrees, hypot, pi, radians, sin, tan

U = 710 / 18
FEATHER = .9
AIR = 1.5
RIGHT = 78 / U
STAGES = (100, 22, 1), (300, 62, 1), (400, 78, 1), (620, 122, 1.06), (800, 142, 1.29), (900, 154, 1.55), (1000, 176, 2.16)
PLUS = (100, 22, 1), (300, 61, 1), (400, 74, 1), (620, 112, 1.06), (800, 126, 1.29), (900, 138, 1.55), (1000, 160, 2.16)

def stage(w, stages=STAGES):
    for (a, *p), (b, *q) in zip(stages, stages[1:]):
        if w <= b: t = max(0, (w - a) / (b - a)); return tuple(x + (y - x) * t for x, y in zip(p, q))
    return stages[-1][1:]

def unit(a, b): d = hypot(b[0] - a[0], b[1] - a[1]); return (b[0] - a[0]) / d, (b[1] - a[1]) / d
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))

class Ink:
    def __init__(s, v, k=1, wide=1, shut=0): s.v, s.k, s.wide, s.shut, s.P = v, k, wide, shut, []
    def put(s, ring, hole=False):
        if (area([e[0] for e in ring]) > 0) == hole: ring = [e[::-1] for e in ring[::-1]]
        s.P.append([[tuple(p) for p in e] for e in ring])
    def at(s, x, y): return 12 + (x - 12) * s.k * s.wide, 12 + (y - 12) * s.k

    def full(s, *p, hole=False): s.put([(a, b) for a, b in zip(p, p[1:] + p[:1])], hole)
    def disc(s, x, y, r, hole=False): s.put(arc(x, y, r, 0, 360), hole)
    def dot(s, x, y, r): s.disc(*s.at(x, y), r)

    def line(s, *p, bend=0, shut=False, v=None, ends=(1, 1)): s.trace(way([s.at(*q) for q in p], bend * s.k, shut), shut, v, ends)
    def bend(s, x, y, r, a, b, n=0): return [tuple(s.at(*q) for q in e) for e in arc(x, y, r, a, b, n)]
    def bow(s, x, y, r, a, b, *then, ends=(1, 1), n=0): g = s.bend(x, y, r, a, b, n); p = [g[-1][-1], *(s.at(*q) for q in then)]; s.trace([*g, *zip(p, p[1:])], ends=ends)
    def ring(s, x, y, r): x, y = s.at(x, y); a, b = r * s.k * s.wide, r * s.k; h = s.v / 2; s.oval(x, y, a + h, b + h); s.oval(x, y, a - h, b - h, True)
    def oval(s, x, y, a, b, hole=False): s.put([tuple((x + (p - x) * a / b, q) for p, q in e) for e in arc(x, y, b, 0, 360)], hole)
    def trace(s, g, shut=False, v=None, ends=(0, 0)):
        h, sides = (v or s.v) / 2, []
        if not shut:
            u, w = unit(g[0][1], g[0][0]), unit(*g[-1][-2:]); first, last = g[0][0], g[-1][-1]
            if ends[0]: g = [((first[0] + u[0] * h, first[1] + u[1] * h), first), *g]
            if ends[1]: g = [*g, (last, (last[0] + w[0] * h, last[1] + w[1] * h))]
        n = len(g)
        for d in (h, -h):
            at = []
            for i in range(n + 1):
                a = unit(*g[i - 1][-2:]) if i or shut else None; b = unit(*g[i % n][:2]) if i < n or shut else None; a, b = a or b, b or a
                x, y = g[i % n][0] if i < n else g[-1][-1]; k = d / (1 + a[0] * b[0] + a[1] * b[1]); at.append((x - (a[1] + b[1]) * k, y + (a[0] + b[0]) * k))
            out = []
            for e, p, q in zip(g, at, at[1:]):
                if len(e) == 2: out.append((p, q)); continue
                k = [(q[i] - p[i]) / (e[3][i] - e[0][i]) for i in (0, 1)] if min(abs(e[1][i] - e[0][i]) for i in (0, 1)) < .001 and min(abs(e[3][i] - e[2][i]) for i in (0, 1)) < .001 else [hypot(q[0] - p[0], q[1] - p[1]) / hypot(e[3][0] - e[0][0], e[3][1] - e[0][1])] * 2
                out.append((p, *((m[0] + (c[0] - o[0]) * k[0], m[1] + (c[1] - o[1]) * k[1]) for m, o, c in ((p, e[0], e[1]), (q, e[3], e[2]))), q))
            sides.append(out)
        a, b = sides
        if shut: s.put(max(a, b, key=lambda r: abs(area([e[0] for e in r])))); s.put(min(a, b, key=lambda r: abs(area([e[0] for e in r]))), True)
        else: s.put([*a, (a[-1][-1], b[-1][-1]), *(e[::-1] for e in b[::-1]), (b[0][0], a[0][0])])

    def head(s, x, y, to, arm=7):
        (a, b), (c, d) = HEADS[to]; k = hypot(a, b); a, b, c, d = a / k, b / k, c / k, d / k; h = s.v / 2; L = arm * k * s.k + s.v; x, y = s.at(x, y); x, y = x - (a + c) * h, y - (b + d) * h; t = s.shut
        at = lambda p, q: (x + a * p + c * q, y + b * p + d * q); mix = lambda p, q: p + (q - p) * t; end, mid = mix(L, L - s.v), mix(s.v, L / 2)
        s.full(at(0, 0), at(L, 0), at(end, s.v), at(mid, mid), at(s.v, end), at(0, L))
    def arrow(s, *p, to='r', arm=7, bend=0): s.line(*p, bend=bend, ends=(1, 0)); s.head(*p[-1], to, arm)

HEADS = {'r': ((-1, -1), (-1, 1)), 'l': ((1, -1), (1, 1)), 'u': ((-1, 1), (1, 1)), 'd': ((-1, -1), (1, -1)), 'ur': ((-1, 0), (0, 1)), 'ul': ((1, 0), (0, 1)), 'dr': ((-1, 0), (0, -1))}

def arc(x, y, r, a, b, n=0):
    n = n or max(1, round(abs(b - a) / 90 + .49)); t = radians(b - a) / n; k = 4 / 3 * tan(t / 4); out = []
    for i in range(n):
        p, q = radians(a) + t * i, radians(a) + t * (i + 1); c, d, e, f = cos(p), sin(p), cos(q), sin(q)
        out.append(((x + r * c, y + r * d), (x + r * (c - k * d), y + r * (d + k * c)), (x + r * (e + k * f), y + r * (f - k * e)), (x + r * e, y + r * f)))
    return out

def way(p, bend, shut):
    if shut: p = [*p, p[0]]
    if not bend: return list(zip(p, p[1:]))
    out, last = [], p[0]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = unit(b, a), unit(b, c); q, r = (b[0] + u[0] * bend, b[1] + u[1] * bend), (b[0] + w[0] * bend, b[1] + w[1] * bend); k = 1 - .5522847
        out += [(last, q)] * (hypot(q[0] - last[0], q[1] - last[1]) > .01) + [(q, (b[0] + u[0] * bend * k, b[1] + u[1] * bend * k), (b[0] + w[0] * bend * k, b[1] + w[1] * bend * k), r)]; last = r
    return [*out, (last, p[-1])]

SIGNS, MATHS = {}, set('×~≈≅∞∝√')
def on(signs, most=9, wide=.5, grid=FEATHER):
    def keep(f):
        for c in signs: SIGNS[c] = f, most, wide, grid
        return f
    return keep
TURNS = {'x': lambda x, y: (24 - x, y), 'y': lambda x, y: (x, 24 - y), 'left': lambda x, y: (y, 24 - x), 'right': lambda x, y: (24 - y, x)}
def turned(c, of, how, wide=None):
    f, most, own, grid = SIGNS[of]
    def draw(s): f(s); s.P = [[tuple(TURNS[how](*p) for p in e) for e in g] for g in s.P]; s.P = [[e[::-1] for e in g[::-1]] for g in s.P] if how in 'xy' else s.P
    on(c, most, own if wide is None else wide, grid)(draw)
def cross(s, r, x=12, v=None):
    for k in (1, -1): s.line((x - r, 12 - r * k), (x + r, 12 + r * k), v=v)
def more(s): return max(0, s.v - RIGHT)

on('→', wide=.7)(lambda s: s.arrow((5, 12), (19, 12)))
turned('←', '→', 'x'); turned('↑', '→', 'left', 0); turned('↓', '→', 'right', 0); SIGNS |= {c: SIGNS[of] for c, of in SHORT.items()}
@on('↔', wide=.7)
def _(s): s.line((2, 12), (22, 12), ends=(0, 0)); s.head(22, 12, 'r', 4); s.head(2, 12, 'l', 4)
turned('↕', '↔', 'left', 0)
on('↗', wide=0)(lambda s: s.arrow((7, 17), (17, 7), to='ur', arm=10))
turned('↖', '↗', 'x'); turned('↘', '↗', 'y'); turned('↙', '↖', 'y')
@on('⇥', wide=.7)
def _(s): s.arrow((3, 12), (17 - 1.7 * more(s) / s.wide, 12), arm=6); s.line((21, 5), (21, 19))
turned('⇤', '⇥', 'x'); turned('⤓', '⇥', 'right', 0)
@on('⇒', 3.4, .7)
def _(s): [s.line((3, y), (18, y), ends=(1, 0)) for y in (9 - .3 * more(s), 15 + .3 * more(s))]; s.head(21, 12, 'r', 8)
turned('⇐', '⇒', 'x')
@on('⇔', 3.4, .7)
def _(s): [s.line((4, y), (20, y), ends=(0, 0)) for y in (9 - .3 * more(s), 15 + .3 * more(s))]; s.head(23, 12, 'r', 8); s.head(1, 12, 'l', 8)
on('↪', 4, .7)(lambda s: s.arrow((13, 20), (4, 20), (4, 9), (20, 9), arm=5, bend=5.5))
turned('↩', '↪', 'x')
on('↳', 4, .7)(lambda s: s.arrow((4, 4), (4, 15), (20, 15), arm=5, bend=4))
turned('↵⏎', '↳', 'x'); turned('↱', '↳', 'y'); turned('↰', '↵', 'y')
on('↴', 4, .7)(lambda s: s.arrow((4, 4), (15, 4), (15, 20), to='d', arm=5, bend=4))
@on('↻')
def _(s): s.bow(12, 12, 9, 19.5 + 13 * more(s), 315, (23, 10), ends=(1, 0), n=4); s.head(23, 10, 'dr', 6 + 1.1 * more(s))
turned('↺', '↻', 'x')
@on('⎋', 3.4, 0)
def _(s): a = 17 * more(s); s.bow(13.6, 13.6, 7.8, 282 + a, 528 - a, n=3); s.line((13.6, 13.6), (3, 3), ends=(1, 0)); s.head(3, 3, 'ul', 6 + .9 * more(s))
@on('⇧', 3, 0)
def _(s): s.line((12, 4), (20, 12), (15.8, 12), (15.8, 20), (8.2, 20), (8.2, 12), (4, 12), shut=True)
@on('⇪', 2.6, 0)
def _(s): s.line((12, 3.8), (20, 11.8), (15.8, 11.8), (15.8, 16), (8.2, 16), (8.2, 11.8), (4, 11.8), shut=True); s.line((8.2, 20.4), (15.8, 20.4))

on('⌃', wide=.3)(lambda s: s.line((6, 15), (12, 9), (18, 15)))
@on('⌘', 2.8, .35)
def _(s):
    for x, y, a in ((6, 6, 0), (18, 6, 90), (18, 18, 180), (6, 18, 270)): s.bow(x, y, 3, a + 90, a + 360, ends=(0, 0))
    for d in (9, 15): s.line((d, 5.7), (d, 18.3), ends=(0, 0)); s.line((5.7, d), (18.3, d), ends=(0, 0))
@on('⌥', 3.4)
def _(s): s.line((3, 4), (9, 4), (15, 20), (21, 20)); s.line((14 + 1.4 * more(s), 4), (21, 4))
@on('⌫', 2.9)
def _(s): s.line((23, 4), (8, 4), (1, 12), (8, 20), (23, 20), shut=True); cross(s, 3.6, 14.6, min(s.v, 2.4))
turned('⌦', '⌫', 'x')
on('␣', 3.4, .7)(lambda s: s.line((2, 15), (2, 19), (22, 19), (22, 15)))
@on('⌕', 4)
def _(s): s.ring(11, 11, 8); s.line((16.65, 16.65), (21, 21), ends=(0, 1))
@on('⧉', 2.9, .4)
def _(s): s.line((9, 9), (22, 9), (22, 22), (9, 22), shut=True); s.line((5, 15), (2, 15), (2, 2), (15, 2), (15, 5))
@on('✎', 2.5, 0)
def _(s): s.line((17.6, 2.4), (20.6, 5.4), (7, 19), (3, 20), (4, 16), shut=True); s.line((12, 20), (21, 20))

on('☐', 3.2, 0)(lambda s: s.line((3, 3), (21, 3), (21, 21), (3, 21), shut=True))
@on('☑', 2.9, 0)
def _(s): s.line((16, 3), (3, 3), (3, 21), (21, 21), (21, 12)); s.line((9, 11), (12, 14), (22, 4))
@on('☒', 2.8, 0)
def _(s): SIGNS['☐'][0](s); cross(s, 4)
for c, k in ('✓', 1), ('✔', 1.7): on(c)(lambda s, k=k: s.line((20, 6), (9, 17), (4, 12), v=min(s.v * k, max(s.v, 4.8))))
for c, k in ('✕✗', 1), ('✖✘', 1.7): on(c)(lambda s, k=k: cross(s, 6, v=min(s.v * k, max(s.v, 4.8))))

def figure(p):
    def draw(s):
        n, sense, q = len(p), area(p) > 0, []
        for i, (x, y) in enumerate(p): a, b = unit(p[i - 1], p[i]), unit(p[i], p[(i + 1) % n]); k = s.v / 2 / (1 + a[0] * b[0] + a[1] * b[1]) * (1 if sense else -1); q.append((x - (a[1] + b[1]) * k, y + (a[0] + b[0]) * k))
        s.trace(way(q, 0, True), True)
    return draw
def both(full, open_, p, most): on(full, 9, 0)(lambda s: s.full(*p)); on(open_, most, 0)(figure(p))
def box(r): return (12 - r, 12 - r), (12 + r, 12 - r), (12 + r, 12 + r), (12 - r, 12 + r)
def lozenge(w, h): return (12, 12 - h), (12 + w, 12), (12, 12 + h), (12 - w, 12)
def three(r, low): return tuple((12 + r * sin(radians(a)), 12 + low - r * cos(radians(a))) for a in (0, 120, 240))
def star(r, inner, y): return tuple((12 + d * sin(radians(36 * i)), y - d * cos(radians(36 * i))) for i, d in enumerate((r, r * inner) * 5))
both('■', '□', box(7), 3); both('▪', '▫', box(3.6), 2.1); both('◆', '◇', lozenge(9, 9), 2.8); both('', '◊', lozenge(5.6, 9), 2.6); both('▲', '△', three(10.2, 2.1), 2.6); on('▴', 9, 0)(lambda s: s.full(*three(5.6, 1.1))); both('★', '☆', star(10.2, .486, 13), 2.1)
for a, b, c, d in ('▲▶▼◀', '△▷▽◁', '▴▸▾◂'): turned(b, a, 'right'); turned(c, a, 'y'); turned(d, a, 'left')
def hung(half, x=0, y=0): return tuple((12 + (x + p) / U, 12 - (30 + y + q) / U) for p, q in ((0, half), (half, 0), (0, -half), (-half, 0)))
@on('❖', 9, 0)
def _(s): [s.full(*hung(154, *p)) for p in ((0, 201), (201, 0), (0, -201), (-201, 0))]
on('⬥', 9, 0)(lambda s: s.full(*hung(250)))
@on('⬦', 2.8, 0)
def _(s): s.v *= .9; figure(hung(272))(s)
on('●', 9, 0)(lambda s: s.disc(12, 12, 7.6))
@on('○', 3.4, 0)
def _(s): s.disc(12, 12, 7.6); s.disc(12, 12, 7.6 - s.v, True)
@on('◦', 2.1, 0)
def _(s): s.disc(12, 12, 3.8); s.disc(12, 12, 3.8 - s.v, True)
def heart(s, v): p, q = s.at(12, 5.67), s.at(12, 21.23); a, b = s.bend(7.05, 8.5, 5.5, 135, 315), s.bend(16.95, 8.5, 5.5, 225, 405); s.trace([*a, (a[-1][-1], p), (p, b[0][0]), *b, (b[-1][-1], q), (q, a[0][0])], True, v)
on('♡', 2.5, 0)(lambda s: heart(s, s.v))
@on('♥', 9, 0)
def _(s): heart(s, RIGHT); s.P.pop()
@on('♪', 3, .2)
def _(s): s.ring(8, 18, 4); s.line((12, 18), (12, 2), (19, 6), ends=(0, 1))
@on('☼', 2.7, 0)
def _(s):
    s.ring(12, 12, 4)
    for i in range(8): c, d = cos(pi / 4 * i), sin(pi / 4 * i); s.line((12 + 8 * c, 12 + 8 * d), (12 + 10 * c, 12 + 10 * d))
@on('☾', 2.5, 0)
def _(s):
    R, r, d = 9 * s.k, 7 * s.k, 6.84 * s.k; x, y = s.at(12, 12); q = d / 2 ** .5
    for h, hole in ((s.v / 2, False), (-s.v / 2, True)): A, B = R + h, r - h; a = degrees(acos((A * A + d * d - B * B) / (2 * A * d))); b = degrees(acos((B * B + d * d - A * A) / (2 * B * d))); s.put([*arc(x, y, A, a - 45, 315 - a, 4), *arc(x + q, y - q, B, 135 + b, 135 - b, 3)], hole)
def small(s): return FEATHER + min(s.v, RIGHT) / 2 + .15 * more(s)
@on('⋯')
def _(s): [s.dot(x, 12, small(s)) for x in (5, 12, 19)]
@on('⋮', wide=0)
def _(s): [s.dot(12, y, small(s)) for y in (5, 12, 19)]

on('×', grid=1)(lambda s: cross(s, 3.5))
def wave(s, W=2.55, river=0, sides=(0,), y=12, steep=44):
    W *= s.wide; r = W / sin(radians(steep)); d = r * cos(radians(steep)); h, y = s.v / 2, 12 + (y - 12) * s.k
    for side in sides:
        far = side * (s.v + river) / 2; a, b = ([*arc(12 - W, y + d, r + e, 270 - steep, 270 + steep, 2), *arc(12 + W, y - d, r - e, 90 + steep, 90 - steep, 2)] for e in (far + h, far - h))
        s.put([*a, (a[-1][-1], b[-1][-1]), *(e[::-1] for e in b[::-1]), (b[0][0], a[0][0])])
on('~', wide=1, grid=1)(wave)
@on('≈', 9, 1, 1)
def _(s): s.v = min(s.v, .3 + .7 * s.v); river = .9 + .3 * min(s.v, 1.4); wave(s, max(2.72, (s.v + river / 2 + 2.1) * sin(radians(44)) / s.wide), river, (1, -1))
@on('≅', 2.4, 1, 1)
def _(s): wave(s, y=6.9, steep=40); [s.line((6.5, y), (17.5, y), ends=(0, 0)) for y in (12.3, 16.5)]
R = 3.6
@on('∞', 3.6, .6, 1)
def _(s): c, d = R * 2 ** .5, R / 2 ** .5; g = [((0, 0), (d, -d)), *arc(c, 0, R, 225, 495), ((d, d), (-d, -d)), *arc(-c, 0, R, 315, 45), ((-d, d), (0, 0))]; s.trace([tuple(s.at(12 + x, 12 + y) for x, y in e) for e in g])
@on('∝', 3.6, .6, 1)
def _(s): c, d = R * 2 ** .5, R / 2 ** .5; g = [*arc(c, 0, R, 272, 225), ((d, -d), (-d, d)), *arc(-c, 0, R, 45, 315), ((-d, -d), (d, d)), *arc(c, 0, R, 135, 88)]; s.trace([tuple(s.at(12 + x, 12 + y) for x, y in e) for e in g])
@on('¤', 3, .3, 1)
def _(s):
    s.ring(12, 12, 4.1)
    for x in (-1, 1):
        for y in (-1, 1): s.line((12 + 2.95 * x, 12 + 2.95 * y), (12 + 6 * x, 12 + 6 * y), ends=(0, 0))
def leg(s, a, b): (x, y), (u, v) = s.at(*a), s.at(*b); h = s.v / 2 * hypot(u - x, v - y) / abs(v - y); s.full((x - h, y), (x + h, y), (u + h, v), (u - h, v))
@on('√', 4, .6, 1)
def _(s): h = s.v / 2; leg(s, (6.6, 12), (9.7, 21)); leg(s, (9.7, 21), (14.6, 3)); s.line((3.2, 12 + h / s.k), (6.8, 12 + h / s.k), ends=(0, 0)); s.line((14.4, 3 + h / s.k), (21, 3 + h / s.k), ends=(0, 0))
@on('₪', 3.4, .9, 1)
def _(s): s.line((4.2, 21), (4.2, 4), (14, 4), (14, 15.4), ends=(0, 0)); s.line((9.1, 8.6), (9.1, 20), (18.9, 20), (18.9, 3), ends=(0, 0))
@on('₾', 3.6, .7, 1)
def _(s): s.bow(12, 12.9, 7.1, 360, 90, (19.6, 20), ends=(0, 0)); [s.line((12 + d, 3), (12 + d, 11), ends=(0, 0)) for d in (-2.2, 2.2)]

def draw(c, w):
    f, most, own, grid = SIGNS[c]; v, k = stage(w, PLUS if c in MATHS else STAGES); v = min(v / U, most); k = 1 if c == '×' and w <= 620 else k; shut = max(0, min(1, (w - 700) / 100)); k = 1 + (k - 1) * own
    def made(v, size, wide=1, shut=0): s = Ink(v, grid * size, wide, shut); f(s); return s
    def tall(s): y = [y for g in s.P for e in g for _, y in e]; return max(y) - min(y)
    aim, size = max(18.2, tall(made(min(RIGHT, most), 1))), 1
    for _ in range(5): size = min(1, size * (1 - (tall(made(v, size, k, shut)) - aim) / aim))
    s = made(v, size, k, shut); xs = [x for g in s.P for e in g for x, _ in e]; a, b = min(xs), max(xs); side = AIR * (.7 if b - a < 9 else 1) * k ** .5
    return [[[((x - a + side) * U, 355 + (12 - y) * U) for x, y in e] for e in g] for g in s.P], (b - a + 2 * side) * U
