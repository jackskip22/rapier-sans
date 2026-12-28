import sys
import warnings
from hashlib import sha256
from unicodedata import normalize
from multiprocessing import Pool
from pathlib import Path
import ots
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
from sans.kern import BESIDE, ROUGH, apart, near, pairs, profile, reach, rows
from sans.black import COURSE, HIGH, LOW
from sans.letters import EXTRA, ACCENTED, AGED, SHARED, SMALL, STAGES, bent, dots, letter, pole, smooth, corners as hidden
from sans.signs import GROWN, rows as across
from sans.rules import EMPTY, LINES, NEAR, earlier, LINE, LOOSE, MASTERS, SPARE, WEIGHTS, characters

SIGNS = [chr(c) for c in characters() if c not in EMPTY]
CUT = [c for c in SIGNS if c in SHARED and c not in SMALL and c not in GROWN and ord(c) not in LOOSE and c not in '!¡£14']
SETTLED = {(False, 100): '5036275e6ef9ca21', (False, 300): 'eac2d7c0eed20db8', (False, 400): '982096065a3e0e16', (False, 700): 'a05f480ecd5b2629', (True, 100): '7d514db27aa48953', (True, 300): 'd41217498a74ac6f', (True, 400): '1ef7537c0630bc6b', (True, 700): '2fcd625ddb96de04'}
def digest(w):
    look = sha256()
    for c in [c for c in [*SIGNS, *EXTRA] if normalize('NFD', SAME.get(c, c))[0] not in 'cC' and not (italic.ON and italic.leans(c) and hidden(SAME.get(c, c)))]: P, wide = bent(SAME.get(c, c), w); look.update(f'{c}{wide:.2f}{[[[(f"{x + 1e-7:.2f}", f"{y + 1e-7:.2f}") for x, y in e] for e in g] for g in P]}'.encode())
    return look.hexdigest()[:16]
def settled(w): return [] if digest(w) == SETTLED[italic.ON, w] else [f'{"italic " * italic.ON}{w} has moved, only Black and heavier may']
def corners(g): return {(round(x, 1), round(y, 1)) for e in g for x, y in (e[0], e[-1])}
def blocks(w):
    out = []; V = pole(w); wide = lambda g: max(x for x, _ in corners(g)) - min(x for x, _ in corners(g))
    for c in '.:;…!?¡¿·ij·': out += [f'the block of {c} is not as wide as the upright at {w}' for i in dots(c) if abs(wide(letter(c, w)[0][i]) - V) > .3]
    look = [sorted(map(sorted, map(corners, letter(c, w)[0]))) for c in 'i!¡']; low, left = [min(q[k] for g in look[0] for q in g) for k in (1, 0)]; right = max(q[0] for g in look[0] for q in g)
    turned = sorted(sorted((round(right - x, 1), round(710 - y, 1)) for x, y in g) for g in look[0]); put = lambda L: sorted(sorted((round(x - min(q[0] for g in L for q in g), 1), round(y - min(q[1] for g in L for q in g), 1)) for x, y in g) for g in L)
    if any(abs(p - q) > .3 for a, b in zip(put(turned), put(look[1])) for u, v in zip(a, b) for p, q in zip(u, v)): out.append(f'! is not the i turned at {w}')
    return out
def courses(w):
    level = lambda c: {round(e[0][1], 1) for g in letter(c, w)[0] for e in g if len(e) == 2 and e[0] != e[1] and abs(e[0][1] - e[1][1]) < .01}; X = LOW[w]; out = []
    for c, want in (('r', {X, X - COURSE[w]}), ('t', {COURSE[w], X, X - COURSE[w], 710}), ('f', {X, X - COURSE[w], X + LINES[w], 710}), ('l', {COURSE[w], 710}), ('z', {COURSE[w], X, X - COURSE[w]}), ('E', {HIGH[w], 710 - HIGH[w]}), ('T', {710 - HIGH[w]}), ('L', {HIGH[w]}), ('Z', {HIGH[w], 710 - HIGH[w]})):
        if {round(v, 1) for v in want} - level(c): out.append(f'{c} leaves the courses at {w}: {sorted(level(c))}')
    return out
def lines(c):
    from shapely.geometry import box
    ink = shape(letter(c, 1000)[0]); a, b, d, e = ink.bounds; white = box(a - 99, b - 99, d + 99, e + 99).difference(ink); r = LINES[1000] / 2 - 1; left = white.difference(white.buffer(-r, join_style=2, mitre_limit=8).buffer(r + .3, join_style=2, mitre_limit=8))
    worst = max((g.area for g in getattr(left, 'geoms', [left])), default=0); return [f'{"italic " * italic.ON}{c} has a white finer than the line, {worst:.0f} units of it'] if worst > 700 else []
def seams(place):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    slanted_, w, size = place; font = TTFont(here.parent / 'fonts/variable' / f"RapierSans{'-Italic' * slanted_}[GRAD,opsz,wght].ttf"); shapes = font.getGlyphSet(location={'wght': w, 'opsz': size}); out = []; area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])); square = dict(join_style=2)
    for c, name in font.getBestCmap().items():
        pen = DecomposingRecordingPen(shapes); shapes[name].draw(pen); rings = outlines(pen.value); ink = [Polygon(r).buffer(0) for r in rings if len(r) > 2 and area(r) < 0]; hole = unary_union([Polygon(r).buffer(0) for r in rings if len(r) > 2 and area(r) > 0])
        for i, a in enumerate(ink):
            for b in ink[i + 1:]:
                if a.distance(b) >= 2: continue
                both = unary_union([a.buffer(-.7, **square), b.buffer(-.7, **square)]); slit = both.buffer(1.8, **square).buffer(-1.8, **square).difference(both).difference(hole).difference(unary_union([o for o in ink if o is not a and o is not b]).buffer(-1.5)); shared_ = a.intersection(b).buffer(-.75, **square)
                for p in getattr(slit, 'geoms', [slit]):
                    long = p.length / 2
                    if p.area > max(12, .55 * long) and long > (95 if shared_.is_empty or p.distance(shared_) > 4 else 110): out.append(f"{'italic ' * slanted_}{chr(c)} has a seam at {w} size {size}, {long:.0f} units")
    return sorted(set(out))
def outlines(value):
    out = []
    for op, a in value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a)
            if pts[-1] is None: pts[-1] = (pts[-2][0] + pts[0][0]) / 2, (pts[-2][1] + pts[0][1]) / 2; cur = [pts[-1]]
            p = cur[-1]
            for i, q in enumerate(pts[:-1]):
                e = pts[-1] if i == len(pts) - 2 else ((q[0] + pts[i + 1][0]) / 2, (q[1] + pts[i + 1][1]) / 2); cur += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * e[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * e[1]) for t in (j / 10 for j in range(1, 11))]; p = e
        elif op == 'closePath': out.append(cur)
    return out
SHARP = '™©®€¥$@&#%=+±≠≡₱₴₹₩₮₦₭₲₸₽₺₡₵₿£¢'
def bright(c):
    from shapely.geometry import box
    out = []
    for w, line in LINES.items():
        ink = shape(letter(c, w)[0]); a, b, d, e = ink.bounds; white = box(a - 99, b - 99, d + 99, e + 99).difference(ink); r = line / 2 - 2; left = white.difference(white.buffer(-r, join_style=2, mitre_limit=8).buffer(r + .3, join_style=2, mitre_limit=8)); worst = max((g.area for g in getattr(left, 'geoms', [left])), default=0)
        if worst > 700: out.append(f'{"italic " * italic.ON}{c} has a white finer than the line at {w}, {worst:.0f} units of it')
    return out
def standing():
    kern = pairs(1000); S = {c: rows(profile(c, 1000)) for c in {c for k in kern for c in k}}
    return [f'{a}{b} stand nearer than the line' for (a, b), k in kern.items() if not (a in 'tf' and b in 'tf') and reach(S[a][0], S[b][1]) > k + 1]
ULTRA = [c for c in SIGNS if (c.isalnum() or c in '.,:;!?&@') and c not in SMALL and c not in EMPTY]
def level(P): low, foot = (min((p[i] for k in P for c in k for p in c), default=0) for i in (0, 1)); return [(x - low, y - foot) for k in P for c in k for x, y in c]
def alike(a, b): a, b = level(a), level(b); return len(a) == len(b) and all(abs(p - q) < .01 for u, v in zip(a, b) for p, q in zip(u, v))
def points(c):
    kinds = {tuple(tuple(len(e) for e in ring) for ring in letter(c, w)[0]) for w in (*MASTERS, 352, 448)}
    return [f'{c} has other points in another weight'] if len(kinds) > 1 else []
def shared(c):
    for w, (old, ink) in zip(STAGES, AGED):
        if ink or not 300 <= w <= 600: continue
        want = draw(c, old, True); want = want[:-1] if c == '0' else want
        if not alike(smooth(want), bent(c, w)[0]): return [f'{c} is not the one of Gothic Web Mono at {w}']
    return []
def touching(w):
    kern = pairs(w); kern |= {k: a + b for k, (a, b) in apart(w, kern).items()}; S = {c: rows(profile(c, w)) for c in {c for k in kern for c in k}}; out = []
    for (a, b), k in kern.items():
        if near(S[a][0], S[b][1]) + k < 12 and not (w < 800 and (a in ROUGH + BESIDE or b in ROUGH)) and not (a in 'tfţțťŧ' and b in 'tfţțťŧ'): out.append(f'{"italic " * italic.ON}{a}{b} touch at {w}')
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
    return out + accents(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf') + spoken(style) + narrower(style)
SAID = ('250 g 1/2 11/12', 'frac', None, '250 g ¹|slash.frac|two.dnom| ¹¹|slash.frac|one.dnom|two.dnom'), ('26/12/2026', 'frac', None, '26/12/2026'), ('m2', 'sups', None, 'ᵐ²'), ('H2O', 'subs', None, 'H₂O'), ('1st 1a 1o', 'ordn', None, '1ˢᵗ 1ª 1º'), ('l·l', None, 'ca', 'l|dot.cat|l'), ('l·l', None, None, 'l·l'), ('ffi', None, None, 'ffi'), ('ffi', 'ss01', None, 'f.roof|fi'), ('1971', 'tnum', None, '1971')
def narrower(style): go = shaper(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf'); wide = lambda f: sum(p[2] for p in go('11:11', f)[1]); return [] if 'UltraBlack' in style or wide('pnum') < wide('tnum') == wide(None) else [f'{style}: the fitted numbers are not narrower']
def spoken(style):
    go = shaper(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf')
    return [f'{style}: {text} with {feature or tongue} came as {came}' for text, feature, tongue, want in SAID if (came := ''.join(go(text, feature, tongue)[0])) != want.replace('|', '')]
def parts():
    web = lambda name: TTFont(here.parent / 'fonts/webfonts' / f'RapierSans{name}.woff2'); near = {c for c in earlier() if c < 0x100 or c in NEAR}
    return [f'the web part {name} holds other letters or tables' for look in ('', 'Italic') for name, want in ((look + '-latin', near), (look + '-text', near), (look + '-more', earlier() - near)) for font in [web(name)] if set(font.getBestCmap()) != want or 'GSUB' in font]
def sane(path): return [f'{path.name}: refused by the sanitizer'] if ots.sanitize(str(path), capture_output=True).returncode else []
def heavy(w):
    wide = lambda g: (lambda xs: (min(xs), max(xs)))([x for e in g for x, _ in e]); outer, inner = map(wide, letter('☐', w)[0]); a, b = across(letter('l', w)[0], 300, 400); pen = inner[0] - outer[0]
    return [f'the box is not as heavy as the text at {w}, {pen:.0f} for {b - a:.0f}'] if w <= 700 and not .85 < pen / (b - a) < 1.15 else []
if __name__ == '__main__':
    with Pool() as pool: faults = parts() + sum(pool.map(sane, sorted(p for k in ('google', 'otf', 'ttf', 'variable', 'webfonts') for p in (here.parent / 'fonts' / k).iterdir())), []) + sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(heavy, MASTERS, 1) + pool.map(shared, CUT, 8) + pool.map(touching, MASTERS, 1) + pool.map(even_line, (300, 400, 600, 700), 1) + [kinship(), standing()] + pool.map(blocks, LINES, 1) + pool.map(courses, LINES, 1) + pool.map(settled, (100, 300, 400, 700), 1) + pool.map(lines, ULTRA, 8) + pool.map(bright, SHARP, 4) + pool.map(seams, [(k, w, size) for k in (False, True) for w in range(100, 1001, 50) for size in (8, 14, 72)], 1) + pool.map(finished, [close(styled(n, k)) for n in WEIGHTS.values() for k in (False, True)], 1), [])
    with Pool(initializer=italic.use, initargs=(True,)) as pool: faults += sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(touching, MASTERS, 1) + pool.map(dark, [w for w in MASTERS if w != 800], 1) + pool.map(settled, (100, 300, 400, 700), 1) + pool.map(figures, '0123456789ABCDEFGHIJKLMNOPQRSTUVXZБГДЖИЛПУФЦЧШЭЮЯΓΔΘΛΞΠΣΦΨΩ', 2), [])
    print(*faults, sep='\n') if faults else print(f'{len(characters())} characters, {len(CUT)} shared with Gothic Web Mono, {len(ACCENTED)} with an accent, {len(SAME)} by reference, nothing touches')
    sys.exit(bool(faults))
