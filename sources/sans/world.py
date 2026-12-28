from math import hypot
from mono.world import SAME as ALIKE, script
from . import light
from .pen import G, arch, on
from .shapes import CHI, CLO, DEEP, HI, LO, S22, back, bend, bowl, join, quarters, till

TAIL, X = '-132/-124', '530/540'
CAPS, SMALLS = ('88/198', '90/200', '78/157'), ('84/194', '86/196', '74/137')

def pen(c): return CAPS if c.isupper() else SMALLS
def top(c): return 710 if c.isupper() else X
def edge(c): return '92/62' if c.isupper() else '80/56'
def thick(s, v, fine=22):
    if s.t >= -.2: return s.z(v)
    a = held(s, v); return a + (fine - a) * (-.2 - s.t) / .4
def pens(s, c): V, W, B = pen(c); return thick(s, V, 24), thick(s, W, 24), thick(s, B)
def slash(s, c, x0, y0, x1, y1, k=.95):
    x0, y0, x1, y1 = map(s.z, (x0, y0, x1, y1)); v = pens(s, c)[0] * (k if s.t >= 0 else 1 - (1 - k) * max(0, 1 + s.t * 5)); w = v * hypot(x1 - x0, y1 - y0) / abs(y1 - y0); s.poly((x0 - w / 2, y0), (x1 - w / 2, y1), (x1 + w / 2, y1), (x0 + w / 2, y0))
def held(s, v): t = s.t; s.t = max(t, -.2); v = s.z(v); s.t = t; return v
def post(s, c, x, y0, y1): x = s.z(x); s.box(x, y0, x + pens(s, c)[0], y1)
def rail(s, c, x0, x1, y): y = s.z(y); s.box(x0, y, x1, y + pens(s, c)[2])
def lid(s, c, x0, x1): s.box(x0, s.z(top(c)) - pens(s, c)[2], x1, top(c))
def over(s, x0, x1, y): h, y = thick(s, '74/132') / 2, s.z(y); s.box(x0, y - h, x1, y + h)
def mid(s, c): return (s.z(top(c)) - pens(s, c)[2]) / 2 + (8 if c.isupper() else 4)
def foot(s, c, x0, x1): x1, B = s.z(x1), pens(s, c)[2]; s.box(x0, 0, x1, B); s.box(x1 - thick(s, '80/170'), TAIL, x1, B)
def soft(s, c, x0, x1, y0, y1):
    V, W, B = pens(s, c); x0, x1, y0, y1 = map(s.z, (x0, x1, y0, y1)); h = (y0 + y1) / 2; m = max(x0 + V + 12, x1 - (y1 - y0) / 2 * 1.14)
    s.path(f'M {x0} {y0} Y {y1} X {m} h {x1} {h} v {m} {y0} Z'); s.path(f'M {x0 + V} {y0 + B} X {m} h {x1 - W} {h} v {m} {y1 - B} X {x0 + V} Z', True)
def hung(s, x, end, tall, y=0):
    n = len(s.P); x, end = s.z(x), s.z(end); bend(s, -x - s.z('84/194'), -end, 0, s.z(tall) - y); s.P[n:] = [[[(-a, b + y) for a, b in e][::-1] for e in k][::-1] for k in s.P[n:]]
def shoulder(s, dx, lift, low, turned=None, wide=0):
    arch(s, '150/220', '404/390', '300;322/390', '417/381', '300;304/319', '501/575', '317/280', '80/56'); dx, lift, low, wide, a, b = map(s.z, (dx, lift, low, wide, '164/250', '417/381')); s.P[-1] = [[(x + dx + wide * max(0, min(1, (x - a) / (b - a))), low if y == 0 else y + lift) for x, y in e] for e in s.P[-1]]
    if turned: w, t = map(s.z, turned); s.P[-1] = [[(w - x, t - y) for x, y in e] for e in s.P[-1]]
def cup(s, c, x0, x1, low, y, short=None, half=False):
    V, W, B = pens(s, c); x0, x1, low, y, t = map(s.z, (x0, x1, low, y, top(c))); m = (x0 + x1) / 2; u = s.z(short) if short else t; s.path(f'M {x0} {t} X {x0 + V} Y {y} v {m} {low + B} h {x1 - V} {y} Y {u} X {x1} Y {y} v {m} {low} h {x0} {y} Z')
def turned(s, wide, tall): s.turn(held(s, wide), tall)

@on('П', '713/727')
def pe(s, c, r='533/467'): post(s, c, edge(c), 0, top(c)); post(s, c, r, 0, top(c)); lid(s, c, edge(c), s.z(r) + pens(s, c)[0])
on('п', '573/625')(lambda s, c: pe(s, c, '409/375'))
@on('н', '573/625')
def en(s, c): post(s, c, '80/56', 0, X); post(s, c, '409/375', 0, X); rail(s, c, '80/56', '449/415', mid(s, c))
@on('Ц', '734/778')
def tse(s, c, r='527/461', end='712/764'): post(s, c, edge(c), 0, top(c)); post(s, c, r, 0, top(c)); foot(s, c, edge(c), end)
on('ц', '594/666')(lambda s, c: tse(s, c, '399/365', '574/654'))
@on('Џ', '713/727')
def dzhe(s, c, r='533/467', m='356.5/363.5'): post(s, c, edge(c), 0, top(c)); post(s, c, r, 0, top(c)); rail(s, c, edge(c), s.z(r) + pens(s, c)[0], 0); m, h = s.z(m), s.z('42/90'); s.box(m - h, TAIL, m + h, pen(c)[2])
on('џ', '573/625')(lambda s, c: dzhe(s, c, '409/375', '286.5/312.5'))
def three(s, c, m, r, end=None):
    for x in (edge(c), m, r): post(s, c, x, 0, top(c))
    foot(s, c, edge(c), end) if end else rail(s, c, edge(c), s.z(r) + pens(s, c)[0], 0)
on('Ш', '950/1056')(lambda s, c: three(s, c, '431/429', '770/796'))
on('Щ', '982/1134')(lambda s, c: three(s, c, '434/441', '776/820', '961/1120'))
on('ш', '808/944')(lambda s, c: three(s, c, '362/375', '644/694'))
on('щ', '826/984')(lambda s, c: three(s, c, '359/372', '638/688', '807/972'))
@on('И', '743/755')
def i_(s, c): G['N'][0](s, 'N'); s.flip(held(s, '743/755'))
@on('и', '589/651')
def ii(s, c): post(s, c, '80/56', 0, X); post(s, c, '425/401', 0, X); slash(s, c, '433/492', X, '156/158', 0)

@on('Г', '556/590')
def ge(s, c, end='528/572'): post(s, c, edge(c), 0, top(c)); lid(s, c, edge(c), end)
on('г', '420/476')(lambda s, c: ge(s, c, '400/462'))
def raised(s, c, end): end = s.z(end); ge(s, c, end); s.box(end - s.z('78/160'), s.z(top(c)) - s.z(pen(c)[2]), end, s.z(top(c)) + s.z('104/90'))
on('Ґ', '560/594')(lambda s, c: raised(s, c, '528/572')); on('ґ', '424/480')(lambda s, c: raised(s, c, '400/462'))
def barred(s, c, letter, dx, x0, x1, y): G[letter][0](s, letter); dx = s.z(dx); s.P = [[[(x + dx, y_) for x, y_ in e] for e in k] for k in s.P]; over(s, x0, x1, y)
on('Ғ', '580/614')(lambda s, c: barred(s, c, 'Г', '24/24', '14/10', '440/470', '352/352')); on('ғ', '444/500')(lambda s, c: barred(s, c, 'г', '24/24', '10/8', '340/390', '262/262'))
on('Ө', '739/800')(lambda s, c: barred(s, c, 'O', 0, '90/110', '649/690', '355/355')); on('ө', '573/648')(lambda s, c: barred(s, c, 'o', 0, '86/110', '487/538', '265/270'))
on('Ұ', '576/668')(lambda s, c: barred(s, c, 'Y', 0, '110/90', '447/578', '190/180'))
@on('ү', '576/668')
def straight(s, c): G['Y'][0](s, 'Y'); s.P = [[[(x, y - 180) for x, y in e] for e in k] for k in s.P]
on('ұ', '576/668')(lambda s, c: barred(s, c, 'ү', 0, '110/90', '447/578', '-10/-10'))

@on('Ь', '632/690')
def yer(s, c, x='92/62', r='584/652', h='412/430'): post(s, c, x, 0, top(c)); soft(s, c, x, r, 0, h)
on('ь', '534/604')(lambda s, c: yer(s, c, '80/56', '496/572', '318/330'))
@on('Ъ', '758/824')
def hard(s, c, x='206/188', r='710/786', h='412/430'): yer(s, c, x, r, h); lid(s, c, '12/8', s.z(x) + 40)
on('ъ', '624/722')(lambda s, c: hard(s, c, '170/174', '586/690', '318/330'))
@on('Ы', '830/930')
def yery(s, c, r='540/574', h='412/430', x='650/670'): yer(s, c, edge(c), r, h); post(s, c, x, 0, top(c))
on('ы', '708/830')(lambda s, c: yery(s, c, '456/512', '318/330', '544/580'))
@on('Б', '652/700')
def be_(s, c): yer(s, c, r='602/662', h='428/444'); lid(s, c, '92/62', '548/600')
@on('в', '546/616')
def ve(s, c): m = s.z('230/196'); soft(s, c, '80/56', '484/556', m, X); soft(s, c, '80/56', '508/584', 0, m + s.z('74/137'))
@on('Њ', '1010/1104')
def nje(s, c, m='500/420', r='962/1066', h='412/430'): post(s, c, edge(c), 0, top(c)); y = s.z(h) - s.z(pen(c)[2]); rail(s, c, edge(c), s.z(m) + 40, y); yer(s, c, m, r, h)
on('њ', '846/964')(lambda s, c: nje(s, c, '400/352', '808/932', '318/330'))

@on('Л', '698/738')
def el(s, c, x='172/132', r='518/478', end='10/8'): hung(s, x, end, top(c)); post(s, c, r, 0, top(c)); lid(s, c, x, s.z(r) + pens(s, c)[0])
on('л', '570/634')(lambda s, c: el(s, c, '146/122', '406/384', '8/6'))
@on('Љ', '1016/1104')
def lje(s, c, x='160/126', m='476/420', r='968/1066', h='412/430'): hung(s, x, '10/8', top(c)); lid(s, c, x, s.z(m) + 40); yer(s, c, m, r, h)
on('љ', '852/966')(lambda s, c: lje(s, c, '138/116', '386/354', '814/934', '318/330'))
@on('Д', '748/802')
def de(s, c, x='106/92', r='532/496', end='732/790'):
    h = s.z(top(c)); d = h * .19438; w = pens(s, c)[0]; x = s.z(x) + w / 2; slash(s, c, x, 0, x + d, h, 1); post(s, c, r, 0, top(c)); lid(s, c, x + d, s.z(r) + pens(s, c)[0]); l = s.z('16/12'); end = s.z(end); rail(s, c, l, end, 0); f, B = thick(s, '80/170'), pens(s, c)[2]
    for a in (l, end - f): s.box(a, TAIL, a + f, B)
on('д', '608/700')(lambda s, c: de(s, c, '84/78', '422/410', '592/688'))

def star(s, c, m, far, low):
    m, far, low, h = map(s.z, (m, far, low, top(c))); y = h / 2 + 5; w = pens(s, c)[0]; post(s, c, m - w / 2, 0, top(c)); a, b = far - w * .7, low - w * .7
    for d in (1, -1): slash(s, c, m - d * w * .2, y - w * .2, m + d * a, h, .87); slash(s, c, m - d * w * .2, y + w * .2, m + d * b, 0, .87)
on('Ж', '900/1064')(lambda s, c: star(s, c, '450/532', '432/524', '446/534'))
on('ж', '764/924')(lambda s, c: star(s, c, '382/462', '364/456', '378/464'))
@on('к', '576/676')
def ka(s, c): G['k'][0](s, 'k'); s.P[0] = [[(x, min(y, s.z(X))) for x, y in e] for e in s.P[0]]
@on('м', '716/806')
def em(s, c):
    m = s.z('358/403'); d = s.z(X) * S22; post(s, c, '80/56', 0, X); post(s, c, '552/556', 0, X)
    slash(s, c, m - d, X, m, 0, .93); slash(s, c, m + d, X, m, 0, .93)
def tailed(s, c, letter, a, b): G[letter][0](s, letter); foot(s, c, a, b)
on('Қ', '672/760')(lambda s, c: tailed(s, c, 'K', '540/530', '658/752')); on('қ', '604/712')(lambda s, c: tailed(s, c, 'к', '470/470', '590/704'))
on('Ҳ', '640/772')(lambda s, c: tailed(s, c, 'X', '533;500/530', '610;610/764')); on('ҳ', '617/716')(lambda s, c: tailed(s, c, 'x', '482;448/470', '590;590/708'))
on('Ҷ', '683/754')(lambda s, c: tailed(s, c, 'Ч', '482/440', '661/740')); on('ҷ', '579/661')(lambda s, c: tailed(s, c, 'ч', '394/364', '559/649'))
on('Җ', '921/1088')(lambda s, c: tailed(s, c, 'Ж', '772;790/805', '890;890/1080')); on('җ', '785/950')(lambda s, c: tailed(s, c, 'ж', '640;655/670', '756;756/942'))
on('Ң', '734/778')(lambda s, c: tailed(s, c, 'H', '535/469', '712/764')); on('ң', '594/666')(lambda s, c: tailed(s, c, 'н', '409/375', '574/654'))

@on('Ч', '662/700')
def che(s, c, wide='646/690', t='808/812', r='482/440', more='66/56'): post(s, c, r, 0, top(c)); shoulder(s, 0, 0, s.z(t) - s.z(top(c)), (wide, t), more)
on('ч', '558/614')(lambda s, c: che(s, c, '558/614', '718/724', '394/364', 0))
@on('Һ', '650/700')
def shha(s, c): post(s, c, '92/62', 0, 710); shoulder(s, '16/10', '-84/-84', 0, None, '52/48')
def tshe(s, c, low): lid(s, c, '12/8', '590/640'); post(s, c, '180/172', 0, 710); shoulder(s, '104/120', '-84/-84', low, None, '60/52')
on('Ћ', '740/806')(lambda s, c: tshe(s, c, 0))
@on('Ђ', '740/806')
def dje(s, c): tshe(s, c, 0); hung(s, s.z('581/553'), '402/378', 61, DEEP)
@on('ђ', '598/650')
def dje_(s, c): G['ħ'][0](s, 'ħ'); hung(s, '434/400', '270/236', 61, DEEP)

@on('Є', '703/755')
def ye(s, c): G['C'][0](s, 'C'); over(s, '80/110', '520/540', '355/355')
@on('Э', '703/755')
def e_(s, c): ye(s, c); s.flip(held(s, '703/755'))
@on('є', '546/622')
def ye_(s, c): G['c'][0](s, 'c'); over(s, '80/100', '400/440', '265/270')
@on('э', '546/622')
def e_s(s, c): ye_(s, c); s.flip(held(s, '546/622'))
@on('Ә', '739/800')
def schwa(s, c):
    a, b = '316/277', s.z('394/434'); s.path(f'M 694/760 {a} Y 354 v 369.5/400 726 h 45/40 354 v 369.5/400 -16 h 661/726 {CLO} L 587;572/520 {CLO} v 369.5/400 46;62/141 C 112;136/243 {a} 180 92 Z')
    i = quarters(s, ('108;133/239', '618.8;606/561'), ('46;62/141', '664;648/569')); join(s, back(till(i['tl'], b)), till(i['tr'], b), hole=True); turned(s, '739/800', 710)
@on('ә', '568/643')
def schwa_(s, c): G['e'][0](s, 'e'); turned(s, '568/643', X)

@on('Ю', '1000/1086')
def yu(s, c): post(s, c, '92/62', 0, 710); over(s, '92/62', '378/430', '355/355'); s.ring('316/310', '955/1046', -16, 726); s.ring('379;404/509', '873;867/847', '46;62/141', '664;648/569', hole=True)
@on('ю', '800/918')
def yu_(s, c): post(s, c, '80/56', 0, X); over(s, '80/56', '325/372', '265/270'); s.ring('272/302', '756/886', '-12', '542/552'); s.ring('328;359/499', '668;668/687', '49;68/127', '479;462/413', hole=True)
@on('Ф', '838/930')
def ef(s, c, a='44/36', b='794/894', y0='84/84', y1='626/626', p0=0, p1=710): W, B = s.z('62;88/190'), s.z('62;78/140'); s.ring(a, b, y0, y1); s.ring(s.z(a) + W, s.z(b) - W, s.z(y0) + B, s.z(y1) - B, hole=True); post(s, c, (s.z(a) + s.z(b) - pens(s, c)[0]) / 2, p0, p1)
on('ф', '780/886')(lambda s, c: ef(s, c, '44/32', '736/854', '-12', '542/552', DEEP, 710))

def bows(s, V, B, l, r, m, x, lo, hi, mid_, cut):
    z = s.z; b = z(B) / 2; l, r, m, x, lo, hi, y, cut = map(z, (l, r, m, x, lo, hi, mid_, cut)); v = z(V) / 2; g = z('22/20')
    s.flow(V, B, (l + v + g, hi - cut, 90), (m, hi - b, 0), (r - v - g, (hi + y) / 2, -90), (m, y, 180), (x, y, 180), level=(1, 0)); s.flow(V, B, (x, y, 0), (m, y, 0), (r - v, (lo + y) / 2, -90), (m, lo + b, 180), (l + v, lo + cut, 90), level=(0, 1))
on('З', '636/704')(lambda s, c: bows(s, '62;89/192', '62;78/146', '38/30', '596/670', '312/340', '236/250', -16, 726, '366/360', '190/206'))
on('з', '512/596')(lambda s, c: bows(s, '62;85/184', '61;74/120', '32/26', '476/566', '250/290', '190/216', -12, '542/552', '272/272', '146/160'))
@on('ε', '512/596')
def epsilon(s, c): G['з'][0](s, 'з'); s.flip(held(s, '512/596'))

@on('Я', '672/714')
def ya(s, c, r='603/665', hip='289/238', end='570/570', wide='672/714'): post(s, c, edge(c), 0, top(c)); soft(s, c, edge(c), r, hip, top(c)); end, hip = s.z(end), s.z(hip) + pens(s, c)[2] / 2; slash(s, c, end, 0, end - hip * .6, hip); s.flip(held(s, wide))
on('я', '554/624')(lambda s, c: ya(s, c, '510/590', '192/168', '472/490', '554/624'))
@on('б', '573/648')
def be(s, c): s.ring('44/32', '529/616', '-12', '440/446'); s.ring('109;132/231', '449;441/417', '49;65/112', '379;363/322', hole=True); s.flow('65;88/199', '61;76/132', ('88/131.5', '214/217', 90), ('236/270', '618/590', None), ('492/560', '672/644', 0))
@on('У', '580/694')
def u_(s, c): G['y'][0](s, 'y'); k = 710 / (s.z(X) - DEEP) if s.t >= 0 else 710 / 706; s.P = [[[(x + 5, (y - DEEP) * k) for x, y in e] for e in g] for g in s.P]

def legs(s, c, bar=None):
    G['A'][0](s, 'A'); s.P.pop(); P = [p for k in s.P for e in k for p in e]
    if bar: l, r = min(P)[0], max(P)[0]; w = max(x for e in s.P[0] for x, y in e if y == 0) - l; rail(s, c, l + w * .6, r - w * .6, 0)
on('Λ', '712/806')(legs); on('Δ', '712/806')(lambda s, c: legs(s, c, True))
@on('λ', '462/558')
def lam(s, c): x = s.z('124/172'); at = lambda y: x + (710 - y) * S22; slash(s, c, x, 710, at(0), 0, 1); slash(s, c, at(430) - 430 * S22, 0, at(430), 430, 1)
@on('Θ', '739/800')
def theta(s, c): G['O'][0](s, 'O'); over(s, '208/270', '531/530', '355/355')
@on('θ', '588/668')
def theta_(s, c): s.ring('50/36', '538/632', -12, 722); s.ring('115;138/232', '455;450/436', '50;66/126', '660;644/584', hole=True); over(s, '90/110', '498/558', '355/355')
@on('Ξ', '620/680')
def xi(s, c): lid(s, c, '48/40', '572/640'); over(s, '94/90', '526/590', '360/360'); rail(s, c, '40/34', '580/646', 0)
@on('Σ', '612/684')
def sigma(s, c): v = pens(s, c)[0]; a, t = s.z('48/40'), s.z('290/300'); w = v * hypot(355, t - a) / 355; lid(s, c, a, '562/636'); rail(s, c, a, '572/650', 0); s.poly((a, 710), (t, 355), (a, 0), (a + w, 0), (t + w, 355), (a + w, 710))
@on('Ψ', '800/900')
def psi(s, c): cup(s, c, '50/40', '750/860', '172/160', '440/440'); post(s, c, '356/351', 0, 710)
@on('ψ', '790/906')
def psi_(s, c): cup(s, c, '66/44', '724/862', -12, '262/270'); post(s, c, '353/356', DEEP, X)
@on('Ω', '760/860')
def omega(s, c):
    x = s.z('254/216'); W = s.z('760/860'); b = s.z('78/157'); v = s.z('90/200') / 2; f, g = s.z('.74;.43/.43'), s.z('.05;.45/.45'); s.flow('62;90/200', '62;78/157', (x + b * f, b * g, 128), ('92/138', '400/392', 90), (W / 2, '687/647', 0), (W - s.z('92/138'), '400/392', -90), (W - x - b * f, b * g, -128), level=(1, 1)); e = x + b * f + v * 1.27 - 2; l = s.z('48/38'); rail(s, c, l, e, 0); rail(s, c, W - e, W - l, 0)

@on('α', '595/660')
def alpha(s, c): bowl(s); s.box('80/56', 0, '164/250', X); s.flip('595/660')
@on('β', '610/680')
def beta(s, c):
    G['ß'][0](s, 'ß'); k = (-.2 - s.t) / .4; V, B = (s.z('84/190'), s.z('75/112')) if s.t >= 0 else (62 - 40 * k, 60 - 39 * k); x, y = s.z('122/153') - (84 - V) / 2 * (s.t < 0), s.z('25.5/44') - (75 - B) / 2 * (s.t < 0); s.box(x - V / 2, DEEP, x + V / 2, 300); s.box(x, y - B / 2, '300/320', y + B / 2)
@on('η', '581/631')
def eta(s, c): post(s, c, '80/56', 0, X); shoulder(s, 0, 0, DEEP)
@on('ι', '268/362')
def iota(s, c): bend(s, '80/58', '248/346', 0, X)
@on('τ', '478/566')
def tau(s, c): lid(s, c, '14/10', '456/548'); bend(s, '182/176', '400/480', 0, X)
@on('т', '488/560')
def te(s, c): lid(s, c, '14/10', '474/550'); post(s, c, '202/183', 0, X)
@on('π', '614/700')
def pi(s, c): lid(s, c, '14/10', '600/690'); post(s, c, '108/84', 0, X); post(s, c, '422/422', 0, X)
@on('ρ', '573/648')
def rho(s, c): G['o'][0](s, 'o'); s.box('44/32', DEEP, '109;132/231', '265/270')
@on('σ', '606/700')
def sig(s, c): s.ring('44/32', '529/616', -12, X); s.ring('109;132/231', '449;441/417', '49;68/127', '469;456/403', hole=True); lid(s, c, '286/324', '592/692')
@on('υ', '569/625')
def upsilon(s, c): cup(s, c, '76/52', '493/573', -12, '250/252')
@on('χ', '524/630')
def chi(s, c): a, b = s.z('62/106'), s.z('462/524'); slash(s, c, a, X, b, DEEP, 1); slash(s, c, b, X, a, DEEP, 1)
@on('ω', '790/916')
def om(s, c): n = s.z('790/916'); cup(s, c, '66/44', s.z('437/555'), -12, '232/240', '400/390'); s.P.append([[(n - x, y) for x, y in e][::-1] for e in s.P[-1]][::-1])

def end(x): return (x, '-26/-20', -90), ('330/340', '-139/-118', 180)
@on('ζ', '448/562')
def zeta(s, c): s.box('60/50', '636/584', '470/548', 710); s.flow('62;86/190', '62;74/120', ('407;402/398', '700;672/648', -140), ('87/127', '240/240', -90), ('280/310', '44/60', 0), *end('428/468'), level=(1, 0))
@on('ξ', '466/582')
def xi_(s, c): V, B = '62;86/190', '62;74/120'; s.flow(V, B, ('452/530', '673/650', 180), ('300/320', '673/650', 180), ('112/146', '537/530', -90), ('300/320', '400/410', 0), ('420/490', '400/410', 0)); s.flow(V, B, ('300/320', '400/410', 180), ('87/127', '216/220', -90), ('280/310', '44/60', 0), *end('436/476'))
@on('ς', '530/610')
def final(s, c): s.flow('62;86/190', '62;74/120', ('462/500', HI, 100), ('286/320', '505/492', 180), ('87/127', '262/270', -90), ('290/320', '44/60', 0), *end('446/486'), level=(1, 0))
@on('δ', '573/648')
def delta(s, c): s.ring('44/32', '529/616', '-12', '430/436'); s.ring('109;132/231', '449;441/417', '49;65/112', '369;353/312', hole=True); s.flow('62;88/194', '61;76/118', ('480/540', '672/651', 180), ('320/350', '672/651', 180), ('156/188', '586/556', -90), ('330/350', '432/418', None), ('485.5/516.5', '205/210', -90))

light.SELF |= set('ИкУΛΔβүҰұҚқҲҳҖҗЖжДдимΣχλЯя')
SAME = {a: b for a, b in ALIKE.items() if a not in G} | {'ʼ': '’'}
KIND = {}
for c in [*G, *SAME]: KIND.setdefault(SAME.get(c, c), set()).add(script(ord(c)))
def kinds(c): return KIND.get(SAME.get(c, c), set()) | {script(ord(c))}
def meet(a, b): return not a.isalpha() or not b.isalpha() or bool(kinds(a) & kinds(b))
