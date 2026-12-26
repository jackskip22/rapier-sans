import numpy as np
from unicodedata import normalize
from .italic import kin
from .letters import ACCENTED, letter
from .pen import G
from .signs import split
from .space import SMALL, even, habit
from .world import SAME, meet, script

STEP, LOW, HIGH, FAR = 10, -16, 75, 9e3
WORD, TITLE, WHOLE, FOOT, HEAD = slice(16, 69), slice(16, 87), slice(4, 88), slice(16, 27), slice(62, 87)
CAP, PULL, FLOOR, MOST = 210, .7, 46, 150
PAIRED = [c for c in G if c.isalpha()] + list('.,:;!?’‘”“\'"()')
BESIDE = '?!)’”'
UNDER = '\u0326', '\u0327', '\u0328'

def profile(c, w):
    P, wide = letter(c, w); lo, hi = {}, {}
    for g in P:
        for e in g:
            at = [split(e, t / 24)[0][-1] for t in range(25)]
            for (x0, y0), (x1, y1) in zip(at, at[1:]):
                a, b = sorted((y0, y1))
                for r in range(int(a // STEP), int(b // STEP) + 1):
                    y = min(max(r * STEP, a), b); x = x0 + (x1 - x0) * ((y - y0) / (y1 - y0) if y1 != y0 else 0)
                    for v in ((x, x0, x1) if a == b else (x,)): lo[r] = min(lo.get(r, 1e9), v); hi[r] = max(hi.get(r, -1e9), v)
    return {r: wide - x for r, x in hi.items()}, lo
def white(R, L, rows, cap=CAP): return np.minimum(np.minimum(R, cap) + np.minimum(L, cap), cap)[rows].mean()
def near(R, L): return min((R[max(0, d):len(R) + min(0, d)] + L[max(0, -d):len(L) + min(0, -d)] + abs(d) * 4).min() for d in range(-4, 5))

def rows(pair): return [np.array([d.get(r, FAR) for r in range(LOW, HIGH)], float) for d in pair]
def pairs(w):
    sides = {c: profile(c, w) for c in PAIRED}; S = {c: rows(pair) for c, pair in sides.items()}
    word, title = white(S['n'][0], S['o'][1], WORD), white(S['H'][0], S['O'][1], TITLE); floor = FLOOR * (1 - (w - 400) / 500 * .35); out = {}
    big = lambda c: c.isupper() or c.isdigit()
    for a in PAIRED:
        for b in PAIRED:
            if not meet(a, b): continue
            R, L, x, y = S[a][0], S[b][1], a, b; tall, close = big(a) and big(b), near(R, L)
            if x.isalpha() and y.isalpha() or x.isdigit() or y.isdigit(): k = ((title if tall else word) - white(R, L, TITLE if tall else WORD)) * PULL * (.3 if x.isdigit() and y.isdigit() else .75 if x.isupper() and not tall else 1)
            else: k = min((word - white(R, L, WHOLE)) * .62 + 42, 0)
            if b in '.,' and x.isalpha(): k = min((white(S['n'][0], L, FOOT, 240) - white(R, L, FOOT, 240)) * .75 + 16, 0)
            if a in '“‘' and y.isupper(): k = min((white(R, S['H'][1], HEAD, 240) - white(R, L, HEAD, 240)) * .6, 0)
            k = max(k, floor - close); k = min(max(k, -MOST * (1.5 if w > 700 else 1)), 30); k = max(k, 26 - close); out[a, b] = round(k) if abs(k) >= 6 or close < 32 else 0
    low = [c for c in PAIRED if c in SMALL or c.islower() and ord(c) > 0x370]; gap = {(a, b): even(sides[a][0], sides[b][1], w) - habit(kin(a), kin(b), w) for a in low for b in low if meet(a, b)}
    rest = sum(gap[p] for p in (('n', 'n'), ('n', 'o'), ('o', 'n'), ('o', 'o'))) / 4 if w <= 700 else 0
    for p, k in gap.items():
        a, b = p; k = min(max((k - rest) * (.9 if w <= 700 else 1), floor - near(S[a][0], S[b][1])), 70); out[p] = round(k) if abs(k) >= 4 else 0
        if a in 'tf' and b in 'tf': out[p] = -round(min(S[a][0] + S[b][1])) - 6
    return out
def joined(kern, air): return {(a, b): k - 2 * air if a in 'tf' and b in 'tf' else k for (a, b), k in kern.items()}

def root(c):
    if len(c) > 1: return c[0]
    c = SAME.get(c, c); b = normalize('NFD', c)[0] if c in ACCENTED else c; return SAME.get(b, b)
def above(c): c = SAME.get(c, c); return c in ACCENTED and normalize('NFD', c)[1] not in UNDER
def roomy(a, b): return b.islower() and (a.isupper() or a == 'f' or not a.isalpha())
def apart(w, kern, air=0):
    letters = [c for c in [*G, *ACCENTED] if c.isalpha() and c.lower() != c.upper()]; S = {c: rows(profile(c, w)) for c in [*letters, *BESIDE]}; least, out = 38 - (w - 400) / 500 * 8, {}
    for a in letters:
        for b in [*letters, *BESIDE]:
            if a not in ACCENTED and b not in ACCENTED or not meet(a, b): continue
            x, y = root(a), root(b); k = 0 if above(b) and roomy(x, b) else kern.get((x, y), 0); more = 0
            if not (x in 'tf' and y in 'tf' and a != 'ť'): more = max(0, min(least, near(S[x][0], S[y][1]) + k + 2 * air) - near(S[a][0], S[b][1]) - k - 2 * air)
            out[a, b] = k, more
    return out

def rules(kern, used, names, scale, more=()):
    kin, twins, out = {}, {}, []
    for c in names: kin.setdefault(root(c), []).append(c); twins.setdefault(SAME.get(c, c), []).append(c)
    group = lambda cs: '[' + ' '.join(names[c] for c in cs) + ']'
    for own in ('all', 'cyrillic', 'greek'):
        mine = lambda c: script(ord(c[0])) == own; fits = lambda a, b: (mine(a) or not a[0].isalpha()) and (mine(b) or not b[0].isalpha()) and (mine(a) or mine(b)); rows = [f'pos {names[x]} {names[y]} {round(k * scale)};' for a, b, k in more for x in twins[a] for y in twins[b] if fits(x, y)]
        for a, b in used:
            for part, over in (([c for c in kin[b] if not above(c)], False), ([c for c in kin[b] if above(c)], True)):
                if over and roomy(a, b): continue
                for left in ([c for c in kin[a] if mine(c)], [c for c in kin[a] if not mine(c) and not c[0].isalpha()]):
                    right = [c for c in part if left and fits(left[0], c)]
                    if left and right: rows.append(f'pos {group(left)} {group(right)} {kern[a, b] * scale};')
        if rows: out.append(f'lookup {own} {{\n' + '\n'.join(rows) + f'\n}} {own};')
    return 'feature kern {\n' + '\n'.join(out) + '\n} kern;'
