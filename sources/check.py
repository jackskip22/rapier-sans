import sys
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from mono.letters import draw
from sans.letters import G, MARKS, accented, letter, normalize
from sans.rules import EMPTY, WEIGHTS, characters

def level(P): xs = [x for k in P for c in k for x, _ in c]; low = min(xs, default=0); return [[[(round(x - low, 3), round(y, 3)) for x, y in c] for c in k] for k in P]
faults, tied, own = [], 0, []
for c in map(chr, characters()):
    marked = len(normalize('NFD', c)) == 2 and normalize('NFD', c)[1] in MARKS
    if c in G: own.append(c); continue
    if marked or ord(c) in EMPTY: continue
    for w in (400, 700):
        want = draw(c, w, True); want = want[:-1] if c == '0' else want
        if level(want) != level(letter(c, w)[0]): faults.append(f'{c} is not the one of Gothic Web Mono')
    tied += 1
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
