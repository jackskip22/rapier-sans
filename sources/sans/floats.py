from math import hypot
SQUARE = '+−=×÷±<>≤≥~≈✕≠≡'
ARROWS, AT = '←→↑↓↔↕↖↗↘↙⇐⇒⇔↵', '@'
DASHES, ROUND = '-‐‒–—', '•·'
def closer(w): return {800: 62, 900: 62.5, 1000: 80.5}.get(w, 0)
CROSS = .85
THREE = .85
ALL = SQUARE + DASHES + ROUND + ARROWS + AT
NAMES = 'plus minus equal multiply divide plusminus less greater lessequal greaterequal asciitilde approxequal crossmark notequal equivalence hyphen hyphentwo figuredash endash emdash bullet periodcentered arrowleft arrowright arrowup arrowdown arrowboth arrowupdn arrownw arrowne arrowse arrowsw arrowdblleft arrowdblright arrowdblboth arrowreturn'.split()
CASED = {f'{name}.case': c for name, c in zip(NAMES, SQUARE + DASHES + ROUND + ARROWS, strict=True)}
LIFT = 355
THICK = [None]

def poly(*p): return [[a, b] for a, b in zip(p, p[1:] + p[:1])]
def box(x0, y0, x1, y1): return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))
def size(P): xs = [x for g in P for e in g for x, _ in e]; ys = [y for g in P for e in g for _, y in e]; return min(xs), max(xs), min(ys), max(ys)
def mapped(P, x, y): return [[[(x(u), y(v)) for u, v in e] for e in g] for g in P]

def cross(left, low, side, t):
    k = t / 2 ** .5; a, c, b, d = left, left + side, low, low + side
    return [poly((a, d - k), (a + k, d), (c, b + k), (c - k, b)), poly((a + k, b), (a, b + k), (c - k, d), (c, d - k))]

def chevron(left, low, wide, tall, t, way):
    m = low + tall / 2; slope = .45
    for _ in range(40): v = t * hypot(1, slope); slope = (tall / 2 - v / 2) / wide
    r, hi = left + wide, low + tall
    P = [(r, low), (left, m - v / 2), (left, m + v / 2), (r, hi), (r, hi - v), (left + v / 2 / slope, m), (r, low + v)]
    return [poly(*P)] if way > 0 else [poly(*[(left + r - x, y) for x, y in P[::-1]])]

def ribbon(P, thick):
    out = []
    for g in P:
        first, second = [i for i, e in enumerate(g) if len(e) == 2]; one = range(first + 1, second); two = [i for i in range(len(g)) if i not in (first, second, *one)]
        ends = lambda edge: [p for i in edge for p in (g[i][0], g[i][-1])]; a, b = ends(one), ends(two)
        gaps = sorted(y - min(b, key=lambda q: abs(q[0] - x))[1] for x, y in a); now = gaps[len(gaps) // 2]; d = (thick - abs(now)) / 2 * (1 if now > 0 else -1)
        moved = [[(x, y + (d if i in one else -d)) for x, y in e] for i, e in enumerate(g)]
        for i in (first, second): moved[i] = [moved[i - 1][-1], moved[(i + 1) % len(g)][0]]
        out.append(moved)
    return out
def wave(P, left, side, mid):
    l, r, b, t = size(P); k = side / (r - l)
    return mapped(P, lambda x: left + (x - l) * k, lambda y: y + mid - (b + t) / 2)

def square(c, side, t, wide, own):
    left, m = (wide - side) / 2, side / 2; right = left + side; bar = lambda y, a=left, b=right: box(a, y - t / 2, b, y + t / 2)
    upright = lambda lo, hi: box(left + m - t / 2, lo, left + m + t / 2, hi)
    if c == '+': return [bar(m), upright(0, side)]
    if c == '−': return [bar(m)]
    if c == '=': d = max(.19 * side, .95 * t); return [bar(m + d), bar(m - d)]
    if c == '×': s = CROSS * side; return cross(left + (side - s) / 2, m - s / 2, s, t)
    if c == '✕': return cross(left, 0, side, t)
    if c == '≠':
        d = max(.19 * side, .95 * t); across, up = .36 * side, .84 * side; half = thin_ = THREE * t; half = thin_ * hypot(across, up) / up / 2
        x0, x1, y0, y1 = left + (side - across) / 2, left + (side + across) / 2, m - up / 2, m + up / 2
        return [box(left, m + d - thin_ / 2, right, m + d + thin_ / 2), box(left, m - d - thin_ / 2, right, m - d + thin_ / 2), poly((x0 - half, y0), (x1 - half, y1), (x1 + half, y1), (x0 + half, y0))]
    if c == '≡': thin_ = THREE * t; d = max(.27 * side, 1.9 * thin_); return [box(left, at - thin_ / 2, right, at + thin_ / 2) for at in (m + d, m, m - d)]
    if c == '±': foot = 1.6 * t; return [bar(foot + CROSS * side / 2), upright(foot, foot + CROSS * side), bar(t / 2)]
    if c in '<>': return chevron(left, 0, side, side, t, 1 if c == '<' else -1)
    thin = THREE * t
    wavy = t * max(.9, min(1, .9 + (t - 80) / 270))
    if c in '≤≥': foot = thin + .11 * side; return [*chevron(left, foot, side, side - foot, thin, 1 if c == '≤' else -1), box(left, 0, right, thin)]
    if c == '÷':
        dots = []
        for i, at in ((1, side), (2, 0)):
            l, r, b, top = size(own[i:i + 1]); h = top - b; y = at - h / 2 if at else h / 2
            dots += mapped(own[i:i + 1], lambda x: x - (l + r) / 2 + left + m, lambda v: v - (b + top) / 2 + y)
        return [bar(m), *dots]
    if c == '~': return wave(ribbon(own, wavy), left, side, m)
    if c == '≈': d = max(.19 * side, .95 * t); return [g for at in (m + d, m - d) for g in wave(ribbon(own, THREE * wavy), left, side, at)]

def settled(c, P, side, t):
    l, r, b, top = size(P); m = side / 2
    if c in DASHES: mid = (b + top) / 2; return mapped(P, lambda x: x, lambda y: m + t / 2 if y > mid else m - t / 2)
    return mapped(P, lambda x: x, lambda y: y + m - (b + top) / 2)
