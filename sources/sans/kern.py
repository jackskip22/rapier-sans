from unicodedata import normalize
from .letters import CAP, LOW, letter, split
STEP, FAR, FLOOR = 10, 150, 48
UPPER, LOWER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'
SIGNS = '.,:;-\'")/?'
def profile(c, w):
    P, wide = letter(c, w); lo, hi = {}, {}
    for k in P:
        for p in k:
            pts = [split(p, t / 24)[0][-1] for t in range(25)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                a, b = sorted((y0, y1))
                for r in range(int(a // STEP), int(b // STEP) + 1):
                    y = min(max(r * STEP, a), b); x = x0 + (x1 - x0) * ((y - y0) / (y1 - y0) if y1 != y0 else 0)
                    for X in ((x, x0, x1) if a == b else (x,)): lo[r] = min(lo.get(r, 1e9), X); hi[r] = max(hi.get(r, -1e9), X)
    return {r: wide - x for r, x in hi.items()}, lo
def zone(a, b): return range(0, (CAP if a in UPPER and b in UPPER else LOW) // STEP + 1) if a.isalpha() and b.isalpha() else range(-12, CAP // STEP + 1)
PLAIN = lambda c: normalize('NFD', c)[0]
def pairs(w):
    side = {c: profile(c, w) for c in UPPER + LOWER + SIGNS}
    def gap(a, b):
        R, L = side[a][0], side[b][1]; rows = [min(FAR, min(FAR, R.get(r, FAR)) + min(FAR, L.get(r, FAR))) for r in zone(a, b)]; near = min((R[r + d] + L[r] for r in L for d in (-3, -2, -1, 0, 1, 2, 3) if r + d in R), default=FAR); return sum(rows) / len(rows), near
    want = {True: gap('H', 'O')[0], False: gap('n', 'o')[0]}; out = {}
    for a in side:
        for b in side:
            if a in SIGNS and b in SIGNS: continue
            if a.islower() and b.isupper(): continue
            mean, near = gap(a, b); k = (want[a in UPPER and b in UPPER] - mean) * .72; k = max(k, FLOOR - near) if k < 0 else 0 if a.isalpha() and b.isalpha() else 0; out[a, b] = round(max(k, -130)) if abs(k) >= 7 else 0
    return out
