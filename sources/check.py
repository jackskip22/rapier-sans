import sys
import warnings
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
warnings.filterwarnings('ignore', category=RuntimeWarning)
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from math import cos, radians
from multiprocessing import Pool
from mono.laws import PLAIN, thin
from mono.letters import Pen, draw
from sans.letters import G, MARKS, accented, hand, letter, normalize
from sans.rules import EMPTY, WEIGHTS, characters

def level(P): low = min((x for k in P for c in k for x, _ in c), default=0); return [(x - low, y) for k in P for c in k for x, y in c]
def alike(a, b): a, b = level(a), level(b); return len(a) == len(b) and all(abs(p - q) < .01 for u, v in zip(a, b) for p, q in zip(u, v))
faults, tied, own = [], 0, []
for c in map(chr, characters()):
    marked = len(normalize('NFD', c)) == 2 and normalize('NFD', c)[1] in MARKS
    if c in G: own.append(c); continue
    if marked or ord(c) in EMPTY: continue
    for w in (300, 400, 600):
        want = draw(c, w, True); want = want[:-1] if c == '0' else want
        if not alike(want, letter(c, w)[0]): faults.append(f'{c} is not the one of Gothic Web Mono')
    tied += 1
def tapers(w):
    out = []
    for c in PLAIN:
        V, B, q, k = hand(c, w); pen = Pen(w, True, (V / k, B, q, k)); pen = pen if c in G else pen.take(c); f = cos(radians(22)) if c == ',' else 1; worst = thin(letter(c, w)[0], pen.V * k * f, pen.B * f)
        if worst > max(60, V * 5.5): out.append(f'{c} at {w}: a stroke thinner than its pen, {worst:.0f} units of it')
    return out
with Pool() as pool: faults += sum(pool.map(tapers, range(100, 1100, 100), 1), [])
for style in WEIGHTS.values():
    font = TTFont(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf'); cmap, shapes = font.getBestCmap(), font.getGlyphSet()
    for c in characters():
        if c not in cmap: faults.append(f'{style}: {chr(c)} is missing'); continue
        pen = BoundsPen(shapes); shapes[cmap[c]].draw(pen)
        if pen.bounds is None and c not in EMPTY: faults.append(f'{style}: {chr(c)} is empty')
        if pen.bounds and not -394 <= pen.bounds[1] <= pen.bounds[3] <= 1088: faults.append(f'{style}: {chr(c)} leaves the line, {pen.bounds}')
    figures = {font['hmtx'][cmap[ord(c)]][0] for c in '0123456789'}
    if len(figures) > 1: faults.append(f'{style}: the figures differ in width')
print(*faults, sep='\n') if faults else print(f'{len(characters())} characters, {tied} shared with Gothic Web Mono, {len(own)} of their own: {"".join(own)}')
sys.exit(bool(faults))
