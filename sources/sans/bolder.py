from functools import cache
from math import hypot
from unicodedata import normalize
import numpy as np
from . import black, floats, icons, italic, ringed, thin
from .approved import kept
from .rules import inked
from .world import SAME
from mono.lean import FLOOR, STEP
from mono.laws import shape
STEM, WAS, HEAVY, MOST = 144, 132, 672, 699.5
DOT = 171.8
ROOMY = 200
PAIRS = '"“”„″'
def edges(P):
    s = shape(P); return [np.array(r.coords) for g in getattr(s, 'geoms', [s]) if not g.is_empty for r in (g.exterior, *g.interiors)]
def stroke(P):
    R = edges(P)
    if not R: return 0
    A = np.concatenate([r[:-1] for r in R]); B = np.concatenate([r[1:] for r in R]); D = B - A; far = np.hypot(*D.T); found = []
    for i in np.flatnonzero(far > 1.5):
        u = D[i] / far[i]
        if abs(u[1]) < .5: continue
        m = (A[i] + B[i]) / 2; hits = []
        for n in ((u[1], -u[0]), (-u[1], u[0])):
            p = m + np.array(n) * .05; over = (A[:, 1] > p[1]) != (B[:, 1] > p[1]); x = A[over, 0] + D[over, 0] * (p[1] - A[over, 1]) / D[over, 1]
            if np.count_nonzero(x > p[0]) % 2 == 0: continue
            den = n[0] * D[:, 1] - n[1] * D[:, 0]; ok = np.abs(den) > 1e-9; den = np.where(ok, den, 1); a = A - p; t = (a[:, 0] * D[:, 1] - a[:, 1] * D[:, 0]) / den; k = (a[:, 0] * n[1] - a[:, 1] * n[0]) / den; hit = ok & (t > 1) & (k >= 0) & (k <= 1)
            if hit.any(): j = np.flatnonzero(hit)[np.argmin(t[hit])]; v = D[j] / (far[j] or 1); hits.append((t[j], abs(u[0] * v[1] - u[1] * v[0])))
        for t, off in hits:
            if off < .2 and t < 260: found.append((t, far[i], abs(u[0]) < .02 and far[i] > 60))
    if not found: return 0
    if sum(l for _, l, up in found if up) > .3 * sum(l for _, l, _ in found): found = [f for f in found if f[2]]
    found.sort(); half = sum(l for _, l, _ in found) / 2; run = 0
    for t, l, _ in found:
        run += l
        if run >= half: return float(t)
def sets_off(e, back=False):
    e = e[::-1] if back else e; far = hypot(e[-1][0] - e[0][0], e[-1][1] - e[0][1]); q = next((q for q in e[1:] if hypot(q[0] - e[0][0], q[1] - e[0][1]) > max(.01, .12 * far)), None)
    if q is None: return None
    v = thin.unit(e[0], q); return (-v[0], -v[1]) if back and v else v
def spread(P, d):
    sense = thin.turn(thin.flat(max(P, key=lambda g: abs(thin.turn(thin.flat(g)))))) > 0; side = lambda v: 0 if v is None else d * min(1, max(0, (abs(v[1]) - .1) / .2)) * (1 if (v[1] > 0) == sense else -1); out = []
    for g in P:
        n = len(g); into, from_ = [sets_off(e) for e in g], [sets_off(e, True) for e in g]
        for i in range(n): into[i] = into[i] or into[(i + 1) % n]; from_[i] = from_[i] or from_[i - 1]
        at = []
        for i in range(n):
            u, v, (x, y) = from_[i - 1], into[i], g[i][0]
            if u is None or v is None: at.append((x, y)); continue
            a, b, c = side(u), side(v), u[0] * v[1] - u[1] * v[0]
            if abs(c) < .15: at.append((x + (a + b) / 2, y)); continue
            t = (b - a) * v[1] / c; at.append((x + a + t * u[0], y + t * u[1]) if abs(t) < 9 * abs(d) else (x + (a + b) / 2, y))
        made = []
        for e, p, q in zip(g, at, at[1:] + at[:1]):
            if len(e) == 2: made.append([p, q]); continue
            k = [(q[j] - p[j]) / (e[3][j] - e[0][j]) if abs(e[3][j] - e[0][j]) > 2 else 1 for j in (0, 1)]; made.append([p, *((m[0] + (h[0] - o[0]) * k[0], m[1] + (h[1] - o[1]) * k[1]) for m, o, h in ((p, e[0], e[1]), (q, e[3], e[2]))), q])
        out.append(made)
    return out
def rooted(g):
    if len(g) != 4 or sorted(map(len, g)) != [2, 2, 2, 4]: return g
    far = max(x for e in g for x, _ in e); thin_ = [e for e in g if len(e) == 2 and 0 < abs(e[1][0] - e[0][0]) < 2 and abs(e[1][1] - e[0][1]) < .01]
    return [[(x + 14 if abs(x - far) < .01 else x, y) for x, y in e] for e in g] if thin_ else g
def sheared(P, by): return [[[(x + (y - FLOOR) * by, y) for x, y in e] for e in g] for g in P]
def box(P): xs, ys = zip(*[q for g in P for e in g for q in e]); return min(xs), min(ys), max(xs), max(ys)
def dots(c, P):
    from .letters import dots_in, letter, made, dots as named
    if normalize('NFD', c)[1:] == '\u0323' and len(c) == 1: return [len(P) - 1]
    if made(c): return [i for i, g in enumerate(letter(c, inked(400))[0]) if black.round_(g)] if black.dotted(c) else []
    return dots_in(c, P) if named(c) else []
def letterlike(c): return len(c) == 1 and c.isalpha() and c not in 'ªº' and normalize('NFKD', c)[0] == normalize('NFD', c)[0]
@cache
def beside(c, text, on):
    from .letters import letter
    a, b = (stroke(rest(c, letter(c, w)[0])) / stroke(letter('H', w)[0]) for w in (inked(400), 800)); return a, b
def rest(c, P): at = dots(c, P); return [g for i, g in enumerate(P) if i not in at] or P
@cache
def plan(c, w, text, on):
    from .letters import letter, BREADTH, BROAD
    c = '₡' if c == '₵' else c
    if on and not letterlike(c):
        italic.use(False)
        try: return plan(c, w, text, False)
        finally: italic.use(True)
    leans = on and italic.leans(c); by = -STEP if leans else 0; plain = lambda h: sheared(rest(c, letter(c, h)[0]), by); P = plain(w); old = stroke(P); l, _, r, _ = box(P)
    if not old: return HEAVY, 1, 0, 0
    if c == '§': a, _, b, _ = box(plain(697.25)); return 697.25, (r - l) / (b - a), 0, 0
    if letterlike(c) or c in BROAD or c == '1': want = STEM / WAS * old if letterlike(c) else STEM * (.25 * beside(c, text, on)[0] + .75 * beside(c, text, on)[1]); h = w if not letterlike(c) else HEAVY
    else:
        a, b = beside(c, text, on); want = STEM * (.25 * a + .75 * b) if a and b else old * STEM / WAS; lo, hi = w, MOST
        for _ in range(7): m = (lo + hi) / 2; lo, hi = (m, hi) if stroke(plain(m)) < want else (lo, m)
        h = lo
    Q = plain(h); a, _, b, _ = box(Q); roomy = r - l - old >= ROOMY; wide = r - l + ((12 if c in ('0', 'zero.zero') else BREADTH) if c in BROAD else 0 if letterlike(c) and roomy or c == '1' else want - old); d = (want - stroke(Q)) / 2; s = 1
    for _ in range(9):
        s = (wide - 2 * d) / (b - a) if b - a - want > 40 else 1; off = want - stroke(spread([[[(x * s, y) for x, y in e] for e in g] for g in Q], d))
        if abs(off) < .3: break
        d += off * .6
    return h, s, d, 0 if c in BROAD or c == '1' else wide - (r - l)
def heavier(c, P, w):
    from .letters import letter
    from .pen import now
    code, c = c, SAME.get(c, c)
    if w == inked(700) and (own := kept(code, now.text, italic.ON) or kept(c, now.text, italic.ON)): return [[[(x - own[1] / 2, y) for x, y in e] for e in g] for g in own[0]], own[1]
    if c in '•_' + floats.DASHES: return P, 0
    if c in icons.SIGNS or c in ringed.SOLID: Q, wide = letter(c, MOST if c in icons.SIGNS else HEAVY); more = wide - letter(c, w)[1]; return [[[(x - more / 2, y) for x, y in e] for e in g] for g in Q], more
    root = d[0] if letterlike(c) and len(d := normalize('NFD', c)) > 1 else c; on = italic.ON; h, s, d, grown = plan(root, w, now.text, on); Q = letter(c, h)[0]; by = -STEP if on and italic.leans(c) else 0; P_, Q_ = sheared(P, by), sheared(Q, by)
    at = dots(c, P); n = len(letter(root, w)[0]) if root != c else len(P); body = [i for i in range(len(P)) if i < n and i not in at] or [i for i in range(len(P)) if i not in at]
    if not body: body = [*range(len(P))]; grown = 0
    (l, _, r, _), (a, _, b, _) = box([P_[i] for i in body]), box([Q_[i] for i in body]); m, o = (l + r) / 2, (a + b) / 2; moved = [rooted([[(m + (x - o) * s, y) for x, y in e] for e in g]) for g in Q_]; keep = [i for i in range(len(P)) if i not in at]; new = dict(zip(keep, spread([moved[i] for i in keep], d))) if keep else {}; out = []
    for i, g in enumerate(P):
        if i in new: out += sheared([new[i]], -by); continue
        l, b, r, t = box([g]); k = DOT / (t - b); x, y = (l + r) / 2, b if -40 < b < 40 and c != '÷' else t if c in '¡¿' else (b + t) / 2; out.append([[(x + (u - x) * k, y + (v - y) * k) for u, v in e] for e in g])
    if c in PAIRS: g = grown / 2; out = [[[(x + (g if n == max(range(2), key=lambda k: box([out[k]])[0]) else -g), y) for x, y in e] for e in k] for n, k in enumerate(out)]; return out, 2 * grown
    return out, grown if keep else DOT - 161 if len(P) else 0
