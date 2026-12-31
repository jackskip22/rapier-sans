from math import atan, cos, radians, sin, tan
from mono import shared

CUT = radians(shared.CUT)
PULL = {700: 1, 800: 1.22, 900: 1.47, 1000: 2}
ARM = {400: 401, 609: 400, 800: 398, 900: 397, 1000: 396}

def along(row, w): ks = sorted(row); w = min(max(w, ks[0]), ks[-1]); a = max(k for k in ks if k <= w); b = min(k for k in ks if k >= w); return row[a] if a == b else row[a] + (row[b] - row[a]) * (w - a) / (b - a)
def cut(P, w):
    R = [list(e) for e in P[0]]; (xo, _), (xi, _) = R[-1][1], R[-1][0]; V = xi - xo; (xt, yt), (xm, ym) = R[0][-1], R[-2][0]; pull = along(PULL, w); lean = atan(tan(CUT) / pull)
    o = xo + 6, max(along(ARM, w) + V * sin(lean) / 2, 366 + V * sin(lean)); n = o[0] + V * cos(lean), o[1] - V * sin(lean); a, b, q = (yt - o[1]) * tan(CUT) * pull, (ym - n[1]) * tan(CUT) * pull, .6
    R[0] = [o, (o[0] + a * q, o[1] + (yt - o[1]) * q), (xt - (xt - o[0] - a) * q, yt), (xt, yt)]; R[-2] = [(xm, ym), (xm - (xm - n[0] - b) * q, ym), (n[0] + b * q, n[1] + (ym - n[1]) * q), n]; R[-1] = [n, o]
    t = min(1, max(0, (w - 409.1) / 200)); return [[[tuple(p + (q - p) * t for p, q in zip(u, v)) for u, v in zip(e, f, strict=True)] for e, f in zip(P[0], R, strict=True)], *P[1:]]
