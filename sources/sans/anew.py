from math import cos, pi, sin
from mono.heights import BOXES, LONG, SHORT, SLANTS, SQUARE, arrow, arrowed, boxed
from mono.pictures import heart, keyed, shift
from .icons import STAGES, U, Ink, stage

ANEW = SQUARE | {*SLANTS} | {*SHORT} | BOXES | set('♥♡⇧⇪☼•◦')
def anew(c): return c in ANEW or c in LONG
WIDER = {*SLANTS} | BOXES | set('♥♡⇧⇪☼•◦')
DOT, MIDDLE, AIR = 350, 355, 50
BOX, LEFT, RIGHT, OPEN = 710, 60, 96, 126
def closed(w): return 0 if w <= 409 else .3 * (w - 409) / 200 if w <= 609 else min(1, .3 + .7 * (w - 609) / 191)
def line_of(w): v, k = stage(w, STAGES); return (78 + (126 - 78) * (w - 409) / 200 if 409 < w <= 640 else v), k
def heights(P): return [y for g in P for e in g for y in ([e[0][1]] if len(e) == 2 else [(1 - t) ** 3 * e[0][1] + 3 * t * (1 - t) ** 2 * e[1][1] + 3 * t * t * (1 - t) * e[2][1] + t ** 3 * e[3][1] for t in (i / 48 for i in range(48))])]
def sun(s):
    t = s.v / s.k; r = max(3.9, t); s.ring(12, 12, r); a = r + .95 * t + .8
    for i in range(8): c, d = cos(pi / 4 * i), sin(pi / 4 * i); s.line((12 + a * c, 12 + a * d), (12 + (a + 4.3) * c, 12 + (a + 4.3) * d), ends=(0, 0))
def drawn(c, w, x, head=0, stem=0):
    v, k = line_of(w)
    if arrowed(c): return arrow(c, x, v, head, closed(w), x * (1 + (k - 1) * .7) if w > 640 else x)
    if c in BOXES: return boxed(c, BOX, 0, min(stem, OPEN))
    if c in '♥♡': return heart(min(v, 80 + .7 * max(0, v - 80), 125), c == '♥')
    if c in '⇧⇪': s, *key = keyed(w); return shift(s, *key, bar=c == '⇪', gap=60 - 6 * (s - 22) / 53)
    if c in '•◦':
        s = Ink(v / U, 1); s.disc(0, 0, DOT / 2 / U)
        if c == '◦': s.disc(0, 0, DOT / 2 / U - min(v / U, 2.1), True)
        return [[[(DOT / 2 + p * U, MIDDLE - q * U) for p, q in e] for e in g] for g in s.P]
    size, v = .8, min(v / U, 2.3)
    def made(size): s = Ink(v, .9 * size); sun(s); return s.P
    for _ in range(60): y = heights(made(size)); size *= 710 / U / (max(y) - min(y))
    P = made(size); low = max(heights(P)); return [[[(p * U, (low - q) * U) for p, q in e] for e in g] for g in P]
