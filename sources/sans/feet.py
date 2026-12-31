from unicodedata import normalize
from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points, unary_union
from . import italic
ARCHES, SHARES, FLAT, LONG = {*'hmnħŋηђћһҕ'}, (.12, .09, .06), 6, 20
def rest(e, t):
    a, b, c, d = e; mix = lambda p, q: tuple(u + (v - u) * t for u, v in zip(p, q)); ab, bc, cd = mix(a, b), mix(b, c), mix(c, d); abc, bcd = mix(ab, bc), mix(bc, cd); return [mix(abc, bcd), bcd, cd, d]
def lost(e, q, t): at = lambda u: tuple((1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d for a, b, c, d in zip(*e)); return Polygon([q, *(at(t * i / 12) for i in range(13))]).buffer(0)
def solid(g): return Polygon([p for e in g for p in ((e[0],) if len(e) == 2 else [tuple((1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d for a, b, c, d in zip(*e)) for u in (i / 12 for i in range(12))])]).buffer(0)
def area(g): return sum(e[0][0] * e[-1][1] - e[-1][0] * e[0][1] for e in g)
def buried(c, looks):
    P = [[[[tuple(p) for p in e] for e in g] for g in one] for one in looks]
    if not italic.ON or normalize('NFD', c)[0] not in ARCHES: return looks
    near = 1.7 if normalize('NFD', c)[0] == 'm' else .6
    for i, g in enumerate(P[0]):
        for k, e in enumerate(g):
            n = (k + 1) % len(g)
            if len(e) != 2 or len(g[n]) != 4 or not any(0 < abs(one[i][k][0][1] - one[i][k][1][1]) < FLAT and abs(one[i][k][0][0] - one[i][k][1][0]) > LONG for one in P): continue
            black, white = ([unary_union([solid(h) for j, h in enumerate(one) if j != i and (area(h) > 0) == ((area(one[i]) > 0) == own)]) for one in P] for own in (True, False))
            share = next((t for t in SHARES if all(ink.buffer(near).covers(gone) and not hole.intersects(gone) for ink, hole, one in zip(black, white, P) for gone in [lost(one[i][n], one[i][k][0], t)])), 0)
            if share:
                for ink, one in zip(black, P):
                    q = Point(one[i][k][0]); one[i][n] = rest(one[i][n], share)
                    if .1 < ink.distance(q) < 2: one[i][k][0] = one[i][k - 1][-1] = nearest_points(ink.buffer(-1), q)[0].coords[0]
                    one[i][k] = [one[i][k][0], one[i][n][0]]
    return P
