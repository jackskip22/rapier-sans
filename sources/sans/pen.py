from mono.flow import flow
from mono.shared import CUT, LEAN
import re
from math import cos, sin, tan, radians, hypot
from .rules import inked
K, RISE, FINE = 4 / 7, .77, 44 / 75
PLAIN, BOLD = ((inked(w) - 400) / 500 for w in (400, 700))
class now: text, flat = 0, False
def sized(text): now.text = text
def handle(): return FINE if now.text else K
def angle(k=1): return k * CUT / (2 if now.text else 1)

class Pen:

    def __init__(s, w, even=0, ours=0):
        s.t = (w - 400) / 500
        s.even = even
        s.ours = ours
        s.P = []

    def z(s, v, on=()):
        if isinstance(v, (int, float)):
            return v
        if isinstance(v, tuple):
            v = '%s/%s' % v
        if '^' in v: v, by = v.split('^'); return s.z(v) - s.z(by) * now.text
        for sign, t in (('~', s.ours), ('|', s.even), (';', None), ('>', max(0, s.t - PLAIN) / (BOLD - PLAIN)), ('/', s.t)):
            if sign in v:
                a, b = v.split(sign)
                if sign == ';':
                    return s.z(a) if s.t < 0 else s.z(b)
                a, b = (s.z(a), s.z(b))
                return a + (b - a) * t
        return float(v)

    def put(s, c, hole=False):
        pts = []
        for e in c:
            pts += e if len(e) == 2 else [tuple((sum((k * p[i] for k, p in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), e))) for i in (0, 1))) for u in (0, 0.25, 0.5, 0.75, 1)]
        a = sum((x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])))
        s.P.append(c if (a < 0) != hole else [e[::-1] for e in c[::-1]])

    def poly(s, *p, hole=False):
        p = [(s.z(x), s.z(y)) for x, y in p]
        s.put([[a, b] for a, b in zip(p, p[1:] + p[:1])], hole)

    def box(s, x0, y0, x1, y1):
        s.poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))

    def band(s, x0, y0, x1, y1, wide):
        x0, y0, x1, y1, w = map(s.z, (x0, y0, x1, y1, wide))
        s.poly((x0, y0), (x1, y1), (x1 + w, y1), (x0 + w, y0))

    def ring(s, x0, x1, y0, y1, k=None, hole=False):
        k = handle() if k is None else k
        x0, x1, y0, y1, k = map(s.z, (x0, x1, y0, y1, k))
        m, y = ((x0 + x1) / 2, (y0 + y1) / 2)
        s.put([arc((x1, y), 90, (m, y1), 180, k), arc((m, y1), 180, (x0, y), -90, k), arc((x0, y), -90, (m, y0), 0, k), arc((m, y0), 0, (x1, y), 90, k)], hole)

    def path(s, d, hole=False):
        t = d.split()
        i = 0
        out = []
        at = None
        z = s.z

        def far(n):
            nonlocal i
            r = [z(v) for v in t[i:i + n]]
            i += n
            return r
        while i < len(t):
            c = t[i]
            i += 1
            k = handle()
            if ':' in c:
                c, k = c.split(':')
                k = z(k) / 100
            if c == 'M':
                at = first = tuple(far(2))
                continue
            if c == 'Z':
                if hypot(at[0] - first[0], at[1] - first[1]) > 0.01:
                    out.append([at, first])
                break
            if c == 'L':
                to = tuple(far(2))
                out.append([at, to])
            elif c == 'X':
                to = (far(1)[0], at[1])
                out.append([at, to])
            elif c == 'Y':
                to = (at[0], far(1)[0])
                out.append([at, to])
            elif c in 'hv':
                to = tuple(far(2))
                a, b = (0 if to[0] > at[0] else 180, 90 if to[1] > at[1] else -90)
                out.append(arc(at, a, to, b, k) if c == 'h' else arc(at, b, to, a, k))
            elif c == 'C':
                x, y, a, b = far(4)
                to = (x, y)
                out.append(arc(at, a, to, b, k))
            else:
                raise ValueError(c)
            at = to
        s.put(out, hole)

    def flow(s, V, B, *nodes, level=(0, 0), f=1):

        class Q:
            pass
        q = Q()
        q.V, q.B = (s.z(V), s.z(B))
        q.put = lambda c, hole=False: s.put(c, hole)
        flow(q, [tuple((None if v is None else s.z(v) for v in n)) for n in nodes], level, f)

    def flip(s, wide, n=0):
        wide = s.z(wide)
        s.P[n:] = [[[(wide - x, y) for x, y in e][::-1] for e in c][::-1] for c in s.P[n:]]

    def turn(s, wide, tall, n=0):
        wide, tall = (s.z(wide), s.z(tall))
        s.P[n:] = [[[(wide - x, tall - y) for x, y in e] for e in c] for c in s.P[n:]]

def till(c, y):
    lo, hi = (0, 1)
    up = c[-1][1] > c[0][1]

    def at(t):
        a = [c]
        while len(a[-1]) > 1:
            a.append([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a[-1], a[-1][1:])])
        return [x[0] for x in a]
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (at(m)[-1][1] < y) == up else (lo, m)
    return at(lo)

def arc(p, a, q, b, k):
    u, v = ((cos(radians(a)), sin(radians(a))), (cos(radians(b)), sin(radians(b))))
    d = u[0] * v[1] - u[1] * v[0]
    x, y = (q[0] - p[0], q[1] - p[1])
    m, n = ((x * v[1] - y * v[0]) / d, (u[0] * y - u[1] * x) / d)
    if abs(d) < 0.05 or m < 0 or n < 0:
        raise ValueError(f'no corner between {p} {a} and {q} {b}')
    return [p, (p[0] + u[0] * m * k, p[1] + u[1] * m * k), (q[0] - v[0] * n * k, q[1] - v[1] * n * k), q]
G = {}

def on(c, wide):

    def keep(f):
        for x in c:
            G[x] = (f, wide)
        return f
    return keep
X = '530/540~530/530'

@on('n', '598/631')
def n(s, c):
    s.box('80/56', 0, '164/250', X if c != 'h' else 710)
    arch(s, '150/220', '404/390', '309;331/392', '434/381', '309;313/321', '518/575', '317/280', '80/56')

@on('h', '598/631')
def h(s, c):
    n(s, c)

def arch(s, x, y, mo, r, mi, right, iy, stem):
    e = s.even
    s.even = e if e >= 0.8 else max(0, 0.05 + (e - 0.4) / 0.4 * 0.75)
    try:
        s.path(f'M {x}|{stem} {y}|326;320/290 C {mo} 546/556~546/546 77/82|90 0 h {right} 326;341/347 Y 0 X {r} Y 326;{iy} v {mi} 482;472/407~482;472>433 h {G_edge(stem)} 326;{iy} Z')
    finally:
        s.even = e
LOWER = '372/352'
G_edge = {'80/56': '164/250', '396/372': '480/542', '405.6;396/372': '467.6;480/542', '420.6;411/372': '482.6;495/542'}.get

@on('u', '594/629')
def u(s, c):
    s.box('80/56', 0, '164/250', X)
    arch(s, '150/220', '404/390', '307;327/392', '430/379', '307;311/321', '514/573', '317/280', '80/56')
    s.turn('594/629', X)

@on('m', '907/915')
def m(s, c):
    s.box('80/56', 0, '164/250', X)
    arch(s, '150/222', '400/415', '284;316/380', '420.6;411/372', '284;295/314', '482.6;495/542', '317/290', '80/56')
    arch(s, '477/516', '400/406', '618;645/680', '743/665', '618;625/608', '827/859', '317/290', '420.6;411/372')

@on('o', '573/648~619.5>632^21')
def o(s, c):
    s.ring('44/32~44>39', '529/616~575.5>593^21', '-16', '546/556~546/546')
    s.ring('114;132/231~106.5;132>172.6', '444;441/417~513;487.5>459.4^21', '45;64/123~45;64>107', '483;466/417~483;466>423', hole=True)

@on('w', '819/869')
def w(s, c):
    for a0, b0, y0, y1 in (('22/20', '186/176', X, 0), ('364/351', '199/182', X, 0), ('364/351', '528/520', X, 0), ('705/661', '540/526', X, 0)):
        s.band(a0, y0, b0, y1, '65;83/178')

@on('x', '585/690')
def x(s, c):
    s.band('57/56', X, '438/438', 0, '100/206')
    s.band('430/432', X, '47/53', 0, '99/206')

@on('z', '537/613')
def z(s, c):
    s.box('61/63', '456/394', '478/557', X)
    s.box('51/49', 0, '486/564', '74/146')
    s.poly(('51/49', 0), ('51/49', '84/148'), ('382/318', '456/394'), ('382/318', X), ('478/557', X), ('478/557', '444;446/394'), ('126;146/280', '74/146'), ('126;146/280', 0))

def arm(s, left, low, right, top, wide): l, y, r, w = map(s.z, (left, low, right, wide)); m = (top - y) / (r - l); s.poly((l, y + m * w), (r - w, top), (r, top), (l, y))

@on('k', '590/685')
def k(s, c):
    s.box('80/56', 0, '164/250', 710)
    arm(s, '114/200', '85/108', '534/636', s.z(X), '112/246')
    s.poly(('231;257/292~264.9>275', '297;264/238~268>248'), ('272;314/415~324.9>363.6', '342;321/342~332>338'), ('543/640', 0), ('441/434', 0))
CV, CB = ('86/196', '84/157')

@on('B', '680/718')
def B(s, c):
    s.path('M 92/62 0 Y 710 X 336/360 h 588/645 521/518~521;516>513 v 424/498~336;336>336 367/367~330;322>304 X 178/258 Y 0 Z')
    s.path('M 136/161 367/367~392;400>417 X 424/498~376;376>376 h 618/675 195/195~196;200>208 v 376/390 0 X 136/161 Z')
    s.path('M 178/258 62;78/148 X 376/377 h 541.6;528/479 195;201/223 v 376/377 330;322/299~330;322>304 X 178/258 Z', True)
    s.path('M 178/258 392;400/423~392;400>417 X 336/352 h 514.6;498/449 521.6;515/492 v 336/352 648;632/562 X 178/258 Z', True)

@on('D', '694/730')
def D(s, c):
    s.path('M 92/62 0 Y 710 X 312/323 h 653/694 355 v 312/323 0 Z')
    s.path('M 178/258 62;78/157 X 312/323 h 578.6;563/493 355 v 312/323 648;632/553 X 178/258 Z', True)

@on('E', '603/634')
def E(s, c):
    s.box('92/62', 0, '178/258', 710)
    s.box('92/62', '648;632/553', '538/588', 710)
    s.box('92/62', '325;318/278', '526/576', '387;395/434')
    s.box('92/62', 0, '546/596', '62;78/157')

@on('F', '590/614')
def F(s, c):
    s.box('92/62', 0, '178/258', 710)
    s.box('92/62', '648;632/553', '538/581', 710)
    s.box('92/62', '316;309/269', '520/563', '378;386/425')

@on('H', '713/727')
def H(s, c):
    s.box('92/62', 0, '178/258', 710)
    s.box('535/469', 0, '621/665', 710)
    s.box('92/62', '326;318/279', '621/665', '388;396/436')

@on('I', '270/320')
def I(s, c):
    s.box('92/62', 0, '178/258', 710)

@on('K', '640/721')
def K_(s, c):
    s.box('92/62', 0, '178/258', 710)
    arm(s, '128/208', '182/126', '606/697', 710, '109/204')
    s.poly(('228;258/306~277>288.5', '395;354/287~370>335'), ('274;316/434~336>376.3', '444;418/414~440>436'), ('625/711', 0), ('520/494', 0))

@on('L', '580/595')
def L(s, c):
    s.box('92/62', 0, '178/258', 710)
    s.box('92/62', 0, '533/567', '62;78/157')

def string(s, l, r, V, top, flat, T):
    l, r, V, top, flat, T = map(s.z, (l, r, V, top, flat, T)); W = r - l; lean = .7
    for _ in range(30): h = T * hypot(1, lean); lean = (W - 2 * flat + h) / top
    y = top - (h - flat) / lean; up = (top - (V - flat) / lean + y) / 2; s.box(l, 0, l + V, up); s.box(r - V, top - up, r, top); s.poly((l, y), (l, top), (l + flat, top), (r, top - y), (r, 0), (r - flat, 0))
@on('N', '743/755')
def N(s, c):
    string(s, '92/62', '651/693', '86/196', 710, '50;65/132', '62;81.5/170')

@on('O', '739/800~806>809^29')
def O(s, c):
    s.ring('45/40', '694/760~761>766.3^29', -16, 726)
    s.ring('113.5;133/239~108;133>176.8', '613.3;606/561~699;673>632.3^29', '46;62/141~46;62>106', '664;648/569~664;648>604', hole=True)

@on('Q', '733/793~800>803^29')
def Q(s, c):
    O(s, c)
    s.P[:] = [[[(x - s.z('3/3.5'), y) for x, y in e] for e in k] for k in s.P]
    s.band('332/331~492/470', '208/261~176/196', '544/578~662/640', '-69/-57~-44/-44', '77;84/148~100;108/212')

@on('R', '672/714')
def R(s, c):
    s.path('M 92/62 0 Y 710 X 361/390 h 603/665 499/478 v 361/390 289/246 X 178/258 Y 0 Z')
    s.path('M 178/258 361;367/394 X 361/370 h 528.6;513/465 498/475 v 361/370 648;632/553 X 178/258 Z', True)
    foot, wide = s.z('521/482'), s.z('76;104/226'); s.band(foot - 330 * tan(radians(LEAN)), 330, foot, 0, wide)

@on('T', '552/631')
def T(s, c):
    s.box('12/10', '648;632/553', '540/621', 710)
    s.box('233/217', 0, '319/414', 710)

@on('U', '689/713')
def U(s, c):
    s.path('M 77/47 710 X 163/243 Y 248/262 v 345/356 46;62/141 h 539;526/470 248/262 Y 710 X 612/666 Y 248/262 v 345/356 -16 h 77/47 248/262 Z')

@on('W', '945/1061')
def W(s, c):
    for a0, b0, y0, y1 in (('38/36', '229/240', 710, 0), ('423/432', '232/252', 710, 0), ('426/434', '617/634', 710, 0), ('813/826', '619/640', 710, 0)):
        s.band(a0, y0, b0, y1, '65.25;85/182')

@on('X', '606/742')
def X_(s, c):
    s.band('17/12', 710, '489/506', 0, '102/226')
    s.band('487/504', 710, '15/10', 0, '100/226')

@on('Z', '544/627')
def Z(s, c):
    s.box('41/44', '632/553', '506/586', 710)
    s.box('28/26', 0, '516/601', '78/157')
    s.poly(('28/26', 0), ('28/26', '84/150'), ('408/337', '632/553'), ('408/337', 710), ('506/586', 710), ('506/586', '622/562'), ('126/265', '78/157'), ('126/265', 0))

@on("'", '178/220')
def tick(s, c):
    s.box('45/40', '456/430', '129/172', 710)

@on('"', '346/420')
def ticks(s, c):
    tick(s, c)
    n = len(s.P)
    tick(s, c)
    s.P[n:] = [[[(x + s.z('168/200'), y) for x, y in e] for e in k] for k in s.P[n:]]
