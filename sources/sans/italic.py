from math import hypot
from mono.italic import leans as moving
from . import pen, shapes
from .pen import G, X
from .shapes import DEEP, bend, bowl, cross

ON, WIDTH = False, .965
def leans(c): return moving(c) and c not in '‘“'
def a_(s, c): bowl(s); s.flip('595/660'); s.box('431/410', 0, '515/604', X)
def f_(s, c):
    n = len(s.P); x = s.z('147/130'); bend(s, x, x + s.z('84/194') + s.z('142/146'), 0, 600); s.P[n:] = [[[(a, 710 - b) for a, b in e][::-1] for e in k][::-1] for k in s.P[n:]]
    n = len(s.P); r = x + s.z('84/194'); bend(s, 0, s.z('84/194') + s.z('116/120'), 0, 500); s.P[n:] = [[[(r - a, b + DEEP) for a, b in e][::-1] for e in k][::-1] for k in s.P[n:]]
    cross(s, x)
def Y_(s, c):
    k = (-.2 - s.t) / .4; l, r, L, t, y = [a + (b - a) * k if s.t < 0 else s.z(v) for (a, b), v in zip(((-6, 4), (563, 553), (64, 24), (60, 22), (295, 295)), ('-6/-10', '572/678', '88/198', '83/178', '292/262'))]
    m = (l + r) / 2; g = (m - L / 2 - l) / (710 - y); h = t * hypot(1, g); s.poly((l, 710), (l + h, 710), (m, 710 - (m - l - h) / g), (r - h, 710), (r, 710), (m + L / 2, y), (m + L / 2, 0), (m - L / 2, 0), (m - L / 2, y))
def whole(P):
    legs = []
    for g in P: ys = [e[0][1] for e in g]; T, F = max(ys), min(ys); legs.append((*sorted(e[0][0] for e in g if e[0][1] > (T + F) / 2), *sorted(e[0][0] for e in g if e[0][1] < (T + F) / 2)))
    def meet(a, b, c, d): t = (c - a) / (b - a - d + c); return a + (b - a) * t, T - (T - F) * t
    (a, A, b, B), (e, E, h, H), (i, I, j, J), (m, M, n, N) = legs; s = pen.Pen(400)
    s.poly((a, T), (A, T), meet(A, B, e, h), (e, T), (I, T), meet(I, J, m, n), (m, T), (M, T), (N, F), (j, F), meet(E, H, i, j), (H, F), (b, F)); return s.P
def kin(c): return 'q' if ON and c == 'a' else c
FORMS = dict(a=(a_, '595/660'), f=(f_, '418/496'), Y=(Y_, '576/668'))
HOME = {}
def use(on):
    global ON
    if not HOME: HOME.update(G)
    ON = on; G.update(HOME)
    if on: G.update(FORMS)
