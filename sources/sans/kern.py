from unicodedata import normalize
from .letters import CAP, LOW, letter, split
from .space import even, habit
STEP, FAR, FLOOR = 10, 150, 48
UPPER, LOWER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'
SIGNS = '.,:;-\'")/?‘’“”'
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
UNDER = {'\u0327', '\u0328'}
def rules(kern, used, names):
    kin = {}
    for n in names: kin.setdefault(PLAIN(chr(n)), []).append(chr(n))
    under = lambda c: set(normalize('NFD', c)[1:]) <= UNDER; group = lambda cs: '[' + ' '.join(names[ord(c)] for c in cs) + ']'; out = ([], [])
    for a, b in used:
        low = b in LOWER and (a in UPPER or a in SIGNS or a == 'f'); right = [c for c in kin[b] if under(c)] if low else kin[b]
        out[low or a in UPPER or a in SIGNS or a == 'f'].append(f'pos {group(kin[a])} {group(right)} {kern[a, b]};')
    return 'feature kern {\n' + '\nsubtable;\n'.join('\n'.join(part) for part in out if part) + '\n} kern;'
def pairs(w):
    side = {c: profile(c, w) for c in UPPER + LOWER + SIGNS}
    def gap(a, b):
        R, L = side[a][0], side[b][1]; rows = [min(FAR, min(FAR, R.get(r, FAR)) + min(FAR, L.get(r, FAR))) for r in zone(a, b)]; near = min((R[r + d] + L[r] for r in L for d in (-3, -2, -1, 0, 1, 2, 3) if r + d in R), default=FAR); return sum(rows) / len(rows), near
    want = {True: gap('H', 'O')[0], False: gap('n', 'o')[0]}; out = {}
    for a in side:
        for b in side:
            if a in SIGNS and b in SIGNS: continue
            if a.islower() and b.isupper(): continue
            if a in LOWER and b in LOWER: k = (even(side[a][0], side[b][1], w) - habit(a, b, w)) * .85; k = max(k, min(0, FLOOR + 8 - gap(a, b)[1])); out[a, b] = round(max(-95, min(45, k))) if abs(k) >= 6 else 0; continue
            mean, near = gap(a, b); k = (want[a in UPPER and b in UPPER] - mean) * .72; k = max(min(k, 0), FLOOR - near); out[a, b] = round(max(k, -130)) if abs(k) >= 7 else 0
    return out
