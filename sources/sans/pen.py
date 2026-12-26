from mono.flow import flow
import re
from math import cos, sin, radians, hypot
K = 0.605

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
        for sign, t in (('~', s.ours), ('|', s.even), (';', None), ('/', s.t)):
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

    def ring(s, x0, x1, y0, y1, k=K, hole=False):
        x0, x1, y0, y1 = map(s.z, (x0, x1, y0, y1))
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
            k = K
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
X = '530/540'

@on('n', '581/631')
def n(s, c):
    s.box('80/56', 0, '164/250', X if c != 'h' else 710)
    arch(s, '150/220', '404/390', '300;322/390', '417/381', '300;304/319', '501/575', '317/280', '80/56')

@on('h', '581/631')
def h(s, c):
    n(s, c)

def arch(s, x, y, mo, r, mi, right, iy, stem):
    e = s.even
    s.even = e if e >= 0.8 else max(0, 0.05 + (e - 0.4) / 0.4 * 0.75)
    try:
        s.path(f'M {x}|{stem} {y}|326;320/290 C:60.5 {mo} 542/552 77/82|90 0 h:60.5 {right} 326;341/347 Y 0 X {r} Y 326;{iy} v:60.5 {mi} 478;468/403 h:60.5 {G_edge(stem)} 326;{iy} Z')
    finally:
        s.even = e
LOWER = '372/352'
G_edge = {'80/56': '164/250', '396/372': '480/542', '405.6;396/372': '467.6;480/542'}.get

@on('u', '577/629')
def u(s, c):
    s.box('80/56', 0, '164/250', X)
    arch(s, '150/220', '404/390', '298;318/390', '413/379', '298;302/319', '497/573', '317/280', '80/56')
    s.turn('577/629', X)

@on('m', '877/915')
def m(s, c):
    s.box('80/56', 0, '164/250', X)
    arch(s, '150/222', '400/415', '276;308/378', '405.6;396/372', '276;287/312', '480/542', '317/290', '80/56')
    arch(s, '462/516', '400/406', '595;622/676', '713/665', '595;602/604', '797/859', '317/290', '405.6;396/372')

@on('o', '573/648')
def o(s, c):
    s.ring('44/32', '529/616', '-12', '542/552')
    s.ring('109;132/231', '449;441/417', '49;68/127', '479;462/413', hole=True)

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

@on('k', '590/685')
def k(s, c):
    s.box('80/56', 0, '164/250', 710)
    s.poly(('114/200', '190/309'), ('422/410', X), ('534/636', X), ('114/200', '85/111'))
    s.poly(('231;257/292', '297;264/238'), ('272;314/415', '342;321/342'), ('543/640', 0), ('441/434', 0))
CV, CB = ('86/196', '84/157')

@on('B', '680/718')
def B(s, c):
    s.path('M 92/62 0 Y 710 X 336/360 h 588/645 521/518 C 424/498 367 -90 181 C 618/675 195 -1 -90 v 376/390 0 Z')
    s.path('M 180/260 62;78/148 X 376/377 h 544.6;528/479 195;201/223 v 376/377 330;322/299 X 180/260 Z', True)
    s.path('M 180/260 392;400/423 X 336/352 h 514.6;498/449 521.6;515/492 v 336/352 648;632/562 X 180/260 Z', True)

@on('D', '694/730')
def D(s, c):
    s.path('M 92/62 0 Y 710 X 312/323 h:56 653/694 355 v:56 312/323 0 Z')
    s.path('M 180/260 62;78/157 X 312/323 h:57 582.8;563/493 355 v:57 312/323 648;632/553 X 180/260 Z', True)

@on('E', '603/634')
def E(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.box('92/62', '648;632/553', '538/588', 710)
    s.box('92/62', '325;318/278', '526/576', '387;395/434')
    s.box('92/62', 0, '546/596', '62;78/157')

@on('F', '590/614')
def F(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.box('92/62', '648;632/553', '538/581', 710)
    s.box('92/62', '316;309/269', '520/563', '378;386/425')

@on('H', '713/727')
def H(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.box('535/469', 0, '621/665', 710)
    s.box('92/62', '326;318/279', '621/665', '388;396/436')

@on('I', '270/320')
def I(s, c):
    s.box('92/62', 0, '180/260', 710)

@on('K', '640/721')
def K_(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.poly(('128/208', '302/364'), ('497/475', 710), ('606/697', 710), ('128/208', '182/126'))
    s.poly(('228;258/306', '395;354/287'), ('274;316/434', '444;418/414'), ('625/711', 0), ('520/494', 0))

@on('L', '580/595')
def L(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.box('92/62', 0, '533/567', '62;78/157')

@on('N', '743/755')
def N(s, c):
    s.box('92/62', 0, '180/260', 710)
    s.box('565/497', 0, '651/693', 710)
    s.band('121/56', 710, '523/495', 0, '93/204')

@on('O', '739/800')
def O(s, c):
    s.ring('45/40', '694/760', -16, 726)
    s.ring('108;133/239', '618.8;606/561', '46;62/141', '664;648/569', hole=True)

@on('Q', '733/793')
def Q(s, c):
    O(s, c)
    s.P[:] = [[[(x - s.z('3/3.5'), y) for x, y in e] for e in k] for k in s.P]
    s.band('332/331', '208/261', '544/578', '-69/-57', '77;84/148')

@on('R', '672/714')
def R(s, c):
    s.path('M 92/62 0 Y 710 X 361/401 h 603/665 497/500 C 444/498 330/319 -90 181 C 590/655 209/200 -1 -85 L 610/671 0 X 523/471 L 505/461 200/166 C 384/373 299;289/242 95/92 180 X 180/260 Y 0 Z')
    s.path('M 180/260 361;367/399 X 366/365 h 528.6;513/465 498/477 v 366/365 648;632/553 X 180/260 Z', True)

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
        s.band(a0, y0, b0, y1, '64;85/182')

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
