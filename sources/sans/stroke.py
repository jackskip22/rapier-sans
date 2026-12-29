from math import hypot
import numpy as np
from shapely.geometry import LineString, Point
from shapely.prepared import prep
from shapely.strtree import STRtree
from mono.laws import shape

TIMES = tuple(k / 10 for k in range(11))
def weigh(t): u = 1 - t; return u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
def on(e, t): return tuple(sum(k * p[i] for k, p in zip(weigh(t), e)) for i in (0, 1))
def way(e, t):
    u = 1 - t; v = [3 * u * u * (e[1][i] - e[0][i]) + 6 * u * t * (e[2][i] - e[1][i]) + 3 * t * t * (e[3][i] - e[2][i]) for i in (0, 1)]; h = hypot(*v)
    if h < 1e-6: a, b = on(e, max(0, t - .02)), on(e, min(1, t + .02)); v = b[0] - a[0], b[1] - a[1]; h = hypot(*v) or 1
    return v[0] / h, v[1] / h
def bend(e): a, b, c, d = e; return (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) + (c[0] - a[0]) * (d[1] - a[1]) - (c[1] - a[1]) * (d[0] - a[0])

def edges(P):
    lines, ways = [], []
    for g in P:
        for e in g:
            q = [e[0], e[-1]] if len(e) == 2 else [on(e, k / 24) for k in range(25)]
            for a, b in zip(q, q[1:]):
                d = hypot(b[0] - a[0], b[1] - a[1])
                if d > 1e-4: lines.append(LineString([a, b])); ways.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))
    return STRtree(lines), lines, ways
def through(p, u, side, field, most):
    tree, lines, ways = field; v = (-u[1] * side, u[0] * side); ray = LineString([(p[0] + v[0] * .8, p[1] + v[1] * .8), (p[0] + v[0] * most, p[1] + v[1] * most)]); best = None
    for i in tree.query(ray, predicate='intersects'):
        h = ray.intersection(lines[i])
        if h.is_empty: continue
        c = h.coords[0]; d = hypot(c[0] - p[0], c[1] - p[1])
        if best is None or d < best[0]: best = d, ways[i]
    return best[0] if best and -(u[0] * best[1][0] + u[1] * best[1][1]) > .94 else None

def length(e): return hypot(e[-1][0] - e[0][0], e[-1][1] - e[0][1])
def course(e, t): return way(e, t) if len(e) == 4 else ((e[1][0] - e[0][0]) / length(e), (e[1][1] - e[0][1]) / length(e))
def spot(e, t): return on(e, t) if len(e) == 4 else (e[0][0] + (e[1][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * t)
def inner(P):
    S = prep(shape(P)); out = []
    for g in P:
        n = len(g); mine, sides = [False] * n, [0] * n
        for i, e in enumerate(g):
            if length(e) < 6: continue
            p, u = spot(e, .5), course(e, .5); left, right = (S.contains(Point(p[0] - u[1] * k, p[1] + u[0] * k)) for k in (1.2, -1.2))
            if left == right: continue
            sides[i] = 1 if left else -1; mine[i] = len(e) == 4 and bend(e) * sides[i] < 0
        for i, e in enumerate(g):
            if len(e) == 2 and sides[i] and any(mine[j] and len(g[j]) == 4 and abs(course(g[j], t)[0] * course(e, .5)[1] - course(g[j], t)[1] * course(e, .5)[0]) < .03 for j, t in ((i - 1, 1), ((i + 1) % n, 0))): mine[i] = True
        out.append((mine, sides))
    return out

def own(P, found, like, most):
    field = edges(P); flat, tall = [], []
    for g, (mine, sides) in zip(P, found):
        for e, m, side in zip(g, mine, sides):
            for t in TIMES[1:-1] if m else ():
                u = course(e, t); d = through(spot(e, t), u, side, field, most); k = d / like(u) if d else 0
                if .75 < k < 1.3: (flat if abs(u[1]) < .35 else tall if abs(u[0]) < .35 else []).append(k)
    middle = lambda v, other: sorted(v)[len(v) // 2] if v else sorted(other)[len(other) // 2] if other else 1
    a, b = middle(flat, tall), middle(tall, flat); return lambda u: like(u) * (a + (b - a) * u[1] ** 2)

def evened(P, like, most, low=.8, high=1.25, thin=False, rounds=5):
    if not P: return P
    P = [[list(map(tuple, e)) for e in g] for g in P]; found = inner(P); aim = like if thin else own(P, found, like, most); S = prep(shape(P))
    hidden = lambda e, t, side: (lambda p, u: S.contains(Point(p[0] + u[1] * side * 1.5, p[1] - u[0] * side * 1.5)))(spot(e, abs(t - .04)), course(e, t))
    for _ in range(rounds):
        field = edges(P); new = []; worst = 0
        for g, (mine, sides) in zip(P, found):
            n = len(g)
            if not any(mine): new.append(g); continue
            at = [(3 * i, 3 * i + 1, 3 * i + 2, 3 * ((i + 1) % n)) for i in range(n)]; rows, right = [], []; loose = {}
            def rule(parts, value, weight):
                r = np.zeros(6 * n)
                for i, x, y in parts: r[2 * i] += x * weight; r[2 * i + 1] += y * weight
                rows.append(r); right.append(value * weight)
            def still(k, weight=30): rule([(k, 1, 0)], 0, weight); rule([(k, 0, 1)], 0, weight)
            for i, e in enumerate(g):
                if not mine[i]: still(at[i][1]); still(at[i][2]); continue
                line = len(e) == 2; side = sides[i]
                for t in TIMES:
                    u = course(e, t); p = spot(e, t); d = through(p, u, side, field, most); D = aim(u); fine = d is not None and low * D < d < high * D
                    if t in (0, 1): loose[i, t] = not hidden(e, t, side)
                    if not fine: continue
                    worst = max(worst, abs(D - d)); v = (-u[1] * side, u[0] * side); parts = zip((at[i][0], at[i][3]), (1 - t, t)) if line else zip(at[i], weigh(t)); rule([(k, v[0] * b, v[1] * b) for k, b in parts], d - D, 1)
                for k in at[i]: still(k, .05)
                if line: u = course(e, .5); rule([(at[i][3], -u[1], u[0]), (at[i][0], u[1], -u[0])], 0, 30); still(at[i][1]); still(at[i][2]); continue
                for a, b, t, next_ in ((at[i][0], at[i][1], 0, g[i - 1]), (at[i][3], at[i][2], 1, g[(i + 1) % n])):
                    u = way(e, t); v = course(next_, 1 - t) if length(next_) > .5 else u
                    if abs(u[0] * v[1] - u[1] * v[0]) < .06: rule([(b, -u[1], u[0]), (a, u[1], -u[0])], 0, 30)
            for i, e in enumerate(g):
                f = g[i - 1]; k = at[i][0]; a, b = mine[i - 1], mine[i]
                if a and b: continue
                if not (a or b): still(k); continue
                other = f if b else e; free = loose.get((i, 0) if b else ((i - 1) % n, 1))
                if free and len(other) == 2 and length(other) > .5: u = course(other, .5); rule([(k, -u[1], u[0])], 0, 30)
                elif free is False: still(k, .8)
                else: still(k)
            move = np.linalg.lstsq(np.array(rows), np.array(right), rcond=None)[0].reshape(-1, 2); go = lambda p, k: (p[0] + float(move[k][0]), p[1] + float(move[k][1]))
            new.append([[go(p, k) for p, k in zip(e, at[i])] if len(e) == 4 else [go(e[0], at[i][0]), go(e[1], at[i][3])] for i, e in enumerate(g)])
        P = new
        if worst < .1: break
    return P
