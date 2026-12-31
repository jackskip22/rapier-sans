from math import atan2, cos, degrees, hypot, radians, sin, tan
from mono.flow import places, solve
from mono.shared import BASIS, FOOT
from . import pen
from .pen import CUT, G, RISE, X, arc, angle, handle, now, on, till
HI, LO, CHI, CLO = ('370/366', '160/170', '484/452', '238/262')
DEEP = -176
FLAG, ARM, TOP, LOW, LONG = ('84/90', '134/140', '530/540~530/530', '456/403', '156/160')
SLOPE = 0.36
OX, OY, IX, IY = (('44/32', '529/616'), ('-16', '546/556~546/546'), ('113.4;131/229', '444.6;442/419'), ('46;64/123~46;64>107', '482;466/417~482;466>423'))
CX, CY = ('286.5/324', '265/270')
back = lambda c: c[::-1]

def quarters(s, xs, ys, cx=None, cy=None, K=None):
    K = handle() if K is None else K
    x0, x1, y0, y1 = (*map(s.z, xs), *map(s.z, ys))
    cx = s.z(cx) if cx else (x0 + x1) / 2
    cy = s.z(cy) if cy else (y0 + y1) / 2
    return {'tr': arc((cx, y1), 0, (x1, cy), -90, K), 'tl': arc((cx, y1), 180, (x0, cy), -90, K), 'bl': arc((cx, y0), 180, (x0, cy), 90, K), 'br': arc((cx, y0), 0, (x1, cy), 90, K)}

def join(s, *p, hole=False):
    out = []
    for c in p:
        if out and max((abs(out[-1][-1][i] - c[0][i]) for i in (0, 1))) > 0.01:
            out.append([out[-1][-1], c[0]])
        out.append(c)
    out.append([out[-1][-1], out[0][0]]) if max((abs(out[-1][-1][i] - out[0][0][i]) for i in (0, 1))) > 0.01 else None
    s.put(out, hole)

def ray(c, m, d):
    lo, hi = 0, 1; side = lambda t: (lambda p: (p[0] - m[0]) * d[1] - (p[1] - m[1]) * d[0])(at(c, t)); up = side(0) > 0
    for _ in range(40): t = (lo + hi) / 2; lo, hi = (t, hi) if (side(t) > 0) == up else (lo, t)
    return part(c, lo)
def part(c, t):
    a = [c]
    while len(a[-1]) > 1: a.append([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a[-1], a[-1][1:])])
    return [x[0] for x in a]
def at(c, t): return part(c, t)[-1]
def centre(q): return q['tr'][0][0], q['tr'][-1][1]
def horn(s, o, i, up, low): (a, b), (c, d) = up, low; join(s, back(a), o['tl'], back(o['bl']), c, back(d), i['bl'], back(i['tl']), b)
def along(o, i, m, a, b): inner = ray(i, m, way(a)); return ray(o, inner[-1] if now.text else m, way(b)), inner
def slant(o, i, y, up=1, a=None): inner = till(i, y); a = angle() if a is None else a; return ray(o, inner[-1], (cos(radians(a)), up * sin(radians(a)))), inner
RX, RI = ('44/32~44>39', '529/616~575.5>593^21'), ('114;132/231~106.5;132>172.6', '444;441/417~513;487.5>459.4^21')
MOUTH, LIP = '111/75', 40

@on('c', '546/622~554>571^21')
def c_(s, c):
    o, i = quarters(s, RX, OY), quarters(s, RI, IY); m = centre(o); d = s.z(MOUTH); horn(s, o, i, slant(o['tr'], i['tr'], m[1] + d), slant(o['br'], i['br'], m[1] - d, -1))

END = '133/160~150>164'
@on('e', '568/643~588>614.5^20')
def e(s, c):
    o, i = quarters(s, ('44/32~44>39', '529/616~553>583.9^20'), OY), quarters(s, ('114;132/231~106.5;132>169.4', '444;441/417~490.5;465>453.5^20'), ('46;64/123~46;64>95', '482;466/417~482;466>438')); low, high = s.z('245;239/218~253;248>237'), s.z('307;313/328~315;322>331')
    tip, inner = slant(o['br'], i['br'], s.z(END), -1, 0)
    join(s, back(till(back(o['br']), low)), back(o['tr']), o['tl'], back(o['bl']), tip, back(inner), till(i['bl'], low))
    join(s, back(till(i['tl'], high)), till(i['tr'], high), hole=True)

BOWL = ('200/226|80/56', '551/628~578>609.4^20'), ('164/250', '473.6;463/429~516;490>475.8^20')
def bowl(s, y0='-16', y1=IY[0]):
    top, itop = (s.z(OY[1]), s.z(IY[1]))
    m = (s.z(y0) + top) / 2
    n = (s.z(y1) + itop) / 2
    a, b = BOWL; mid = (s.z(b[0]) + s.z(b[1])) / 2; top_ = lambda old: s.z(old) + (mid - s.z(old)) * s.ours
    o = quarters(s, a, (y0, OY[1]), top_('312/376'))
    i = quarters(s, b, (y1, IY[1]), top_('310/346'))
    for q, h in ((o, False), (i, True)):
        join(s, q['tr'], back(q['br']), q['bl'], back(q['tl']), hole=h)

@on('b', '595/660~622>648^20')
def b(s, c):
    s.box('80/56', 0, '164/250', 710)
    bowl(s)

@on('d', '595/660~622>648^20')
def d(s, c):
    b(s, c)
    s.flip('595/660~622>648^20')

@on('p', '595/660~622>648^20')
def p(s, c):
    s.box('80/56', DEEP, '164/250', X)
    bowl(s)

@on('q', '595/660~622>648^20')
def q(s, c):
    p(s, c)
    s.flip('595/660~622>648^20')

@on('g', '595/660~622>648^20')
def g(s, c):
    (_, right), inner = BOWL; o = quarters(s, ('80/56', right), (-208, 252), cy=22); i = quarters(s, inner, ('-146;-128/-86~-146;-128>-86', 252), cy=22); tip, rise = slant(o['br'], i['br'], s.z('-62/-22'), -1); x, y = s.z('80/56'), s.z(X)
    join(s, [(x, y), (x, 22)], back(o['bl']), tip, back(rise), i['bl'], [(s.z('164/250'), 22), (s.z('164/250'), y)])
    bowl(s, '8/6', '71;88/138~71;88>130')
    s.flip('595/660~622>648^20')

def bend(s, x, foot, wide, top):
    x, foot = (s.z(x), s.z(foot))
    V = s.z('84/194')
    r = x + V
    s.path(f"M {r} {s.z(top)} X {x} Y 122/176 v {x + s.z('126/178')} 0 X {foot} Y 74/137 X {r + s.z('53.6;48/52')} h {r} 111.2;124/193 Z")

def cross(s, x, left=FLAG, right=ARM):
    x = s.z(x)
    s.box(x - s.z(left), LOW, x + s.z('84/194') + s.z(right), TOP)

def ends(s, x, right=ARM):
    return s.z(x) + s.z('84/194') + s.z(right)

@on('t', '396/476')
def t(s, c):
    bend(s, '147/130', ends(s, '147/130'), 0, 530 + RISE * 180)
    cross(s, '147/130')

@on('f', '418/496')
def f(s, c):
    bend(s, '147/130', ends(s, '147/130', LONG), 0, 710)
    s.P = [[[(x, 710 - y) for x, y in e][::-1] for e in k][::-1] for k in s.P]
    cross(s, '147/130', right=LONG)

@on('l', '268/362')
def l(s, c):
    bend(s, '80/58', '248/346', 0, 710)

@on('jȷ', '252/371')
def j(s, c):
    bend(s, '80/56', '263/378', 0, 530 - DEEP)
    w = s.z('262/381')
    s.P = [[[(w - x, y + DEEP) for x, y in e][::-1] for e in k][::-1] for k in s.P]
    if c == 'j':
        dot(s, '140/228')

@on('r', '442/545')
def r(s, c):
    s.box('80/56', 0, '164/250', X)
    s.box('50/28', LOW, '120/120', TOP)
    x = s.z('80/56') + (s.z('80/113') - s.z('80/56')) * max(0, min(1, (0.8 - s.even) / 0.2))
    s.path(f'M {x} 330/296 C:58 272/362 530/540~530/530 80/83 0 X 414/517 Y 456/403 X 284/366 h:60 164/250 326/292 Y 290/260 X {x} Z')

@on('a', '558/646')
def a(s, c): storeys(s, '0', '256/230'); s.box('430/480', 0, '513/599', '74/137~61;80>122')
def storeys(s, foot, back):
    s.path(f'M 53/41 {HI} v 273/309 546/556~546/546 h 483/571 326/322 Y {foot} X 399/377 Y {back} Y 326;329/338 C 273/309 482;470/428~482;466>423 90 180 h 117.4;142/233 {HI} Z')
    s.path('M 462;440/474 338;337/359~338;341>354 L 211/215 294/304~294;298.6>309 C 44/32 132/136 -169.5/-168 -90 v 225/245 -16 C 465;440/474~465;483>518.6 200;186/196~200;200>200 0 90;86~90;90 Z')
    s.path('M 399/377 264;256/230~264;252>232 L 214.6;227/289 230;224/208~230;220>207 C 111.4;132/231 131.2;140/154 -169/-167 -90 v 221;233/285 46;62/108~46;64>99 h 399/377 200/200 Z', True)

@on('s', '520/603')
def s_(s, c):
    s.flow('67.5;88/199', '62;76/124~62;76>112', ('424/470', '394/388', 90 + angle()), ('269/309', '513;508/494', 180), ('119/150', '383/377', -90), ('267/302', '262/268', None), ('430/472', '143/155', -90), ('273/309', '15;22/46', 180), ('94/135', '138/148', 90 + angle()))

def disc(s, x, y, w='76;103/206~92;121>161'):
    r = s.z(w) / 2
    x, y = (s.z(x), s.z(y))
    s.ring(x - r, x + r, y - r, y + r, 0.5523)

def dot(s, x):
    disc(s, x, '668;662/656~672;668>664')
BASE = '58/92~54>74'
WIDE = '92/172'

def lean(s, x, top, way=1):
    x, top = (s.z(x), s.z(top))
    h, w = (s.z('230/272'), s.z(WIDE))
    d = h * 0.19438
    a, b = (d, 0) if way > 0 else (0, d)
    s.poly((x + a, top), (x + a + w, top), (x + b + w, top - h), (x + b, top - h))

@on('ı', '248/310')
def ii(s, c):
    s.box('82/58', 0, '166/252', X)

@on('i', '248/310')
def i(s, c):
    ii(s, c)
    dot(s, '124/155')

@on('.', '201/260')
def point(s, c):
    disc(s, '100.5/130', BASE)

@on(':', '297/320')
def colon(s, c):
    disc(s, '148.5/160', BASE)
    disc(s, '148.5/160', '450/424')

@on('…', '571/778')
def dots(s, c):
    for k in range(3):
        disc(s, s.z('100.5/130') + k * s.z('185/259'), BASE)

@on(',', '205/270')
def comma(s, c):
    lean(s, '30/20', '119/195')

@on(';', '297/330')
def semi(s, c):
    lean(s, '76/56', '119/195')
    disc(s, '162/186', '450/424')
for ch in '’‘':
    on(ch, '212/290')(lambda s, c: lean(s, '40/32', 710, 1 if c == '’' else -1))
for ch in '”“':

    def two(s, c):
        for k in (0, 1):
            lean(s, s.z('40/32') + k * s.z('150/232'), 710, 1 if c == '”' else -1)
    on(ch, '362/522')(two)
SHOULDER = ((0, '495/470'), ('218/191', '684/648'), ('405/365', '518/504'))

@on('?', '572/630')
def ask(s, c):
    s.flow('67.5;88/192', '62;80/160', ('89/122', '495/474', 90), ('307/326', '695;686/656', 0), ('496/515', '518/512', -90), ('370/394', '358/370', None), ('285/309', '201/240', -90), level=(1, 1))
    disc(s, '285/309', BASE)

CX_, CI = ('45/40', '694/760~761>766.3^29'), ('113.5;133/239~108;133>176.8', '613.3;606/561~699;673>632.3^29')
CY_, CJ = (-16, 726), ('46;62/141~46;62>106', '664;648/569~664;648>604')

@on('C', '723/775~758>764.5^29')
def C(s, c, thin=None):
    o, i = halves(s, thin); m = centre(o); horn(s, o, i, *(along(o[k], i[k], m, way_ * 1.5 * CUT, way_ * angle(1.5)) for k, way_ in (('tr', 1), ('br', -1))))
def halves(s, thin):
    if not thin: return quarters(s, CX_, CY_), quarters(s, CI, CJ)
    x0, x1, V, B = thin; return quarters(s, (x0, x1), CY_), quarters(s, (x0 + V, x1 - V), (B - 16, 726 - B))
def way(a): return cos(radians(a)), sin(radians(a))

def till_x(c, x): return [(q[1], q[0]) for q in till([(q[1], q[0]) for q in c], x)]

@on('G', '719/783~791>803^29')
def G_(s, c, thin=None):
    o, i = halves(s, thin); high, inner = along(o['tr'], i['tr'], centre(o), 1.5 * CUT, angle(1.5)); top_, x = s.z('355;357/376~370;376/392'), s.z('366/390~408/402^14'); T = thin[3] if thin else s.z('62;78/157')
    if thin: x, top_ = x - (62 - thin[2]) / 10, 355
    left = o['tl'][-1][0]; r = left + (high[-1][0] - left) * BASIS; d = o['br'][-1][0] - r; drawn_in = lambda e: [(e[0][0] + (x_ - e[0][0]) * (1 - d / (e[-1][0] - e[0][0])), y) for x_, y in e]
    bar = top_ - T; rise = till(drawn_in(i['br']), bar); l = r - T; low = till_x(drawn_in(o['br']), l)
    join(s, back(high), o['tl'], back(o['bl']), low, [low[-1], (l, 0)], [(l, 0), (r, 0)], [(r, 0), (r, top_)], [(r, top_), (x, top_)], [(x, top_), (x, bar)], [(x, bar), rise[-1]], back(rise), i['bl'], back(i['tl']), inner)

@on('S', '640/709')
def S(s, c):
    s.flow('68.25;89/194', '62;78/152', ('509/542', '543/507', 90 + angle()), ('313/351', '695;687/650', 180), ('137/170', '529/509', -90), ('322/358', '366/357', None), ('536/561', '185/204', -90), ('337/368', '15;23/60', 180), ('112/159', '182/207', 90 + angle()))

@on('J', '583/633')
def J(s, c):
    r, l, m, by, top, x = s.z('506/586'), s.z('428;420/390'), (s.z('271/301'), s.z('217/227')), s.z('46;62/141'), s.z('648;632/553'), s.z('356/316'); part_ = lambda y, far, side: arc((m[0], y), side, (far, m[1]), 90, .5523)
    o, i = along(part_(-16, 2 * m[0] - r, 180), part_(by, 2 * m[0] - l, 180), m, 180 + 1.5 * CUT, 180 + angle(1.5))
    join(s, [(r, 710), (r, m[1])], back(part_(-16, r, 0)), o, back(i), part_(by, l, 0), [(l, m[1]), (l, top)], [(l, top), (x, top)], [(x, top), (x, 710)])

@on('P', '655/698')
def P_(s, c):
    s.path('M 92/62 0 Y 710 X 361/386 h 603/665 498/475 v 361/386 299;289/238 X 178/258 Y 0 Z')
    s.path('M 178/258 361;367/394 X 361/366 h 528.6;513/465 498/475 v 361/366 648;632/553 X 178/258 Z', True)
G['h'] = pen.G['h']

def arm(s, x, y0, y1, wide, way):
    x, y0, y1 = (s.z(x), s.z(y0), s.z(y1))
    s.band(x, y0, x + way * (y0 - y1) * SLOPE, y1, wide)

def em(s, l, r, V, top, flat, T):
    l, r, V, top, flat, T = map(s.z, (l, r, V, top, flat, T)); foot = top * FOOT; half = (r - l) / 2; lean = .6
    for _ in range(30): h = T * hypot(1, lean); lean = (half - 1.5 * flat + h) / (top - foot)
    up = top - ((V + h) / 2 - flat) / lean; s.box(l, 0, l + V, up); s.box(r - V, 0, r, up); P = [(l, top - (h - flat) / lean), (l, top), (l + flat, top)]; s.poly(*P, (l + half, top - (half - flat) / lean), *[(l + r - x, y) for x, y in P[::-1]], (l + half + flat / 2, foot), (l + half - flat / 2, foot))
@on('M', '857/883')
def M(s, c): em(s, '92/60', '757;765/821', '66;86/196', 710, '50;65/132', '62;81.5/170')
MID = '355/355'

def plus(s, w):
    l, r, lo, hi = map(s.z, ('60/50', '500/550', '318/280', '392/417')); mid, half = (lo + hi) / 2, (r - l) / 2
    s.box(l, lo, r, hi)
    s.box('249;243/203', mid - half, '311;317/397', mid + half)

@on('+', '560/600')
def plus_(s, c):
    plus(s, c)

@on('−', '560/600')
def minus(s, c):
    s.box('60/50', '318/280', '500/550', '392/417')

@on('=', '560/600')
def equal(s, c):
    s.box('60/50', '402/400', '500/550', '476/520')
    s.box('60/50', '234/180', '500/550', '308/300')

@on('×', '560/600')
def times(s, c):
    s.band('70/50', '185/170', '390/370', '525/530', '100/180')
    s.band('390/370', '185/170', '70/50', '525/530', '100/180')

@on('*', '420/460')
def star(s, c):
    burst(s, s.z('210/230'), s.z('166/174'), s.z('32/45'))
def burst(s, x, r, t):
    for a in range(90, 450, 72):
        u, v = (cos(radians(a)), sin(radians(a)))
        s.poly(*[(x + u * p - v * q, 710 - r + v * p + u * q) for p, q in ((-t * .6, -t), (-t * .6, t), (r, t), (r, -t))])

@on('~', '560/600')
def wave(s, c, up=0):
    y = lambda v: s.z(v) + up
    s.flow('64.5;84/170', '60;80/132', ('98/104', y('246/226'), 90), ('192/208', y('386/394'), 0), ('368/392', y('280/272'), 0), ('462/496', y('420/440'), 90), level=(1, 1))

@on('≈', '560/600')
def waves(s, c):
    wave(s, c, s.z('96/112'))
    wave(s, c, -s.z('96/112'))

@on('≅', '560/600')
def congruent(s, c):
    wave(s, c, s.z('150/170'))
    s.box('60/50', '182/170', '500/550', '256/280')
    s.box('60/50', '14/0', '500/550', '88/110')

@on('∫', '420/500')
def integral(s, c):
    x = s.z('168/153')
    r = x + s.z('84/194')
    for spin in (0, 1):
        n = len(s.P)
        bend(s, x if spin else 0, r + s.z('148/140') if spin else s.z('84/194') + s.z('148/140'), 0, 500)
        s.P[n:] = [[[(a, 716 - b) if spin else (r - a, b - 150) for a, b in e][::-1] for e in k][::-1] for k in s.P[n:]]

@on('Y', '576/668')
def Y_(s, c):
    l, r, L, t, y = (s.z('-6/-10'), s.z('563;572/678'), s.z('66;86/196'), s.z('63.75;83/178'), s.z('295;292/262'))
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

def ampersand(s, V, B, e=0):
    z = s.z
    fx, sx, sy = (z('560/664'), z('212/254') - e, z('439/431'))
    way = degrees(atan2(sy, sx - fx))
    at = lambda y: fx + (sx - fx) * y / sy
    s.flow(V, B, (fx, 0, way), (sx, sy, way), (z('154/190') - e, z('566/556'), 90), (z('270/348'), z('686/662') + e, 0), (z('386/506') + e, z('570/562'), -90), (at(z('386/376')), z('386/376'), None), (z('86/126') - e, z('180/192'), -90), (z('264/330'), z('24/46') - e, 0), (z('550/676') + e, z('326/322'), 90), level=(1, 1))

@on('&', '638/772')
def and_(s, c):
    ampersand(s, '64.5;84/166~60;84>130', '56;76/122~56;78>108')

def at_sign(s, V, B):
    z, V, B = s.z, s.z(V), s.z(B); wide, l = z('760/800'), 51; r, top, low = l + wide, 680, -80; m, y = (l + r) / 2, (top + low) / 2; a, b, foot, head = l + z('210/176'), l + z('532/574'), z('128/108'), z('458/478'); x = b - V / 2
    turn = radians(22.2); s.flow(V, B, (x, head - 14, -90), (x, foot + (head - foot) * .33, -90), (x + (r - V / 2 - x) * .47, foot - 11 + B / 2, 0), (r - V / 2, y, 90), (m, top - B / 2, 180), (l + V / 2, y, -90), (m, low + B / 2, 0), (m + (wide - V) / 2 * sin(turn), y - (top - low - B) / 2 * cos(turn), 22.2), level=(1, 0))
    s.ring(a, b, foot, head); s.ring(a + V, b - V, foot + B, head - B, hole=True)

@on('§', '530/600')
def section(s, c, V='62;76/140', B='60;66/98', e=0):
    z = s.z
    f = 0.915
    cx, T, a = (z('265/300'), 430 * f, z('27.5/29'))
    cy = 726 - T
    q = tan(radians(a))
    m = z('101.6/112') * f
    x1, x2 = (z('-52/-50'), z('104/106'))
    way = [(z('143/159') + e, z('227/222') * f, 90), (0, T - z(B) / 2, 180), (-z('141/157') - e, z('249/250') * f + e * 0.8, -90), (x1, m - q * x1, -a), (x2, m - q * x2, -a), (z('175/187') + e, -z('47/58') * f - e, -90)]
    at = places(solve([tuple((radians(v) if i == 2 else v for i, v in enumerate(n))) for n in way])[2], 101)[0][72]
    s.flow(V, B, *[(cx + x, cy + y, g) for x, y, g in way], (cx - at.real, cy - at.imag, -149), level=(1, 0))
    n = len(s.P)
    s.P += [[[(2 * cx - x, 2 * cy - y) for x, y in g] for g in k] for k in s.P[:n]]
BARH = '74/132'

def over(s, x0, x1, y, tall=BARH):
    h = s.z(tall)
    y = s.z(y)
    s.box(s.z(x0), y - h / 2, s.z(x1), y + h / 2)

def beside(s, dx):
    s.P = [[[(x + dx, y) for x, y in e] for e in k] for k in s.P]

@on('ÐĐ', '748/790')
def Eth(s, c):
    pen.G['D'][0](s, 'D')
    beside(s, s.z('54/60'))
    over(s, '16/10', '318/372', '355/355')

@on('đ', '612/684~627>660^20')
def dbar(s, c):
    d(s, c)
    over(s, '330/300~345/284', '604/694~619>660^20', '628/631', '74/104')

@on('Ħ', '753/767')
def Hbar(s, c):
    pen.G['H'][0](s, 'H')
    beside(s, s.z('20/20'))
    over(s, '16/10', '737/757', '556/560')

@on('ħ', '598/650')
def hbar(s, c):
    pen.G['h'][0](s, 'h')
    beside(s, s.z('17/19'))
    over(s, '4/2', '330/372', '628/631', '74/104')

@on('Ł', '600/616')
def Lslash(s, c):
    pen.G['L'][0](s, 'L')
    beside(s, s.z('20/21'))
    stroke(s, '14/8', '262/270', '352/400', '446/520')

def stroke(s, x0, y0, x1, y1, thick='74/132'):
    x0, y0, x1, y1 = map(s.z, (x0, y0, x1, y1))
    h = s.z(thick) * hypot(1, (y1 - y0) / (x1 - x0)) / 2
    s.poly((x0, y0 - h), (x0, y0 + h), (x1, y1 + h), (x1, y1 - h))

@on('ł', '298/392')
def lslash(s, c):
    l(s, 'l')
    beside(s, s.z('15/15'))
    stroke(s, '4/6', '320/303', '278/342', '450/447')

def crossed(s, x0, y0, x1, y1, w):
    s.band(x0, y0, x1, y1, w)

@on('Ø', '739/800~806>809^29')
def Oslash(s, c):
    pen.G['O'][0](s, 'O')
    crossed(s, '74/66', '-30/-34', '576/576~643>619^29', '740/744', '88/158')

@on('ø', '573/648~611.5>624^21')
def oslash(s, c):
    pen.G['o'][0](s, 'o')
    crossed(s, '58/52', '-26/-30', '430/440~468>452^21', '556/570', '84/156')

@on('Þ', '655/698')
def Thorn(s, c):
    s.box('92/62', 0, '178/258', 710)
    s.path('M 92/62 118/104 Y 592/606 X 361/386 h 603/665 355 v 361/386 118/104 Z')
    s.path('M 178/258 197/256 X 361/366 h 513/465 355 v 361/366 513/454 X 178/258 Z', True)

@on('þ', '595/660~622>648^20')
def thorn(s, c):
    s.box('80/56', DEEP, '164/250', 710)
    bowl(s)

def leg(P): a, b = sorted({e[0][0] for e in P[-1] if abs(e[0][1]) < .01})[-2:]; return b, b - a

@on('ŋ', '581/631')
def eng(s, c):
    pen.G['n'][0](s, 'n')
    w, v = leg(s.P)
    s.path(f"M {w} 40/40 Y -58/-6 v {w - s.z('124/190')} {DEEP} X {s.z('300/230')} Y -102/-39 X {w - v - s.z('44/30')} h {w - v} -58/4 Y 40/40 Z")

@on('Ŋ', '743/755')
def Eng(s, c):
    pen.G['N'][0](s, 'N')
    w = max(q[0] for g in s.P for e in g for q in e)
    v = s.z('86/196') if s.t >= -.2 else 64 - 105 * (-.2 - s.t)
    s.path(f"M {w} 40/40 Y -58/-6 v {w - s.z('124/190')} {DEEP} X {s.z('430/330')} Y -102/-39 X {w - v - s.z('44/30')} h {w - v} -58/4 Y 40/40 Z")

@on('ŧ', '396/476')
def tbar(s, c):
    t(s, 't')
    over(s, '63/40', '325/448', '268/262')

@on('Ŧ', '552/631')
def Tbar(s, c):
    pen.G['T'][0](s, 'T')
    over(s, '112/80', '440/551', '330/320')

@on('µ', '587/650')
def micro(s, c):
    pen.G['u'][0](s, 'u')
    s.box('80/56', DEEP, '164/250', 200)

@on('Æ', '960/1060')
def AE(s, c):
    x = s.z('470/500')
    s.box(x, 0, x + s.z('86/196'), 710)
    s.box(x, '632/553', '890/985', 710)
    s.box(x, '318/278', '878/970', '395/434')
    s.box(x, 0, '898/994', '78/157')
    k = s.z('88/190') * 1.13
    s.band('20/18', 0, x - s.z('30/20'), 710, k)
    s.box(x - s.z('30/20'), '632/553', x + 20, 710)
    s.box('250/260', '318/278', x + 20, '395/434')

@on('Œ', '1080/1140~1118>1135^15')
def OE(s, c):
    x = s.z('560/530~598>575.5^15')
    s.path(f'M {x + 40} 710 X 364/389~402/389^15 h 45/40 355 v 364/389~402/389^15 0 X {x + 40} Y 78/157 X 364/387~402/387^15 h 133/239~133>176.8 355 v 364/387~402/387^15 632/553 X {x + 40} Z')
    s.box(x, 0, x + s.z('86/196'), 710)
    s.box(x, '632/553', '1010/1066~1048>1063.5^15', 710)
    s.box(x, '318/278', '998/1050~1036>1050^15', '395/434')
    s.box(x, 0, '1018/1076~1056>1072.5^15', '78/157')

@on('œ', '938/1040')
def oe(s, c):
    pen.G['o'][0](s, 'o')

@on('æ', '890/985')
def ae(s, c): storeys(s, '200', '200')

@on('ß', '610/680')
def eszett(s, c, V='84/190', B='75/112~62;78>116', e=0, h=None):
    h = e if h is None else h
    x = s.z('122/153') - e
    z = s.z
    s.flow(V, B, (x, 0, 90), (x, '500/480', 90), ('306/340', z('684.5/668') + h, 0), (z('478/495') + e, '552/528', -90), ('330/330', '397/392', 180), ('262/280', '397/392', 180))
    s.flow(V, B, ('262/280', '397/392', 0), ('330/330', '397/392', 0), (z('524/555') + e, '205/214', -90), ('300/330', z('25.5/44') - h, 180), ('262/280', z('25.5/44') - h, 180))

@on('ẞ', '676/726')
def cap_eszett(s, c, n=('86/196', '78/146', '136/161', '392/368', '556/620', '96/190', '300/360', '510/470', '330/360', '372/388', '569/575', '200/206', '350/380', '23/59')):
    V, B, x, m, end, w, left, y0, x0, x1, far, mid, x2, foot = map(s.z, n); low, top = m + B / 2, 710 - B; k = (end - w - left) / (top - low)
    s.flow(V, B, (x, 0, 90), (x, y0, 90), (x0, 710 - B / 2, 0), (end, 710 - B / 2, 0))
    s.poly((left, low), (end - w, top), (end - w + k * B / 4, top + B / 4), (end, top + B / 4), (end, top), (end - k * (top - low + B * .7), low - B * .7), (left, low - B * .7))
    s.flow(V, B, (left, m, 0), (x1, m, 0), (far, mid, -90), (x2, foot, 180), (left, foot, 180))

@on('ð', '573/648')
def eth(s, c):
    s.ring('44/32', '529/616', '-16', '400/410')
    s.ring('113.4;131/229', '444.6;442/419', '46;59/108', '336;325/290', hole=True)
    s.flow('66.75;87/197', '60;76/120', ('196/190', '690/668', -30), ('480.6;485.5/517.5', '194/199', -90))
    stroke(s, '206/170', '536/500', '470/500', '640/636', '62;62/88')

@on('±', '560/600')
def plusminus(s, c):
    G['+'][0](s, '+')
    s.P = [[[(x, y + s.z('70/66')) for x, y in e] for e in k] for k in s.P]
    s.box('60/50', 0, '500/550', s.z(BARH))

@on('∓', '560/600')
def minusplus(s, c):
    G['±'][0](s, '±')
    s.turn('560/600', '710/697')

@on('÷', '560/600')
def divide(s, c):
    G['−'][0](s, '−')
    mid = sum((y for k in s.P[0] for x, y in k)) / sum((len(k) for k in s.P[0]))
    [disc(s, s.z('280/300'), mid + d, '100/170') for d in (s.z('178/212'), -s.z('178/212'))]

@on('≠', '560/600')
def notequal(s, c):
    G['='][0](s, '=')
    s.band('160/140', '96/60', '330/336', '614/650', '78/136')

@on('‰', '1160/1310')
def permille(s, c):
    G['%'][0](s, '%')
    s.ring('830/910', '1120/1280', '-16/-16', '340/350')
    s.ring(s.z('830/910') + s.z('74/130'), s.z('1120/1280') - s.z('74/130'), s.z('-16') + s.z('70/100'), s.z('340/350') - s.z('70/100'), hole=True)

@on('¿', '572/630')
def ask_turned(s, c):
    G['?'][0](s, '?')
    w = s.z('572/630')
    s.P = [[[(w - x, 530 - y) for x, y in e] for e in k] for k in s.P]
S22 = 0.40403

def pair22(s, l, y_open, y_meet, wide, flat):
    l, w, f = (s.z(l), s.z(wide), s.z(flat))
    run = abs(s.z(y_open) - s.z(y_meet)) * S22
    m = l + run
    s.band(l, y_open, m, y_meet, wide)
    s.band(m + f - w + run, y_open, m + f - w, y_meet, wide)
    return m + f - w + run + w

def A22(s, c):
    r = pair22(s, '20/18', 0, 710, '67.5;88/190', '80;98/205')
    lo, hi = (s.z('222;205/117'), s.z('284;283/269'))
    i = s.z('20/18') + (lo + hi) / 2 * S22 + s.z('33;44/95')
    s.box(i, lo, r + s.z('20/18') - i, hi)

def V22(s, c):
    pair22(s, '20/18', 710, 0, '68.25;89/192', '80;99/206')

def v22(s, c):
    pair22(s, '22/20', X, 0, '66.75;87/190', '78;97/204')

def y22(s, c, l='22/20', w='66.75;87/187', W='69;90/190', lo='-93/-66', up='-66/-10', tail='-102/-39'):
    t = s.z(X)
    l, w, W, lo, up, tail = map(s.z, (l, w, W, lo, up, tail))
    run = t * S22
    a = l + 2 * run + s.z('12;9/14')
    b = a + W
    at = lambda x, y: x - (t - y) * S22
    foot = t - (a - l) / (2 * S22)
    s.path(f"M {a} {t} X {b} L {at(b, lo)} {lo} C {at(a, up) - s.z('36/30')} {DEEP} {180 + 68} 180 X {at(a, up) - s.z('112/160')} Y {tail} X {at(a, up) - s.z('56/84')} C {at(a, up)} {up} 0 68 Z")
    s.band(l, t, at(a, foot), foot, w)

def percent22(s, c):
    for a, b, y0, y1 in (('40/30', '330/390', '370/360', '726/726'), ('470/510', '760/870', '-16/-16', '340/350')):
        s.ring(a, b, y0, y1)
        s.ring(s.z(a) + s.z('74/130'), s.z(b) - s.z('74/130'), s.z(y0) + s.z('70/100'), s.z(y1) - s.z('70/100'), hole=True)
    s.band('217/212', 0, '504/499', 710, '78/150')

def at_cut(s, c):
    at_sign(s, '56;69/104', '52;64/92')
G['@'] = (at_cut, '862/902')
G['%'] = (percent22, '800/900')
G['A'] = (A22, '712/806')
G['V'] = (V22, '711/807')
G['v'] = (v22, '566/688')
G['y'] = (y22, '567/690')
