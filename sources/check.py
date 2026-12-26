import sys
import warnings
from multiprocessing import Pool
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
warnings.filterwarnings('ignore', category=RuntimeWarning)
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from mono.letters import draw
from sans.kern import apart, near, pairs, profile, rows
from sans.letters import ACCENTED, AGED, SHARED, SMALL, STAGES, letter, smooth
from sans.rules import EMPTY, LINE, MASTERS, SPARE, WEIGHTS, characters

SIGNS = [chr(c) for c in characters() if c not in EMPTY]
CUT = [c for c in SIGNS if c in SHARED and c not in SMALL and c not in '!¡£14']
def level(P): low = min((x for k in P for c in k for x, _ in c), default=0); return [(x - low, y) for k in P for c in k for x, y in c]
def alike(a, b): a, b = level(a), level(b); return len(a) == len(b) and all(abs(p - q) < .01 for u, v in zip(a, b) for p, q in zip(u, v))
def points(c):
    kinds = {tuple(tuple(len(e) for e in ring) for ring in letter(c, w)[0]) for w in (*MASTERS, 352, 448)}
    return [f'{c} has other points in another weight'] if len(kinds) > 1 else []
def shared(c):
    for w, (old, ink) in zip(STAGES, AGED):
        if ink or not 300 <= w <= 600: continue
        want = draw(c, old, True); want = want[:-1] if c == '0' else want
        if not alike(smooth(want), letter(c, w)[0]): return [f'{c} is not the one of Gothic Web Mono at {w}']
    return []
def touching(w):
    kern = pairs(w); kern |= {k: a + b for k, (a, b) in apart(w, kern).items()}; S = {c: rows(profile(c, w)) for c in {c for k in kern for c in k}}; out = []
    for (a, b), k in kern.items():
        if near(S[a][0], S[b][1]) + k < 12 and not (a in 'tfţťŧ' and b in 'tfţťŧ'): out.append(f'{a}{b} touch at {w}')
    return out
def finished(style):
    out = []; font = TTFont(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf'); cmap, shapes = font.getBestCmap(), font.getGlyphSet()
    for c in characters():
        if c not in cmap: out.append(f'{style}: {chr(c)} is missing'); continue
        pen = BoundsPen(shapes); shapes[cmap[c]].draw(pen)
        if pen.bounds is None and c not in EMPTY: out.append(f'{style}: {chr(c)} is empty')
        if pen.bounds and not -SPARE[1] <= pen.bounds[1] <= pen.bounds[3] <= SPARE[0]: out.append(f'{style}: {chr(c)} leaves the line, {pen.bounds}')
    if len({font['hmtx'][cmap[ord(c)]][0] for c in '0123456789'}) > 1: out.append(f'{style}: the figures differ in width')
    if (font['hhea'].ascent, font['hhea'].descent) != LINE: out.append(f'{style}: the line is another')
    return out
if __name__ == '__main__':
    with Pool() as pool: faults = sum(pool.map(points, SIGNS, 8) + pool.map(shared, CUT, 8) + pool.map(touching, MASTERS, 1) + pool.map(finished, WEIGHTS.values(), 1), [])
    print(*faults, sep='\n') if faults else print(f'{len(characters())} characters, {len(CUT)} shared with Gothic Web Mono, {len(ACCENTED)} with an accent, nothing touches')
    sys.exit(bool(faults))
