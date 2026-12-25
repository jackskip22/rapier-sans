from math import cos, hypot, radians, sin, tan
from unicodedata import normalize
from mono.flow import flow
from mono.letters import Pen, draw
from mono.rules import EMPTY

CAP, LOW, DEEP, OVER, WAIST = 710, 530, -152, 6, 370
HIGH_, LOW_ = CAP + 8, -8
O_LOW, O_CAP, BOWL, ARCH = 488, 652, 488, 440
ELBOW, STOP, ROUND = (112, 122), 160, .6
PACE = LOW / O_LOW
UP, FALL = 79, 101
turn = lambda n: tan(radians(11 * n))
TILT = turn(2)
STRAIGHT, CURVED, SLOPED = (74, 60), (46, 36), (20, 12)

LOOK = True
G = {}
def on(signs, left=STRAIGHT, right=None):
    def keep(f):
        for c in signs: G[c] = f, left, left if right is None else right
        return f
    return keep

def bar(s, a, b, y, f=1): s.box(a, y - s.B * f / 2, b, y + s.B * f / 2)
def post(s, x, a, b, f=1): s.box(x - s.V * f / 2, a, x + s.V * f / 2, b)
def across(s, dx, dy, f=1): return s.thick((0, 0), (dx, dy), f) * hypot(dx, dy) / abs(dy)
def upright(s, dx, dy, f=1): return s.thick((0, 0), (dx, dy), f) * hypot(dx, dy) / abs(dx)
def ends(s): return s.V / 2, s.B / 2
def quarter(a, b, k=ROUND): return [a, (a[0], a[1] + (b[1] - a[1]) * k), (b[0] - (b[0] - a[0]) * k, b[1]), b]
back = lambda c: c[::-1]
def flip(s, wide): s.P[:] = [[tuple((wide - x, y) for x, y in k)[::-1] for k in p][::-1] for p in s.P]
def spun(s, wide, tall): s.P[:] = [[tuple((wide - x, tall - y) for x, y in k) for k in p] for p in s.P]

def split(c, t):
    a = [c]
    while len(a[-1]) > 1: a.append([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a[-1], a[-1][1:])])
    return [x[0] for x in a], [x[-1] for x in a[::-1]]
def till(c, y):
    lo, hi = (0, 1) if c[0][1] < c[-1][1] else (1, 0)
    for _ in range(40): t = (lo + hi) / 2; lo, hi = (t, hi) if split(c, t)[0][-1][1] < y else (lo, t)
    return split(c, lo)
def oval(l, r, lo, hi, k=ROUND): m, y = (l + r) / 2, (lo + hi) / 2; q = lambda x, t: quarter((x, y), (m, t), k); return [q(r, hi), back(q(l, hi)), q(l, lo), back(q(r, lo))]
def shut(s, sides): out, into = sides; into = [back(c) for c in into[::-1]]; s.put([*out, [out[-1][-1], into[0][0]], *into, [into[-1][-1], out[0][0]]])
def whole(s, l, r, lo, hi, k=ROUND): s.put(oval(l, r, lo, hi, k)); s.put(oval(l + s.V, r - s.V, lo + s.B, hi - s.B, k), True)
def bitten(s, l, r, lo, hi, up, down, k=ROUND):
    sides = []
    for o in (oval(l, r, lo, hi, k), oval(l + s.V, r - s.V, lo + s.B, hi - s.B, k)):
        first = [till(o[0], up)[1]] if up > o[0][0][1] else [till(o[3], up)[1], o[0]]; sides.append([*first, o[1], o[2], o[3] if down is None else till(o[3], down)[0]])
    shut(s, sides)
def lobe(s, l, r, lo, hi, m, k=ROUND):
    V, B = s.V, s.B; y = (lo + hi) / 2; q = lambda x, t: quarter((x, y), (m, t), k)
    s.put([[(l, hi), (m, hi)], back(q(r, hi)), q(r, lo), [(m, lo), (l, lo)], [(l, lo), (l, lo + B)], [(l, lo + B), (m, lo + B)], back(q(r - V, lo + B)), q(r - V, hi - B), [(m, hi - B), (l, hi - B)], [(l, hi - B), (l, hi)]])
def stand(s, l, r, top, low=0):
    V, B = s.V, s.B; m = (l + r) / 2; y = top - (r - m) * PACE; q = lambda x, t: quarter((x, y), (m, t))
    s.put([[(l + V, y), (l, y)], q(l, top), back(q(r, top)), [(r, y), (r, low)], [(r, low), (r - V, low)], [(r - V, low), (r - V, y)], q(r - V, top - B), back(q(l + V, top - B))])
def cup(s, l, r, lo, hi, stop=None):
    sides = []
    for a, b, c in ((l, r, lo), (l + s.V, r - s.V, lo + s.B)): y = lo + (r - l) / 2 * PACE; near, far = quarter((b, y), ((a + b) / 2, c)), back(quarter((a, y), ((a + b) / 2, c))); sides.append([[(b, hi), (b, y)], near, far if stop is None else till(far, stop)[0], *([[(a, y), (a, hi)]] if stop is None else [])])
    shut(s, sides)
def lean(s, slope, y0, y1, f=1): w = across(s, slope, 1, f); far = abs(y1 - y0) * slope; m = far + w / 2 - w * .06; s.slant(w / 2, y0, m - w * .06, y1, f); s.slant(2 * m - w / 2, y0, m + w * .06, y1, f); return m, w
def zigzag(s, slope, tall, f):
    w = across(s, slope, 1, f); d = slope * tall; g = w * .07; x = w / 2
    for a, b, y0, y1 in ((0, d - g, tall, 0), (2 * d - 2 * g, d, tall, 0), (2 * d - 2 * g, 3 * d - 4 * g, tall, 0), (4 * d - 4 * g, 3 * d - 3 * g, tall, 0)): s.slant(x + a, y0, x + b, y1, f)

def o_(s, z, c): whole(s, 0, O_LOW, -OVER, LOW + OVER)
def e_(s, z, c): y = round(z(278, 275) - s.B / 2); bitten(s, 0, O_LOW, -OVER, LOW + OVER, y, z(160, 162)); s.box(s.V / 2, y, O_LOW - s.V / 2, y + s.B)
def b_(s, z, c): s.box(0, 0 if c == 'b' else DEEP, s.V, CAP if c == 'b' else LOW); whole(s, 0, BOWL, 0, LOW)
def d_(s, z, c): b_(s, z, 'b' if c == 'd' else 'p'); flip(s, BOWL)
def n_(s, z, c): s.box(0, 0, s.V, CAP if c == 'h' else LOW); stand(s, 0, ARCH, LOW)
def u_(s, z, c): n_(s, z, 'n'); spun(s, ARCH, LOW)
@on('m', STRAIGHT, (68, 56))
def m_(s, z, c):
    keep = s.B; s.B *= z(1, .93); step = z(312, 322); s.box(0, 0, s.V, LOW)
    for x in (0, step): stand(s, x, x + step + s.V, LOW)
    s.B = keep
@on('r', STRAIGHT, (16, 10))
def r_(s, z, c):
    y, m, arm = LOW - s.B - z(188, 172), s.V + z(168, 154), z(338, 362); s.box(0, 0, s.V, LOW)
    s.put([[(0, y), (0, y + 1)], quarter((0, y + 1), (m, LOW)), [(m, LOW), (arm, LOW)], [(arm, LOW), (arm, LOW - s.B)], [(arm, LOW - s.B), (m, LOW - s.B)], back(quarter((s.V, y), (m, LOW - s.B))), [(s.V, y), (0, y)]])
@on('l', STRAIGHT, (22, 16))
def l_(s, z, c): v, b = ends(s); e = z(*ELBOW); s.run([(v, CAP, -90), (v, b + e, -90), (v + e, b, 0), (z(190, 214), b, 0)])
@on('t', (14, 8), (22, 16))
def t_(s, z, c): v, b = ends(s); x, e, far = z(92, 78) + v, z(*ELBOW), z(300, 316); s.run([(x, 690, -90), (x, b + e, -90), (x + e, b, 0), (far, b, 0)]); bar(s, 0, far - 4, LOW - b)
@on('f', (14, 8), (6, 2))
def f_(s, z, c): v, b = ends(s); x, e, far = z(92, 78) + v, z(*ELBOW), z(302, 318); s.run([(x, 0, 90), (x, CAP - b - e, 90), (x + e, CAP - b, 0), (far, CAP - b, 0)]); bar(s, 0, far - 14, LOW - b)
def drop(s, z, x): s.gem(x, CAP, 60)
@on('iı')
def i_(s, z, c):
    s.box(0, 0, s.V, LOW)
    if c == 'i': drop(s, z, s.V / 2)
@on('jȷ', (-34, -40), STRAIGHT)
def j_(s, z, c):
    v, b = ends(s); e, far = z(*ELBOW), z(66, 76); x = far + e; s.run([(x, LOW, -90), (x, DEEP + b + e, -90), (x - e, DEEP + b, 180), (0, DEEP + b, 180)])
    if c == 'j': drop(s, z, x)
def fork(s, tall, slope, top, foot, f):
    V = s.V; w = across(s, slope, 1, f); b = top - w / 2; low = tall - (b - V) / slope; d = (foot - w / 2 - V - low * slope) / 2
    a, y = V - 8, low - 8 / slope; h = upright(s, b - a, tall - y, f); t = across(s, b - a, tall - y, f); s.poly([(a, y - h / 2), (b + t / 2, tall), (b - t / 2, tall), (a, y + h / 2)]); s.slant(V + d, low + d / slope, foot - w / 2, 0, f)
@on('k', STRAIGHT, SLOPED)
def k_(s, z, c): s.box(0, 0, s.V, CAP); fork(s, LOW, turn(4), z(442, 468), z(456, 484), z(1, .92))
@on('w', SLOPED)
def w_(s, z, c): zigzag(s, turn(1.5), LOW, z(.96, .86))
def zed(s, wide, tall):
    w = s.V
    for _ in range(8): w = across(s, wide - w, tall - 2 * s.B)
    bar(s, 0, wide, tall - s.B / 2); bar(s, 0, wide, s.B / 2); s.slant(w / 2, s.B - 1, wide - w / 2, tall - s.B + 1)


@on('O', (50, 40))
def O_(s, z, c): whole(s, 0, O_CAP, LOW_, HIGH_)
@on('Q', (50, 40))
def Q_(s, z, c): O_(s, z, c); w = s.V * 1.04; x, d = O_CAP / 2 + 52, 300 * TILT; s.poly([(x - w / 2, 212), (x + w / 2, 212), (x + w / 2 + d, -88), (x - w / 2 + d, -88)])
@on('C', (50, 40), (38, 30))
def C_(s, z, c): bitten(s, 0, O_CAP, LOW_, HIGH_, z(490, 488), z(220, 222))
@on('G', (50, 40), STRAIGHT)
def G_(s, z, c): r, y = O_CAP - 12, HIGH_ / 2 - s.B; bitten(s, 0, r, LOW_, HIGH_, z(490, 488), None); s.box(r - s.V, 0, r, y + s.B); s.box(z(350, 340), y, r, y + s.B)
@on('D', STRAIGHT, (50, 40))
def D_(s, z, c): s.box(0, 0, s.V, CAP); lobe(s, 0, z(572, 584), 0, CAP, z(250, 262))
@on('H')
def H_(s, z, c): r = z(520, 536); s.box(0, 0, s.V, CAP); s.box(r - s.V, 0, r, CAP); bar(s, 0, r, WAIST)
@on('N')
def N_(s, z, c):
    r = z(532, 552); w = s.V; s.box(0, 0, s.V, CAP); s.box(r - s.V, 0, r, CAP)
    for _ in range(8): w = across(s, r - w, CAP)
    s.slant(w / 2, CAP, r - w / 2, 0)
@on('M')
def M_(s, z, c):
    f = z(1, .9); w = across(s, TILT, 1, f); deep = z(0, 60); far = (CAP - deep) * TILT; r = 2 * far + w; s.slant(w / 2, CAP, w / 2 + far, deep, f); s.slant(r - w / 2, CAP, r - w / 2 - far, deep, f); s.box(0, 0, s.V, CAP); s.box(r - s.V, 0, r, CAP)
@on('I')
def I_(s, z, c): s.box(0, 0, s.V, CAP)
def E_(s, z, c):
    r = {'E': z(448, 462), 'F': z(436, 450), 'L': z(420, 440)}[c]; s.box(0, 0, s.V, CAP)
    if c != 'L': bar(s, 0, r, CAP - s.B / 2); bar(s, 0, r - 24, WAIST)
    if c != 'F': bar(s, 0, r, s.B / 2)
@on('T', (24, 16))
def T_(s, z, c): r = z(552, 568); bar(s, 0, r, CAP - s.B / 2); post(s, r / 2, 0, CAP)
@on('U', (68, 56))
def U_(s, z, c): cup(s, 0, z(512, 532), LOW_, CAP)
@on('A', SLOPED)
def A_(s, z, c): m, w = lean(s, TILT, 0, CAP); y = z(222, 214); x = w / 2 + (m - w / 2) * y / CAP; bar(s, x, 2 * m - x, y)
@on('V', SLOPED)
def V_(s, z, c): lean(s, TILT, CAP, 0)
@on('W', SLOPED)
def W_(s, z, c): zigzag(s, turn(1.5), CAP, z(.97, .88))
@on('X', SLOPED)
def X_(s, z, c):
    w = s.V; wide = z(584, 622)
    for _ in range(8): w = across(s, wide - w - 14, CAP)
    s.slant(w / 2, 0, wide - w / 2 - 14, CAP); s.slant(wide - w / 2, 0, w / 2 + 14, CAP)
@on('Y', SLOPED)
def Y_(s, z, c):
    y, t = z(292, 286), turn(2.75); w = across(s, t, 1); m = w + t * (CAP - y) - (w - s.V / 2); k = 1 / t; e = m - s.V / 2 - t * (CAP - y)
    for f in (lambda x: x - e, lambda x: 2 * m - x - e): s.poly([(f(a), b) for a, b in ((e, CAP), (e + w, CAP), (m, CAP - (m - e - w) * k), (m, y - 1), (m - s.V / 2, y - 1), (m - s.V / 2, y))])
    post(s, m - e, 0, y)
@on('Z', (40, 30))
def Z_(s, z, c): zed(s, z(532, 556), CAP)
@on('K', STRAIGHT, SLOPED)
def K_(s, z, c): s.box(0, 0, s.V, CAP); fork(s, CAP, turn(3.75), z(532, 562), z(556, 588), 1)

def slash(s, x0, y0, x1, y1, f=.8): s.slant(x0, y0, x1, y1, f)
def moved(s, dx, f, *a): n = len(s.P); f(s, *a); s.P[n:] = shifted(s.P[n:], dx)
def eye(s, z, x): moved(s, x, e_, z, 'e')
@on('œ', CURVED, (42, 32))
def oe(s, z, c): o_(s, z, c); eye(s, z, O_LOW - s.V)
@on('æ', (42, 32), (42, 32))
def ae(s, z, c):
    v, b = ends(s); n = z(414, 430); eye(s, z, n - v)
    flow(s, [(z(54, 72), 396, UP), (None, LOW + OVER - b, 0), (n + 4, z(330, 336), -90)], (1, 0)); flow(s, [(n + 4, z(306, 304), 180), (z(180, 186), z(300, 298), 180), (v, None, -90), (None, b - OVER, 0), (n + 4, z(200, 206), 90)])
@on('Œ', (50, 40), (40, 30))
def OE(s, z, c):
    x = z(430, 440); n = len(s.P); O_(s, z, 'O'); s.P[n:] = []; k = s.B; q = lambda i, t: quarter((i, CAP / 2), (O_CAP / 2, t)); d = O_CAP / 2
    s.put([back(q(0, CAP)), q(0, 0), [(d, 0), (x + s.V, 0)], [(x + s.V, 0), (x + s.V, CAP)], [(x + s.V, CAP), (d, CAP)]]); s.put([back(q(s.V, CAP - k)), q(s.V, k), [(d, k), (x, k)], [(x, k), (x, CAP - k)], [(x, CAP - k), (d, CAP - k)]], True); moved(s, x, E_, z, 'E')
@on('Æ', SLOPED, (40, 30))
def AE(s, z, c):
    x = z(396, 420); w = across(s, TILT, 1); far = CAP * TILT; s.poly([(x - far - z(0, 20), 0), (x - far - z(0, 20) + w, 0), (x + w * .6, CAP), (x - w * .4, CAP)]); moved(s, x, E_, z, 'E'); y = z(222, 214); bar(s, x - far + w / 2 + y * TILT, x + 4, y); s.box(x - w * .4, CAP - s.B, x + s.V, CAP)
@on('ß', STRAIGHT, CURVED)
def sharp(s, z, c):
    v, b = ends(s); r, R, w = z(414, 438), z(452, 478), 392
    s.run([(v, 0, 90), (v, CAP + 4 - b - z(172, 170), 90), (v + z(166, 172), CAP + 4 - b, 0)]); flow(s, [(v + z(160, 166), CAP + 4 - b, 0), (r - v, None, -90), (z(238, 244), w, 180)]); s.box(z(196, 200), w - b, z(244, 250), w + b)
    flow(s, [(z(238, 244), w, 0), (R - v, None, -90), (z(190, 200), b, 180)])
@on('ð', CURVED, CURVED)
def eth(s, z, c): v, b = ends(s); whole(s, 0, O_LOW, -OVER, 474); flow(s, [(O_LOW - v, 240, 90), (z(330, 330), 560, 132), (z(132, 128), CAP - b, 158)]); s.slant(z(148, 140), 524, z(398, 408), 684, .8) if 0 else s.poly([(z(140, 132), 548), (z(414, 424), 664), (z(414, 424), 664 + s.B * .9), (z(140, 132), 548 + s.B * .9)])
@on('ŋ', STRAIGHT, (68, 56))
def eng(s, z, c): n_(s, z, 'n'); v, b = ends(s); e = z(*ELBOW); x = ARCH - v; s.run([(x, 90, -90), (x, DEEP + b + e, -90), (x - e, DEEP + b, 180), (x - e - z(56, 60), DEEP + b, 180)])
@on('þ', STRAIGHT, CURVED)
def thorn(s, z, c): s.box(0, DEEP, s.V, CAP); whole(s, 0, BOWL, 0, LOW)
@on('Þ', STRAIGHT, (44, 34))
def Thorn(s, z, c): s.box(0, 0, s.V, CAP); r = z(476, 494); lo, hi = 142, 142 + 384 + s.B; lobe(s, 0, r, lo, hi - 0, r - (hi - lo) * O_LOW / 2 / LOW * 1.1)
@on('Đ', (10, 6), (50, 40))
def Dbar(s, z, c): moved(s, 64, D_, z, 'D'); bar(s, 0, z(300, 320), WAIST, .92)
@on('Ð', (10, 6), (50, 40))
def Eth(s, z, c): Dbar(s, z, c)
@on('đ', CURVED, (18, 12))
def dbar(s, z, c): d_(s, z, 'd'); bar(s, z(232, 226), BOWL + 58, 612, .86)
@on('ħ', (18, 12), (68, 56))
def hbar(s, z, c): moved(s, 56, n_, z, 'h'); bar(s, 0, z(296, 318), 612, .86)
@on('Ħ', (24, 18))
def Hbar(s, z, c): moved(s, 50, H_, z, 'H'); bar(s, 0, z(520, 536) + 100, 540, .86)
@on('Ł', (10, 6), (40, 30))
def Lbar(s, z, c): moved(s, 60, E_, z, 'L'); h = upright(s, 300, 170, .86); s.poly([(0, 236), (300, 406), (300, 406 + h), (0, 236 + h)])
@on('ł', (10, 6), (14, 10))
def lbar(s, z, c): moved(s, 74, l_, z, 'l'); h = upright(s, 226, 128, .86); s.poly([(0, 276), (226, 404), (226, 404 + h), (0, 276 + h)])
@on('Ø', (30, 22))
def Oslash(s, z, c): moved(s, 0, O_, z, 'O'); slash(s, 40, -34, O_CAP - 40, CAP + 34)
@on('ø', (30, 22))
def oslash(s, z, c): moved(s, 0, o_, z, 'o'); slash(s, 22, -30, O_LOW - 22, LOW + 30)
@on('Ŧ', (24, 16))
def Tbar(s, z, c): T_(s, z, 'T'); r = z(552, 568); bar(s, r / 2 - 190, r / 2 + 190, 330, .86)
@on('ŧ', (14, 8), (22, 16))
def tbar(s, z, c): t_(s, z, 't'); bar(s, 6, z(290, 306), 280, .86)
@on('µ', STRAIGHT, STRAIGHT)
def micro(s, z, c): u_(s, z, 'u'); s.box(0, DEEP, s.V, 260)

MARKS = {'\u0300': 'ò', '\u0301': 'ó', '\u0302': 'ô', '\u0303': 'õ', '\u0304': 'ō', '\u0306': 'ă', '\u0307': 'ċ', '\u0308': 'ö', '\u030a': 'å', '\u030b': 'ő', '\u030c': 'č', '\u0327': 'ç', '\u0328': 'ą'}
RISE = 180
def mark(m, w): base = normalize('NFD', MARKS[m])[0]; return draw(MARKS[m], w, LOOK)[len(draw(base, w, LOOK)):]
def rows(P, lo, hi):
    pts = [split(c, t / 16)[0][-1] for k in P for c in k for t in range(17)]; xs = [x for x, y in pts if lo <= y <= hi]; return min(xs), max(xs)
def accented(c, w):
    base, m = normalize('NFD', c); q = (w - 400) / 300; z = lambda a, b: a + (b - a) * q; P, wide = letter({'i': 'ı', 'j': 'ȷ'}.get(base, base), w); high = base.isupper() or base in 'hl'; top = CAP if high else LOW
    if m == '\u030c' and base in 'dltL':
        r = rows(P, 500, 720)[1]; x = r + z(40, 34) + (z(-20, -24) if base == 't' else 0); shape = shifted(draw('ľ', w)[len(draw('l', w)):], 0); lo, hi = size(shape); return P + shifted(shape, x - lo), wide + (0 if base == 'L' else z(56, 62))
    if m == '\u0327' and base in 'GKLNRgklnr':
        a, b = rows(P, -260, 60) if base not in 'g' else rows(P, 380, 540); shape = draw('ģ' if base == 'g' else 'ņ', w)[len(draw('g' if base == 'g' else 'n', w)):]; lo, hi = size(shape); return P + shifted(shape, (a + b - lo - hi) / 2 + (0 if base != 'g' else z(-20, -20))), wide
    shape = mark(m, w); lo, hi = size(shape)
    if m == '\u0327': a, b = rows(P, -20, 40); return P + shifted(shape, (a + b) / 2 - 300), wide
    if m == '\u0328': a, b = rows(P, -20, 60); return P + shifted(shape, (b - z(26, 34) if base in 'AEaui' else (a + b) / 2 + 30) - 520), wide
    a, b = rows(P, top - 130, top + 12); x = (a + b) / 2
    if base == 'a': x -= z(6, 4)
    shape = [[[(px + x - 300, py + (RISE if high else 0)) for px, py in e] for e in k] for k in shape]; return P + shape, wide

TIED = {c: (STRAIGHT, CURVED) for c in 'bp'} | {c: (CURVED, STRAIGHT) for c in 'dq'} | {c: (STRAIGHT, (68, 56)) for c in 'nh'} | {c: (SLOPED, SLOPED) for c in 'vxy'} | {c: (STRAIGHT, (40, 30)) for c in 'EFL'} | {c: (STRAIGHT, (40, 32)) for c in 'PRB'} | {'u': ((68, 56), STRAIGHT), 'o': (CURVED, CURVED), 'c': (CURVED, (34, 26)), 'e': (CURVED, (42, 32)), 's': ((40, 30), (40, 30)), 'z': ((40, 30), (40, 30)), 'g': ((38, 30), (14, 8)), 'S': ((44, 34), (44, 34)), 'J': ((30, 20), (70, 58)), 'a': ((40, 30), (34, 26))}
SIDES = TIED | {'&': ((44, 34), SLOPED), '.': ((52, 42),) * 2, ',': ((44, 34), (52, 42)), ':': ((56, 46),) * 2, ';': ((48, 38), (56, 46)), '!': ((74, 60),) * 2, "'": ((60, 50),) * 2, '"': ((60, 50),) * 2, '-': ((50, 40),) * 2, '_': ((0, 0),) * 2, '(': ((60, 48), (24, 18)), ')': ((24, 18), (60, 48)), '[': ((74, 60), (24, 18)), ']': ((24, 18), (74, 60)), '{': ((24, 18), (24, 18)), '}': ((24, 18), (24, 18)), '/': (SLOPED,) * 2, '\\': (SLOPED,) * 2, '|': ((90, 70),) * 2, '?': ((36, 28),) * 2, '*': ((40, 30),) * 2, '%': ((44, 34),) * 2, '@': ((44, 34),) * 2, '#': ((30, 22),) * 2, '$': ((44, 34),) * 2, '=': ((56, 46),) * 2, '+': ((50, 40),) * 2, '<': ((50, 40),) * 2, '>': ((50, 40),) * 2, '~': ((56, 46),) * 2, '^': ((50, 40),) * 2, '`': ((40, 30),) * 2, '–': ((30, 30),) * 2, '—': ((0, 0),) * 2, '“': ((44, 34),) * 2, '‘': ((44, 34),) * 2, '¡': ((74, 60),) * 2}
FIGURE = 584

def size(P): pts = [p for k in P for c in k for p in (c if len(c) == 2 else [split(c, t / 16)[0][-1] for t in range(17)])]; return min(x for x, _ in pts), max(x for x, _ in pts)
def shifted(P, dx): return [[[(x + dx, y) for x, y in c] for c in k] for k in P]

def letter(c, w):
    q = (w - 400) / 300; z = lambda a, b: a + (b - a) * q
    if c in G:
        f, left, right = G[c]; s = Pen(w, LOOK); f(s, z, c); lo, hi = size(s.P); return shifted(s.P, z(*left) - lo), z(*left) + hi - lo + z(*right)
    if ord(c) in EMPTY: return [], 250
    parts = normalize('NFD', c)
    if len(parts) == 2 and parts[1] in MARKS: return accented(c, w)
    P = draw(c, w, LOOK)
    if c.isdigit(): return shifted(P[:-1] if c == '0' else P, (FIGURE - 600) / 2), FIGURE
    if c in SIDES or c.isalpha():
        left, right = SIDES.get(c, ((44, 34), (44, 34))); lo, hi = size(P); return shifted(P, z(*left) - lo), z(*left) + hi - lo + z(*right)
    if 0x2190 <= ord(c) <= 0x21ff: return P, 600
    lo, hi = size(P); return shifted(P, z(44, 34) - lo), hi - lo + 2 * z(44, 34)
