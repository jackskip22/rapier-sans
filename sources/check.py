import sys
import warnings
from multiprocessing import Pool
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
warnings.filterwarnings('ignore', category=RuntimeWarning)
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from mono.laws import apart as differ, shape, thin
from mono.letters import draw
from mono.build import joined as close, styled
from sans import italic
from sans.build import PARTS, held
from sans.world import G, SAME, script, thick
from sans.pen import Pen
from mono.shaped import accents, shaper
from sans.kern import apart, near, pairs, profile, rows
from sans.letters import EXTRA, ACCENTED, AGED, SHARED, SMALL, STAGES, letter, smooth
from sans.signs import GROWN, rows as across
from sans.rules import EMPTY, NEAR, earlier, LINE, LOOSE, MASTERS, SPARE, WEIGHTS, characters

SIGNS = [chr(c) for c in characters() if c not in EMPTY]
CUT = [c for c in SIGNS if c in SHARED and c not in SMALL and c not in GROWN and ord(c) not in LOOSE and c not in '!¡£14']
def level(P): low, foot = (min((p[i] for k in P for c in k for p in c), default=0) for i in (0, 1)); return [(x - low, y - foot) for k in P for c in k for x, y in c]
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
        if near(S[a][0], S[b][1]) + k < 12 and not (a in 'tfţțťŧ' and b in 'tfţțťŧ'): out.append(f'{"italic " * italic.ON}{a}{b} touch at {w}')
    return out
WORLD = [c for c in G if script(ord(c)) != 'all']
JOINED = 'ЧчҺЂЋђηβ'
def even_line(w):
    pen = min(thick(Pen(w), v) for v in ('62;84/194', '61;74/120')) * .97; out = []
    for c in WORLD:
        worst = thin(letter(c, w)[0], pen, pen)
        if c not in JOINED and worst > pen * 5.5: out.append(f'{c} at {w}: a stroke thinner than the pen, {worst:.0f} units of it')
    return out
def kinship():
    from shapely.affinity import rotate, scale, translate
    out = []; look = lambda c, w: shape(letter(c, w)[0]); home = lambda s: translate(s, -s.bounds[0], -s.bounds[1])
    for w in (300, 400, 700):
        for a, b, how in (('И', 'N', 'mirror'), ('Э', 'Є', 'mirror'), ('э', 'є', 'mirror'), ('ε', 'з', 'mirror'), ('ә', 'e', 'turn'), ('ү', 'Y', '')):
            s = look(b, w); s = scale(s, -1, 1) if how == 'mirror' else rotate(s, 180) if how == 'turn' else s
            if differ(home(look(a, w)), home(s)) > .006: out.append(f'{a} is not {b} ({how}) at {w}')
    return out
LETTERS = 'abcdefghijklmnopqrstuvwxyzбвгджзиклмнптфцчшщъыьэюяαβγδεζηθλμξπρστχψω'
def dark(w):
    from sans.letters import upright
    italic.use(False); old = {c: shape(upright(c, w)[0]).area for c in LETTERS}; italic.use(True); new = {c: shape(letter(c, w)[0]).area for c in LETTERS}; mean = sum(new[c] / old[c] for c in LETTERS) / len(LETTERS)
    return [f'the italic is not as dark as the upright at {w}, {mean:.3f}'] if abs(mean - 1) > .03 else []
def figures(c):
    from sans.letters import upright
    out = []
    for w in MASTERS:
        italic.use(False); old = upright(c, w); italic.use(True)
        if upright(c, w) != old: out.append(f'italic {c} is another drawing at {w}')
    return out
def finished(style):
    out = []; font = TTFont(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf'); cmap, shapes = font.getBestCmap(), font.getGlyphSet()
    for c in characters():
        if c not in cmap: out.append(f'{style}: {chr(c)} is missing'); continue
        pen = BoundsPen(shapes); shapes[cmap[c]].draw(pen)
        if pen.bounds is None and c not in EMPTY: out.append(f'{style}: {chr(c)} is empty')
        if pen.bounds and not -SPARE[1] <= pen.bounds[1] <= pen.bounds[3] <= SPARE[0]: out.append(f'{style}: {chr(c)} leaves the line, {pen.bounds}')
    out += [f'{style}: {a} is a copy of {b}, not a reference' for a, b in SAME.items() if not font['glyf'][cmap[ord(a)]].isComposite() or font['glyf'][cmap[ord(a)]].components[0].glyphName != cmap[ord(b)]]
    for part, end in PARTS.items():
        for name in (f'RapierSans-{style}{end}', f'RapierSans{"Italic" * ("Italic" in style)}{end}'):
            if set(TTFont(here.parent / 'fonts/webfonts' / f'{name}.woff2').getBestCmap()) != set(held(part)): out.append(f'{name}: holds other letters')
    if len({font['hmtx'][cmap[ord(c)]][0] for c in '0123456789'}) > 1: out.append(f'{style}: the figures differ in width')
    if (font['hhea'].ascent, font['hhea'].descent) != LINE: out.append(f'{style}: the line is another')
    return out + accents(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf') + spoken(style)
SAID = ('250 g 1/2 11/12', 'frac', None, '250 g ¹|slash.frac|two.dnom| ¹¹|slash.frac|one.dnom|two.dnom'), ('26/12/2026', 'frac', None, '26/12/2026'), ('m2', 'sups', None, 'ᵐ²'), ('H2O', 'subs', None, 'H₂O'), ('1st 1a 1o', 'ordn', None, '1ˢᵗ 1ª 1º'), ('l·l', None, 'ca', 'l|dot.cat|l'), ('l·l', None, None, 'l·l'), ('ffi', None, None, 'ffi'), ('ffi', 'ss01', None, 'f.roof|fi')
def spoken(style):
    go = shaper(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf')
    return [f'{style}: {text} with {feature or tongue} came as {came}' for text, feature, tongue, want in SAID if (came := ''.join(go(text, feature, tongue)[0])) != want.replace('|', '')]
def parts():
    web = lambda name: TTFont(here.parent / 'fonts/webfonts' / f'RapierSans{name}.woff2'); near = {c for c in earlier() if c < 0x100 or c in NEAR}
    return [f'the web part {name} holds other letters or tables' for look in ('', 'Italic') for name, want in ((look + '-latin', near), (look + '-text', near), (look + '-more', earlier() - near)) for font in [web(name)] if set(font.getBestCmap()) != want or 'GSUB' in font]
def heavy(w):
    wide = lambda g: (lambda xs: (min(xs), max(xs)))([x for e in g for x, _ in e]); outer, inner = map(wide, letter('☐', w)[0]); a, b = across(letter('l', w)[0], 300, 400); pen = inner[0] - outer[0]
    return [f'the box is not as heavy as the text at {w}, {pen:.0f} for {b - a:.0f}'] if w <= 700 and not .85 < pen / (b - a) < 1.15 else []
if __name__ == '__main__':
    with Pool() as pool: faults = parts() + sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(heavy, MASTERS, 1) + pool.map(shared, CUT, 8) + pool.map(touching, MASTERS, 1) + pool.map(even_line, (300, 400, 600, 700), 1) + [kinship()] + pool.map(finished, [close(styled(n, k)) for n in WEIGHTS.values() for k in (False, True)], 1), [])
    with Pool(initializer=italic.use, initargs=(True,)) as pool: faults += sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(touching, MASTERS, 1) + pool.map(dark, MASTERS, 1) + pool.map(figures, '0123456789ABCDEFGHIJKLMNOPQRSTUVXZБГДЖИЛПУФЦЧШЭЮЯΓΔΘΛΞΠΣΦΨΩ', 2), [])
    print(*faults, sep='\n') if faults else print(f'{len(characters())} characters, {len(CUT)} shared with Gothic Web Mono, {len(ACCENTED)} with an accent, {len(SAME)} by reference, nothing touches')
    sys.exit(bool(faults))
