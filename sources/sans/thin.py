from math import hypot
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

STROKE = 22

def flat(g, n=16):
    q = []
    for e in g:
        q += [e[0]] if len(e) == 2 else [tuple((1 - t) ** 3 * e[0][i] + 3 * (1 - t) ** 2 * t * e[1][i] + 3 * (1 - t) * t * t * e[2][i] + t ** 3 * e[3][i] for i in (0, 1)) for t in (k / n for k in range(n))]
    return q
def turn(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
def solid(P):
    L = [flat(g) for g in P]; sense = turn(max(L, key=lambda r: abs(turn(r)))) > 0; ink, holes = ([Polygon(r).buffer(0) for r in L if (turn(r) > 0) == way] for way in (sense, not sense))
    S = unary_union(ink).difference(unary_union(holes)) if holes else unary_union(ink)
    twice = [a.intersection(b) for i, a in enumerate(ink) for b in ink[:i]] if holes else []
    return unary_union([S, *twice]), sense

def unit(a, b): h = hypot(b[0] - a[0], b[1] - a[1]); return ((b[0] - a[0]) / h, (b[1] - a[1]) / h) if h > 1e-6 else None
def leaves(e): return next((v for v in (unit(e[0], q) for q in e[1:]) if v), None)
def arrives(e): return next((v for v in (unit(q, e[-1]) for q in e[-2::-1]) if v), None)

def width(edge, p, n, most):
    hit = LineString([(p[0] + n[0] * .5, p[1] + n[1] * .5), (p[0] + n[0] * 300, p[1] + n[1] * 300)]).intersection(edge)
    if hit.is_empty: return None
    d = min(hypot(g.coords[0][0] - p[0], g.coords[0][1] - p[1]) for g in (hit.geoms if hasattr(hit, 'geoms') else [hit])); return d if d < most else None

def ended(v, cut, after, usual): u = leaves(cut) if len(cut) == 2 and len(after) == 4 else None; return u is not None and hypot(cut[1][0] - cut[0][0], cut[1][1] - cut[0][1]) < usual * 1.9 and abs(u[0] * v[0] + u[1] * v[1]) > .2
def piece(e, a, b):
    q = lambda t: tuple((1 - t) ** 3 * e[0][i] + 3 * (1 - t) ** 2 * t * e[1][i] + 3 * (1 - t) * t * t * e[2][i] + t ** 3 * e[3][i] for i in (0, 1)); return [q(a + (b - a) * k / 40) for k in range(41)]
def slimmed(P, share=1, sx=1, usual=62):
    S, sense = solid(P); edge = S.boundary; side = 1 if sense else -1; out = []
    for g in P:
        inward = lambda v: (-v[1] * side, v[0] * side); n = len(g); W = []
        for i, e in enumerate(g):
            v = leaves(e)
            if v is None: W.append((None, None)); continue
            if len(e) == 2:
                spots = [(e[0][0] + (e[1][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * t) for t in (.5, .3, .7, .15, .85)]; found = sorted(d for d in (width(edge, p, inward(v), usual * 1.6) for p in spots) if d); w = found[len(found) // 4] if found else None; W.append((w, w))
            else:
                a, b = leaves(e), arrives(e); q = lambda t: tuple((1 - t) ** 3 * e[0][i] + 3 * (1 - t) ** 2 * t * e[1][i] + 3 * (1 - t) * t * t * e[2][i] + t ** 3 * e[3][i] for i in (0, 1)); at = lambda t, v, cut, after: width(edge, q(t), inward(v), usual * 1.6) if not ended(v, cut, after, usual) else max((d for k in (t, .2 if t < .5 else .8) if (d := width(edge, q(k), inward(leaves(piece(e, k, 1)) if t < .5 else arrives(piece(e, 0, k))), usual * 1.6))), default=None); W.append((at(.03, a, g[i - 1], g[i - 2]), at(.97, b, g[(i + 1) % n], g[(i + 2) % n])))
        def much(w, v): aim = STROKE * hypot(v[0] * sx, v[1]) / sx; return ((usual if w is None else w) - aim) / 2 * share
        at = []
        for i in range(n):
            into = next((leaves(g[(i + k) % n]) for k in range(n) if leaves(g[(i + k) % n])), (1, 0)); before = next((arrives(g[(i - 1 - k) % n]) for k in range(n) if arrives(g[(i - 1 - k) % n])), into)
            j = next((k for k in range(n) if leaves(g[(i + k) % n])), 0); h = next((k for k in range(n) if leaves(g[(i - 1 - k) % n])), 0); wa, wb = W[(i - 1 - h) % n][1], W[(i + j) % n][0]
            a, b = inward(before), inward(into); da, db = much(wa, before), much(wb, into); x, y = g[i][0]; cross = a[0] * b[1] - a[1] * b[0]
            if abs(cross) < .12: d = (da + db) / 2; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; k = hypot(mx, my) or 1; vx, vy = d * mx / k, d * my / k
            else: vx, vy = (da * b[1] - db * a[1]) / cross, (a[0] * db - b[0] * da) / cross
            far = hypot(vx, vy); most = 2.6 * max(da, db, 1)
            if far > most: vx, vy = vx * most / far, vy * most / far
            D = da if abs(a[1]) > abs(b[1]) else db; lift = lambda y: D * max(-1, min(1, (y - 265) / 165)); r = vy / D if D else 0
            at.append((x + vx, y + vy + lift(y) + r * abs(lift(y + (-62 if r < 0 else 62)) - lift(y)) / 2 * (1 if abs(r) > .5 else 0)))
        made = []
        for i, e in enumerate(g):
            p, q = at[i], at[(i + 1) % n]
            if len(e) == 2: made.append([p, q]); continue
            kx, ky = ((q[j] - p[j]) / (e[3][j] - e[0][j]) if abs(e[3][j] - e[0][j]) > 8 else 1 for j in (0, 1)); kx, ky = max(.2, min(2, kx)), max(.2, min(2, ky))
            made.append([p, (p[0] + (e[1][0] - e[0][0]) * kx, p[1] + (e[1][1] - e[0][1]) * ky), (q[0] + (e[2][0] - e[3][0]) * kx, q[1] + (e[2][1] - e[3][1]) * ky), q])
        out.append(made)
    return out
