from math import hypot
from . import pen, shapes
SELF = set()

def light(*signs):

    def put(f):
        for c in signs:
            home = pen.G
            full, *rest = home[c]

            def draw(s, x, full=full):
                if s.t >= 0:
                    return full(s, x)
                k = (-0.2 - s.t) / 0.4
                f(s, x, lambda a, b: a + (b - a) * k)
            home[c] = (draw, *rest)
            SELF.add(c)
        return f
    return put

def legs(s, l, r, y0, y1, flat, t):
    c = (l + r) / 2
    k = (c - flat / 2 - l) / abs(y0 - y1)
    h = t * hypot(1, k)
    s.band(l, y0, c - flat / 2, y1, h)
    s.band(r - h, y0, c + flat / 2 - h, y1, h)
    return (k, h)

@light('A')
def A(s, c, m):
    t, l, r = (m(60, 22), m(19.7, 42.7), m(673.5, 650.5))
    k, h = legs(s, l, r, 0, 710, m(80, 34), t)
    lo = m(222, 238)
    hi = lo + t
    i = (l + k * hi + l + k * lo + h) / 2
    s.box(i, lo, l + r - i, hi)

@light('V')
def V(s, c, m):
    legs(s, m(20, 42), m(671.8, 649.8), 710, 0, m(78, 34), m(60, 22))

@light('v')
def v(s, c, m):
    legs(s, m(19.5, 41), m(522.1, 500.6), 528, 0, m(76, 33), m(60, 22))

@light('w')
def w(s, c, m):
    l, r, t, f = (m(22, 30), m(779, 771), m(57, 21), m(70, 31))
    mid = (l + r) / 2
    h = t * 1.06
    for _ in range(9):
        a = (mid + l + h - f / 2) / 2
        h = t * hypot(1, (a - f / 2 - l) / 528)
    b = l + r - a
    for x0, x1 in ((l, a - f / 2), (mid - f / 2, a + f / 2 - h), (mid + f / 2 - h, b - f / 2), (r - h, b + f / 2 - h)):
        s.band(x0, 528, x1, 0, h)

@light('M')
def M(s, c, m):
    l, r, t, L = (m(102, 116), m(762, 748), m(57, 21), m(62, 23))
    s.box(l, 0, l + L, 710)
    s.box(r - L, 0, r, 710)
    legs(s, l + m(14, 2), r - m(14, 2), 710, 0, m(74, 32), t)

@light('N')
def N(s, c, m):
    l, r, t, L = (m(98, 105), m(642.6, 635.6), m(62, 22), m(64, 24))
    s.box(l, 0, l + L, 710)
    s.box(r - L, 0, r, 710)
    a, b = (l + m(8, 1), r - m(8, 1))
    h = t
    for _ in range(9):
        h = t * hypot(1, (b - h - a) / 710)
    s.band(a, 710, b - h, 0, h)

def arms(s, m, x0, right, foot, top, k, j, t):
    up = t * hypot(1, k)
    lo = top - k * (right - x0)
    s.poly((x0, lo + up), (right - up / k, top), (right, top), (x0, lo))
    wide = t * hypot(1, j)

    def meet(f):
        y = (lo + k * (f - x0) + up * 0.6) / (1 + j * k)
        return (f - j * y, y)
    s.poly(meet(foot - wide), meet(foot), (foot, 0), (foot - wide, 0))

@light('K')
def K_(s, c, m):
    l, L = (m(98, 105), m(64, 24))
    s.box(l, 0, l + L, 710)
    arms(s, m, l + L / 2, m(588, 581), m(608, 601), 710, 1.086, 0.752, m(62, 22))

@light('k')
def k(s, c, m):
    l, L = (m(84.8, 92), m(62, 22))
    s.box(l, 0, l + L, 710)
    arms(s, m, l + L / 2, m(514, 507), m(524, 517), 528, 1.074, 0.724, m(62, 22))

@light('Y')
def Y(s, c, m):
    l, r, L, t, y = (m(-6, 4), m(563, 553), m(64, 24), m(60, 22), 295)
    c = (l + r) / 2
    k = (c - L / 2 - l) / (710 - y)
    h = t * hypot(1, k)
    d = L * 0.3
    low = 710 - (c + d - l - h) / k
    peak = 710 - (c - l - h) / k
    s.box(c - L / 2, 0, c + L / 2, y)
    s.poly((l, 710), (c - L / 2, y), (c + d, low), (l + h, 710))
    s.poly((r - h, 710), (c - d, low), (c + L / 2, y), (r, 710))
    s.poly((c, y - 30), (c - L / 2, y), (c, y + (peak - y) * 0.5), (c + L / 2, y))

def zed(s, x0, x1, top, t, y):
    k = 1.4
    for _ in range(20):
        k = (t * hypot(1, k) + top - 2 * y) / (x1 - x0)
    a, b = (x1 + (t - top + y) / k, x0 + (top - t - y) / k)
    s.poly((x0, 0), (x0, y), (b, top - t), (b, top), (x1, top), (x1, top - y), (a, t), (a, 0))

@light('Z')
def Z(s, c, m):
    t = m(62, 22)
    s.box(m(40, 47), 710 - t, m(490, 483), 710)
    s.box(m(28, 35), 0, m(499, 492), t)
    zed(s, m(28, 35), m(490, 483), 710, t, m(74, 28))

@light('z')
def z(s, c, m):
    t = m(61, 22)
    s.box(m(61, 68), 528 - t, m(462, 455), 528)
    s.box(m(51, 58), 0, m(470, 463), t)
    zed(s, m(51, 58), m(462, 455), 528, t, m(72, 28))

def cross(s, l, r, low, far, top, t):
    h = t
    for _ in range(9):
        h = t * hypot(1, (far - h - l) / top)
    s.band(l, top, far - h, 0, h)
    s.band(r - h, top, low, 0, h)

@light('x')
def x(s, c, m):
    cross(s, m(59, 66), m(503, 496), m(47, 54), m(513, 506), 528, m(62, 22))

@light('X')
def X_(s, c, m):
    cross(s, m(18, 26), m(563, 555), m(16, 24), m(565, 557), 710, m(62, 22))

@light('r')
def r(s, c, m):
    l, L, B, x, y = (m(84.8, 92), m(62, 22), m(61.4, 21), m(261, 261), 335)
    s.box(l, 0, l + L, 528)
    s.box(m(54.4, 61.6), 528 - B, l + L * 0.7, 528)
    s.path(f'M {l} {y} C:58 {x} 528 90 0 X {m(347, 340)} Y {528 - B} X {x} h:58 {l + L} {y} Y {y - 40} X {l} Z')

def flat_e(P):
    return [[[(x, 266.3 if abs(y - 265.1) < 0.2 else y) for x, y in e] for e in g] for g in P]

def whole_eth(P):
    return [[[(x, 184.3 if i == 2 and abs(y - 208) < 0.2 else y) for x, y in e] for e in g] for i, g in enumerate(P)]
def flat_schwa(P):
    return [[[(x, 262 if 261 < y < 263 else y) for x, y in e] for e in g] for g in P]
AFTER = {'ә': flat_schwa, 'e': flat_e, 'ð': whole_eth}

@light('&')
def and_(s, c, m):
    V = m(60, 22)
    shapes.ampersand(s, V, m(56, 21), (60 - V) / 2)

@light('@')
def at(s, c, m):
    V = m(52, 20)
    shapes.at_sign(s, V, m(48, 19), (52 - V) / 2, upright=True)

@light('ß')
def sharp(s, c, m):
    V = m(62, 22)
    B = m(60, 21)
    shapes.eszett(s, c, V, B, (84 - V) / 2, (75 - B) / 2)

@light('ẞ')
def cap_sharp(s, c, m):
    shapes.cap_eszett(s, c, (m(62, 22), m(62, 21), m(123, 110), m(397, 393), m(543, 536), m(78, 27), m(288, 292), m(518, 520), m(324, 320), m(368, 364), m(569, 581), m(199, 195), m(344, 338), m(15, 2)))

@light('§')
def sect(s, c, m):
    shapes.section(s, c, m(62, 22), m(60, 20), m(4, 22))

@light('y')
def y_(s, c, m):
    shapes.y22(s, c, m(22, 43), m(66, 23.7), m(66, 23.7), m(-98.4, -102), m(-77.2, -92), m(-114.6, -154))

@light('G')
def G_l(s, c, m):
    x0, xo, V, B = (m(46, 53), m(636.2, 629.2), m(62, 22), m(62, 21))
    e1 = m(574.6, 603)
    cx = m(359.6, 357)
    shapes.G_(s, c, (x0, xo - V, xo, cx, m(293, 313), xo - V, e1 + m(62, 22), e1, m(490, 490), cx, cx, 726 - B, -16 + B, x0 + V, 354, 0, m(355, 335), 0, m(361, 361)))
