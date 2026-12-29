import math
from functools import cache
import numpy as np
from unicodedata import normalize
from .letters import ACCENTED, bent
from .pen import G
from .signs import split
from .black import WIDE
from .rules import WIDE_AIR, old
from .space import SMALL, even, habit
from .wed import CUT, DOTTED, ENDS
from .world import SAME, meet, script

STEP, LOW, HIGH, FAR = 10, -16, 75, 9e3
WORD, TITLE, WHOLE, FOOT, HEAD = slice(16, 69), slice(16, 87), slice(4, 88), slice(16, 27), slice(62, 87)
CAP, PULL, FLOOR, MOST, DEEPEST = 210, .7, 46, 150, 260
PAIRED = [c for c in G if c.isalpha()] + list('.,:;!?’‘”“\'"()')
BANDS = {**dict.fromkeys('-–', slice(58, 74)), '—': None, **dict.fromkeys('«»‹›', slice(38, 78)), '*': slice(71, 101), **dict.fromkeys('/\\[]{}_', None)}
ROOMY, DRAWN = 40, .32
GAUGE, BROAD = {900: 1.3, 1000: 1.45}, (slice(19, 72), slice(19, 90))
LONG = '0123456789-–'
BOTH = [*PAIRED, *BANDS, *LONG[:10]]
BESIDE = '?!)’”]}'
ROUGH = '0123456789"\'‘“’(.,:;[{'
UNDER = '\u0323', '\u0326', '\u0327', '\u0328', '\u032e', '\u0331'

def profile(c, w):
    P, wide = bent(SAME.get(c, c), w); lo, hi = {}, {}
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
@cache
def windows(n): i, d = np.arange(n), np.arange(-4, 5)[:, None]; r, l = i + np.maximum(0, d), i + np.maximum(0, -d); return np.minimum(r, n), np.minimum(l, n), np.where((r < n) & (l < n), abs(d) * 4, FAR * 9)
def near(R, L): r, l, more = windows(len(R)); return (np.append(R, 0)[r] + np.append(L, 0)[l] + more).min()

def rows(pair, low=LOW, high=HIGH): return [np.array([d.get(r, FAR) for r in range(low, high)], float) for d in pair]
def signed():
    for a in [*PAIRED, *BANDS]:
        for b in [*PAIRED, *BANDS]:
            if (a in BANDS or b in BANDS) and a != b and not (a in '-–—' and b in '-–—'): yield a, b
def placed(S, w):
    out, far = {k: round(max(0, reach(S[k[0]][0], S[k[1]][1]))) if w == 1000 else 0 for c in LONG for k in ((c, '—'), ('—', c))}, 420
    for a, b in signed():
        R, L = S[a][0], S[b][1]; letter, sign = (b, a) if a in BANDS else (a, b); k, band = 0, BANDS[sign]
        if letter.isalpha() and band:
            like = 'H' if letter.isupper() else 'n'; home = white(R, S[like][1], band, far) if a in BANDS else white(S[like][0], L, band, far); k = max(min((home - white(R, L, band, far)) * DRAWN, 0), -62 * (1.5 if w == 1000 else 1))
        k = max(k, reach(R, L) if w == 1000 else ROOMY * (1 if w < 700 else .8) - near(R, L)); out[a, b] = round(k) if abs(k) >= 4 or k > 0 and w == 1000 else 0
    return out
def pairs(w):
    if w == 800:
        a, b, c = (pairs(v) for v in (700, 880, 900)); own = {k: line if abs(line - (a[k] + b[k]) / 2) < 5 or k[0] in WIDE or k[1] in WIDE else round((a[k] + b[k]) / 2) for k in a for line in [(a[k] + c[k]) / 2]}
        S = {c: rows(profile(c, w)) for c in PAIRED}; return {(x, y): max(k, math.ceil(24 - near(S[x][0], S[y][1]))) if x in S and y in S and not (x in 'tf' and y in 'tf') else k for (x, y), k in own.items()}
    sides = {c: profile(c, w) for c in BOTH}; S = {c: rows(pair) for c, pair in sides.items()}
    signs = placed({c: rows(pair, -30) for c, pair in sides.items()}, w)
    if w == 1000: return tight({c: rows(pair, -19) for c, pair in sides.items()}) | signs
    w = old(w)
    word, title = white(S['n'][0], S['o'][1], WORD), white(S['H'][0], S['O'][1], TITLE); floor = FLOOR * (1 - (w - 400) / 500 * .35); out = {}
    big = lambda c: c.isupper() or c.isdigit(); k_ = GAUGE.get(w, 1); far = 330 * k_; usual = white(S['n'][0], S['o'][1], WORD, far), white(S['H'][0], S['O'][1], TITLE, far)
    for a in PAIRED:
        for b in PAIRED:
            if not meet(a, b): continue
            R, L, x, y = S[a][0], S[b][1], a, b; tall, close = big(a) and big(b), near(R, L)
            if x.isalpha() and y.isalpha() or x.isdigit() or y.isdigit(): k = ((title if tall else word) - white(R, L, TITLE if tall else WORD)) * PULL * (.3 if x.isdigit() and y.isdigit() else .75 if x.isupper() and not tall else 1)
            else: k = min((word - white(R, L, WHOLE)) * .62 + 42, 0)
            if x.isupper() and y.isalpha(): k = min(k, -max(0, white(R, L, TITLE if tall else WORD, far) - usual[tall] - 45 * k_) * (.75 if tall else .5))
            if b in '.,' and x.isalpha(): k = min((white(S['n'][0], L, FOOT, 240) - white(R, L, FOOT, 240)) * .75 + 16, 0)
            if a in '“‘' and y.isupper(): k = min((white(R, S['H'][1], HEAD, 240) - white(R, L, HEAD, 240)) * .6, 0)
            k = max(k, floor - close); k = min(max(k, -MOST * (2.4 if w > 700 else 1)), 30); k = max(k, 26 - close); out[a, b] = round(k) if abs(k) >= 6 or close < 32 else 0
    low = [c for c in PAIRED if c in SMALL or c.islower() and ord(c) > 0x370]; gap = {(a, b): even(sides[a][0], sides[b][1], w) - habit(a, b, w) for a in low for b in low if meet(a, b)}
    rest = sum(gap[p] for p in (('n', 'n'), ('n', 'o'), ('o', 'n'), ('o', 'o'))) / 4 if w <= 700 else 0
    for p, k in gap.items():
        a, b = p; least = 80 if a == 'г' and b in 'дл' else FLOOR if b == 'g' and w > 700 else floor; k = min(max((k - rest) * (.9 if w <= 700 else 1), least - near(S[a][0], S[b][1])), 70); out[p] = round(k) if abs(k) >= 4 else 0
        if a in 'tf' and b in 'tf': out[p] = -round(min(S[a][0] + S[b][1])) - 6
        elif a == b == 'z' and w <= 700: out[p] = round(76 - near(S[a][0], S[b][1]))
        elif w > 700 and {root(a), root(b)} & set('vwxyz'): out[p] -= round(max(0, min((white(S[a][0] + out[p], S[b][1], WORD) - 155) * .5, near(S[a][0], S[b][1]) + out[p] - least - 10)))
    return out | signs
def reach(R, L, G=32):
    k = -9e3
    for d in range(-4, 5): r = (R[max(0, d):len(R) + min(0, d)] + L[max(0, -d):len(L) + min(0, -d)]).min(); k = max(k, max(0, G * G - max(0, abs(d) - 1) ** 2 * 100) ** .5 - r)
    return k
def tight(S):
    out, most = {}, {tall: 1.7 * (white(S[c][0], S[c][1], BROAD[tall], 700) + WIDE_AIR[1000]) for tall, c in ((True, 'H'), (False, 'n'))}
    for a in PAIRED:
        for b in PAIRED:
            if not meet(a, b): continue
            if a in 'tf' and b in 'tf': out[a, b] = -round(min(S[a][0] + S[b][1])) - 6; continue
            tall = a.isupper() and b.isupper(); k = max(reach(S[a][0], S[b][1]), -(max(0, white(S[a][0], S[b][1], BROAD[tall], 700) - most[tall]) if a.isupper() and b.isalpha() else 40 if a in '()' or b in '()' else DEEPEST if a.isalpha() or b.isalpha() else 150)); out[a, b] = round(k) if abs(k) >= 3 else 0
    return out
def aired(kern, w):
    S, add = {c: rows(profile(c, w)) for c in PAIRED}, WIDE_AIR[w]; out = dict(kern); usual = {tall: white(S[c][0], S[c][1], TITLE if tall else WORD, 330) for tall, c in ((True, 'H'), (False, 'n'))}
    for (a, b), k in kern.items():
        if a not in S or b not in S or a in 'tf' and b in 'tf': continue
        x, y = a.isalpha(), b.isalpha(); tall = a.isupper() and b.isupper(); share = max(.12, 1 - max(0, white(S[a][0] + k, S[b][1], TITLE if tall else WORD, 330) - usual[tall]) / 105) if x and y else .4 if x or y else 1
        out[a, b] = round(k - add * (1 - share))
    return out
def joined(kern, air): return {(a, b): k - 2 * air if a in 'tf' and b in 'tf' else k for (a, b), k in kern.items()}

def root(c):
    if len(c) > 1: return c[0]
    c = SAME.get(c, c); b = CUT[c][0] if c in CUT else normalize('NFD', c)[0] if c in ACCENTED else c; return SAME.get(b, b)
def above(c): c = SAME.get(c, c); return c in ACCENTED and any(m not in UNDER for m in normalize('NFD', c)[1:])
def apart(w, kern, air=0):
    if w == 800: a, b, c = (apart(v, pairs(v), air) for v in (700, 880, 900)); out = {k: (kern.get((root(k[0]), root(k[1])), 0) if a[k][0] or b[k][0] else 0, (a[k][1] + b[k][1]) / 2) for k in a}; return clear(w, kern, out, 35, {k: (a[k][1] + c[k][1]) / 2 for k in a})
    letters = [c for c in [*G, *ACCENTED] if c.isalpha() and c.lower() != c.upper()]; S = {c: rows(profile(c, w)) for c in [*letters, *BESIDE]}; least, out = 32 if w == 1000 else 38 - (old(w) - 400) / 500 * 8, {}
    for a in letters:
        for b in [*letters, *BESIDE]:
            if a not in ACCENTED and b not in ACCENTED or not meet(a, b): continue
            x, y = root(a), root(b); k = kern.get((x, y), 0); more = 0
            if not (x in 'tf' and y in 'tf' and a != 'ť'): more = max(0, min(least, near(S[x][0], S[y][1]) + k + 2 * air) - near(S[a][0], S[b][1]) - k - 2 * air)
            if w == 1000 and not (x in 'tf' and y in 'tf'): more = max(0, reach(S[a][0], S[b][1]) - k)
            out[a, b] = k, more
    return clear(w, kern, out, least)

def clear(w, kern, out, least, line={}):
    S = {c: rows(profile(c, w), -21, 92) for c in [*ACCENTED, *ROUGH, *BESIDE]}; tall = [c for c in ACCENTED if c.isalpha()]
    for a, b in [(a, b) for a in tall for b in ROUGH + BESIDE] + [(a, b) for a in ROUGH + BESIDE for b in tall]:
        x, y = root(a), root(b); k = kern.get((x, y), 0)
        if w >= 800 or (a, b) not in out: more = max(0, reach(S[a][0], S[b][1], least) - k) if w >= 800 else 0; out[a, b] = k, line[a, b] if line and line[a, b] >= more - 4 else more
    return out

def rules(kern, used, names, scale, more=()):
    kin, last, twins, out, ends = {}, {}, {}, [], ENDS | {'zero.zero': '0'}
    for c in names: kin.setdefault(ends.get(c, DOTTED.get(c, [root(c)]))[0], []).append(c); c in DOTTED or last.setdefault(ends.get(c, [root(c)])[-1], []).append(c); twins.setdefault(SAME.get(c, c), []).append(c)
    group = lambda cs: '[' + ' '.join(names[c] for c in cs) + ']'
    for own in ('all', 'cyrillic', 'greek'):
        mine = lambda c: script(ord(c[0])) == own; fits = lambda a, b: (mine(a) or not a[0].isalpha()) and (mine(b) or not b[0].isalpha()) and (mine(a) or mine(b)); rows = [f'pos {names[x]} {names[y]} {round(k * scale)};' for a, b, k in more for x in twins[a] for y in twins[b] if fits(x, y)]
        for a, b in used:
            for left in ([c for c in last[a] if mine(c)], [c for c in last[a] if not mine(c) and not c[0].isalpha()]):
                right = [c for c in kin[b] if left and fits(left[0], c)]
                if left and right: rows.append(f'pos {group(left)} {group(right)} {round(kern[a, b] * scale)};')
        if rows: out.append(f'lookup {own} {{\n' + '\n'.join(rows) + f'\n}} {own};')
    return 'feature kern {\n' + '\n'.join(out) + '\n} kern;'
