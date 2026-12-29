import sys
import warnings
from hashlib import sha256
from unicodedata import normalize
from math import atan2, degrees, hypot
from multiprocessing import Pool
from pathlib import Path
import ots
from shapely.geometry import LineString
from fontTools.pens.boundsPen import BoundsPen
from io import BytesIO
from fontTools.ttLib import TTFont
warnings.filterwarnings('ignore', category=RuntimeWarning)
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from mono.laws import apart as differ, shape, thin
from mono.letters import draw
from mono.build import joined as close, styled
from sans import italic, ringed
from sans.build import PARTS, held, paced
from sans.pen import CUT as SLOPE, LEAN, RISE, sized
from sans.world import G, SAME, script, thick
from sans.pen import Pen
from mono.shaped import accents, shaper
from sans.kern import BESIDE, ROUGH, apart, near, pairs, profile, reach, rows
from sans.black import COURSE, HIGH, LOW
from sans.letters import BARE, EXTRA, ACCENTED, AGED, SHARED, SMALL, STAGES, bent, dots, letter, lettered, pole, smooth, corners as hidden
from sans.wed import made
from sans.signs import GROWN, rows as across
from sans.rules import EMPTY, LINES, NEAR, earlier, LINE, LOOSE, MASTERS, SPARE, WEIGHTS, characters, inked

NAMES, MASTERS, FIRST = (100, 300, 400, 700), tuple(map(inked, MASTERS)), tuple(map(inked, (100, 300, 400, 700)))
SIGNS = [chr(c) for c in characters() if c not in EMPTY]
CUT = [c for c in SIGNS if c in SHARED and c not in SMALL and c not in GROWN and ord(c) not in LOOSE and c not in '-!¡£€≤≥·¨∶∴∵' and not c.isdigit()]
SETTLED = {(False, 100): '80ab40a5292d0c92', (False, 300): '4aef79ad6022011e', (False, 400): 'd2f8a3a2d923d3b4', (False, 700): '958ef25d04550940', (True, 100): '62b8cbacc30b82b6', (True, 300): '086f27b870d0ab77', (True, 400): 'b120d46b80c97082', (True, 700): '5201bd4c9e4d73a5'}
def digest(w):
    look = sha256()
    for c in [c for c in [*SIGNS, *EXTRA] if normalize('NFD', SAME.get(c, c))[0] not in 'cC' and not (italic.ON and italic.leans(c) and (made(c) or hidden(SAME.get(c, c))))]: P, wide = bent(SAME.get(c, c), w); look.update(f'{c}{wide:.2f}{[[[(f"{x + 1e-7:.2f}", f"{y + 1e-7:.2f}") for x, y in e] for e in g] for g in P]}'.encode())
    return look.hexdigest()[:16]
def settled(w): return [] if digest(inked(w)) == SETTLED[italic.ON, w] else [f'{"italic " * italic.ON}{w} has moved, only Black and heavier may']
def corners(g): return {(round(x, 1), round(y, 1)) for e in g for x, y in (e[0], e[-1])}
def pillar(P, y): r = shape(P).intersection(LineString([(-200, y), (3000, y)])); return max(getattr(r, 'geoms', [r]), key=lambda g: g.bounds[2]).length
def flush(w):
    wide = lambda P, lo, hi: (lambda s: s[1] - s[0])(across(P, lo, hi)); V = wide(letter('l', w)[0], 300, 400); mid = lambda g: (lambda y: (min(y) + max(y)) / 2)([q for e in g for _, q in e])
    return [f'the dot of {c} is not as wide as the upright at {w}' for c in '.:;…!?¡¿·ijüö' for i in dots(c) for g in [letter(c, w)[0][i]] if abs(wide([g], mid(g) - 4, mid(g) + 4) - V) > .3] + [f'the upright of {c} is not as wide as that of l at {w}' for c in 'gdqhnuHN' if abs(pillar(letter(c, w)[0], 600 if c == 'N' else 265) - V) > 4.5]
def area(g): p = [q for e in g for q in e[:-1]]; return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
def halfway(c):
    looks = [letter(c, w)[0] for w in MASTERS]
    return [f'{c} falls in on itself between {a} and {b}' for a, b, p, q in zip(MASTERS, MASTERS[1:], looks, looks[1:]) for g, h in zip(p, q) if [*map(len, g)] == [*map(len, h)] and area([[((x + u) / 2, (y + v) / 2) for (x, y), (u, v) in zip(e, f)] for e, f in zip(g, h)]) < .8 * min(area(g), area(h))]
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
ULTRA = [c for c in SIGNS if (c.isalnum() or c in '.,:;!?&@') and c not in SMALL and c not in EMPTY and c not in ringed.ALL]
def level(P): low, foot = (min((p[i] for k in P for c in k for p in c), default=0) for i in (0, 1)); return [(x - low, y - foot) for k in P for c in k for x, y in c]
def alike(a, b): a, b = level(a), level(b); return len(a) == len(b) and all(abs(p - q) < .01 for u, v in zip(a, b) for p, q in zip(u, v))
def points(c):
    kinds = {tuple(tuple(len(e) for e in ring) for ring in at_size(t, letter, c, w)[0]) for t, places_ in ((0, MASTERS), (1, (100, 300, 352, 400, 448, inked(700), 800))) for w in places_}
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
        if near(S[a][0], S[b][1]) + k < 12 and not (w < 800 and (a in ROUGH + BESIDE or b in ROUGH)) and not (a in 'tfţțťŧṭṯẗ' and b in 'tfţțťŧṭṯẗ'): out.append(f'{"italic " * italic.ON}{a}{b} touch at {w}')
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
    out = []; look = lambda c, w: shape(lettered(c, w)[0]); home = lambda s: translate(s, -s.bounds[0], -s.bounds[1])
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
    out += [f'{style}: {a} is a copy of {b}, not a reference' for a, b in SAME.items() if len(a) == 1 and not (a in BARE and style.startswith('Thin')) and (not font['glyf'][cmap[ord(a)]].isComposite() or font['glyf'][cmap[ord(a)]].components[0].glyphName != cmap[ord(b)])]
    for part, end in PARTS.items():
        for name in (f'RapierSans-{style}{end}', f'RapierSans{"Italic" * ("Italic" in style)}{end}'):
            if set(TTFont(here.parent / 'fonts/webfonts' / f'{name}.woff2').getBestCmap()) != set(held(part)): out.append(f'{name}: holds other letters')
    if len({font['hmtx'][cmap[ord(c)]][0] for c in '0123456789'}) > 1: out.append(f'{style}: the figures differ in width')
    if (font['hhea'].ascent, font['hhea'].descent) != LINE: out.append(f'{style}: the line is another')
    return out + accents(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf', BARE if style.startswith('Thin') else {}) + spoken(style) + narrower(style)
SAID = ('250 g 1/2 11/12', 'frac', None, '250 g ¹|slash.frac|two.dnom| ¹¹|slash.frac|one.dnom|two.dnom'), ('26/12/2026', 'frac', None, '26/12/2026'), ('m2', 'sups', None, 'ᵐ²'), ('H2O', 'subs', None, 'H₂O'), ('1st 1a 1o', 'ordn', None, '1ˢᵗ 1ª 1º'), ('l·l', None, 'ca', 'l|dot.cat|l'), ('l·l', None, None, 'l·l'), ('ffi', None, None, 'ffi'), ('ffi', 'ss01', None, 'f.roof|fi'), ('1971', 'tnum', None, '1971')
def narrower(style): go = shaper(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf'); wide = lambda f: sum(p[2] for p in go('11:11', f)[1]); return [] if 'UltraBlack' in style or wide('pnum') < wide('tnum') == wide(None) else [f'{style}: the fitted numbers are not narrower']
def spoken(style):
    go = shaper(here.parent / 'fonts/ttf' / f'RapierSans-{style}.ttf')
    return [f'{style}: {text} with {feature or tongue} came as {came}' for text, feature, tongue, want in SAID if (came := ''.join(go(text, feature, tongue)[0])) != (want.replace('fi', 'fı') if style.startswith('Thin') else want).replace('|', '')]
def switched():
    import uharfbuzz as hb
    out = []
    for name in ('fonts/variable/RapierSans[GRAD,opsz,wght].ttf', 'fonts/variable/RapierSans-Italic[GRAD,opsz,wght].ttf', 'fonts/webfonts/RapierSans-latin.woff2'):
        plain = TTFont(here.parent / name); order = plain.getGlyphOrder(); cmap = plain.getBestCmap(); hold = BytesIO(); plain.flavor = None; plain.save(hold); font = hb.Font(hb.Face(hb.Blob(hold.getvalue())))
        for w, tongue, want in ((100, 'en', (0x131, 0x237)), (149, 'en', (0x131, 0x237)), (150, 'en', 'ij'), (200, 'en', 'ij'), (400, 'en', 'ij'), (100, 'tr', None)):
            font.set_variations({'wght': w}); b = hb.Buffer(); b.add_str('ij'); b.guess_segment_properties(); b.language = tongue; hb.shape(font, b); came = [order[g.codepoint] for g in b.glyph_infos]
            if want and came[0] != cmap[ord('i') if want == 'ij' else 0x131] or want and (came[1] == cmap[ord('j')]) != (want == 'ij') or not want and came[0] == cmap[0x131]: out.append(f'{name} at {w} in {tongue} shows ij as {came}')
    return out
def named():
    return [f'{path.name}: {font["name"].getDebugName(i.subfamilyNameID)} stands at {i.coordinates["wght"]:.1f}' for path in [*(here.parent / 'fonts/variable').glob('*.ttf'), *(here.parent / 'fonts/google').glob('*.ttf')] for font in [TTFont(path)] for i in font['fvar'].instances if i.coordinates['wght'] not in WEIGHTS or close(styled(WEIGHTS[i.coordinates['wght']], 'Italic' in path.name)) != close(font['name'].getDebugName(i.subfamilyNameID))]
def parts():
    web = lambda name: TTFont(here.parent / 'fonts/webfonts' / f'RapierSans{name}.woff2'); near = {c for c in earlier() if c < 0x100 or c in NEAR}
    return [f'the web part {name} holds other letters or tables' for look in ('', 'Italic') for name, want, more in ((look + '-latin', near, {'rvrn', 'locl', 'frac', 'zero'}), (look + '-text', near, set()), (look + '-more', earlier() - near, {'rvrn', 'locl'})) for font in [web(name)] if set(font.getBestCmap()) != want or {f.FeatureTag for f in font['GSUB'].table.FeatureList.FeatureRecord} != more]
def sane(path): return [f'{path.name}: refused by the sanitizer'] if ots.sanitize(str(path), capture_output=True).returncode else []
ONE, TIMES, CURVE, WIDTHS, SLANTS = 22, {100: 1, 200: 2, 300: 3, 400: 4, 700: 6, 800: 7, 900: 9, 1000: 14}, 5 / 7, {400: (('O', .965), ('o', .945), ('e', .905)), 700: (('O', .975), ('o', .985), ('e', .97))}, (('c', 1, 2), ('s', 1, 2), ('S', 1, 2), ('C', 1.5, 2), ('G', 1.5, 1))
def rows_(P, y):
    from shapely.geometry import LineString
    cut = shape(P).intersection(LineString([(-999, y), (3999, y)])); return [(g.bounds[0], g.bounds[2]) for g in getattr(cut, 'geoms', [cut])]
def at_size(text, f, *a):
    sized(text)
    try: return f(*a)
    finally: sized(0)
def touching_small(w): return at_size(1, touching, w)
def ribs(P, step=8):
    from math import hypot
    from shapely.geometry import LineString
    from shapely.geometry.polygon import orient
    s = shape(P); out = []
    for g in getattr(s, 'geoms', [s]):
        g = orient(g); edge = g.boundary
        for ring in (g.exterior, *g.interiors):
            for a, b in zip(ring.coords, ring.coords[1:]):
                far = hypot(b[0] - a[0], b[1] - a[1]); n = (a[1] - b[1]) / (far or 1), (b[0] - a[0]) / (far or 1); k = max(1, int(far / step))
                for i in range(k if far > 1e-6 else 0):
                    t = (i + .5) / k; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; hit = LineString([(x + n[0] * .05, y + n[1] * .05), (x + n[0] * 400, y + n[1] * 400)]).intersection(edge)
                    if not hit.is_empty: out.append((min(hypot(p.coords[0][0] - x, p.coords[0][1] - y) for p in getattr(hit, 'geoms', [hit])), far / k, n))
    return out
def middle(R): R = sorted(R); half = sum(k for _, k, *_ in R) / 2; return next(d for i, (d, *_) in enumerate(R) if sum(k for _, k, *_ in R[:i + 1]) >= half)
def untapered(task):
    c, w = task; big = not c.islower(); pen = [middle([r for r in ribs(letter(l, w)[0]) if abs(r[2][k]) > .98]) for l, k in (('I' if big else 'l', 0), ('E' if big else 'z', 1))]; R = ribs(letter(c, w)[0]); thin = sum(k for d, k, _ in R if .3 * min(pen) < d < .85 * min(pen))
    return [f'{c} gets thinner on its way at {w}, {thin:.0f} units long'] if thin > max(170, .03 * sum(k for _, k, _ in R)) else []
def slim(c): d = middle(ribs(letter(c, 100)[0])); return [f'the stroke of {c}{" italic" * italic.ON} in Thin is {d:.1f}'] if abs(d - 22) > 2.2 else []
def whole(c): n = {w: len(getattr(s, 'geoms', [s])) for w in (100, 200, 300, 400, inked(700)) for s in [shape(letter(c, w)[0]).buffer(.5)]}; return [f'{c}{" italic" * italic.ON} falls apart: {n}'] if len(set(n.values())) > 1 else []
ROUND = 'abcdeghmnopqrstufjßæœþBDPRSUCOJ012345689'
WRITTEN = [c for c in map(chr, characters()) if c.isalpha() and normalize('NFKD', c) == c and c not in 'yУуzΞʼʻʽʾʿʹ']
def dotsize(w):
    size = lambda c, i: [max(v) - min(v) for v in zip(*[q for e in letter(c, w)[0][i] for q in e])]; home = size('.', 0); out = []
    for c in SIGNS:
        if c not in 'ᵢⁱ' and SAME.get(c, c) == c and not made(c):
            for i in dots(c):
                a = size(c, i)
                if max(abs(p - q) for p, q in zip(a, home)) > 1.2 and not (w > 700 and normalize('NFD', c)[0] in 'iIιΙІі΅¨υΰ' and size(c, i)[1] - home[1] < 1.2): out.append(f'a dot of {c} at {w} is {a[0]:.0f} by {a[1]:.0f}, the period {home[0]:.0f} by {home[1]:.0f}')
    return out
def parallel(c):
    out = []
    for w in MASTERS:
        for g in letter(c, inked(w))[0]:
            es = [(e[0], e[-1]) for e in g if len(e) == 2 and abs(e[0][0] - e[1][0]) > 40 and abs(e[0][1] - e[1][1]) > 40]
            for i, (a, b) in enumerate(es):
                for p, q in es[i + 1:]:
                    u, v = (b[0] - a[0], b[1] - a[1]), (q[0] - p[0], q[1] - p[1])
                    if u[0] * v[0] + u[1] * v[1] < 0 and .004 < abs(u[0] * v[1] - u[1] * v[0]) / hypot(*u) / hypot(*v) < .14:
                        d = sorted(abs((r[0] - a[0]) * u[1] - (r[1] - a[1]) * u[0]) / hypot(*u) for r in (p, q))
                        if d[1] < 330 and d[0] / d[1] < .965: out.append(f'a stroke of {c} at {w} goes from {d[0]:.0f} to {d[1]:.0f}')
    return out
def steps(c):
    out = []
    for w in (100, 400, 700, 1000):
        s = shape(letter(c, inked(w))[0]).buffer(0)
        for r in [r for g in getattr(s, 'geoms', [s]) for r in (g.exterior, *g.interiors)]:
            q = [*r.coords][:-1]; p = [a for a, b in zip(q, q[1:] + q[:1]) if hypot(a[0] - b[0], a[1] - b[1]) > .35]; n = len(p)
            for i in range(n):
                a, b, d, e = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]; u, m, v = [(y[0] - x[0], y[1] - x[1]) for x, y in ((a, b), (b, d), (d, e))]
                turn = lambda x, y: abs((degrees(atan2(y[1], y[0]) - atan2(x[1], x[0])) + 180) % 360 - 180)
                if .8 < hypot(*m) < 26 and min(hypot(*u), hypot(*v)) > 34 and turn(u, v) < 14 and turn(u, m) > 35: out.append(f'{c} has a step of {hypot(*m):.0f} at {w}, {b[0]:.0f} {b[1]:.0f}')
    return out
MEANT = set('ªᵃʳŢђ4')
def system():
    from math import atan2, degrees
    from shapely.geometry import Point
    out = []; stem = {w: (lambda v: v[0][1] - v[0][0])(rows_(letter('H', inked(w))[0], 177)) for w in (100, 300, 400, 700, 800, 900, 1000)}; stem[200] = (stem[100] + stem[300]) / 2
    out += [f'the stem of H at {w} is {stem[w]:.1f}, not {k} times {ONE}' for w, k in TIMES.items() if abs(stem[w] - k * ONE) > .5]
    from math import cos, sin, radians
    from shapely.geometry import LineString, Polygon, box
    def round_(c, w):
        s = shape(letter(c, w)[0]); s = max(s.geoms, key=lambda g: g.area) if hasattr(s, 'geoms') else s; hole = max(s.interiors, key=lambda r: Polygon(r).area); x0, y0, x1, y1 = Polygon(hole).bounds; m = (x0 + x1) / 2, (y0 + y1) / 2; out = []
        for a in range(180, 45, -5):
            a = radians(180 - a if c in 'bp' else a); p = LineString([m, (m[0] + 3e3 * cos(a), m[1] + 3e3 * sin(a))]).intersection(LineString(hole.coords)); out.append(LineString(s.exterior.coords).distance(p if p.geom_type == 'Point' else list(p.geoms)[0]))
        return out
    for w in FIRST:
        least = min(round_('o', w))
        for c in 'bdpqg':
            if min(round_(c, w)) < least * .95: out.append(f'{c} gets thinner toward its stem at {w}, {min(round_(c, w)):.0f} against {least:.0f} in o')
    for w in [w for w in MASTERS if w < 900]:
        g = letter('G', w)[0][0]; foot = max(abs(e[-1][0] - e[0][0]) for e in g if abs(e[0][1]) < .01 and abs(e[-1][1]) < .01); right = max(q[0] for e in g for q in e); left = min(q[0] for e in g for q in e)
        if foot > (right - left) * .2: out.append(f'the corner of G is filled at {w}, its foot {foot:.0f} wide')
    for name in (100, 300, 400, 700, 800, 900):
        ends = {}
        for c in 'G' + 'BSRKZ' * (name in (400, 700)): s = shape(letter(c, inked(name))[0]); l, b, r, t = s.bounds; high, low = (s.intersection(box(l, b + (t - b) * u, r, b + (t - b) * v)).bounds for u, v in ((.56, 1), (0, .44))); left = min(high[0], low[0]); ends[c] = (low[2] - left) / (high[2] - left)
        if abs(ends['G'] - 1.05) > .004: out.append(f'G at {name} stands on a base {ends["G"]:.3f} times its top, not 1.05')
        if len(ends) > 1 and abs(sum(v for c, v in ends.items() if c != 'G') / 5 - 1.05) > .006: out.append(f'B S R K Z at {name} no longer stand on 1.05')
    for name in (400, 700):
        w = inked(name)
        for c in 'oO0':
            s = shape(letter(c, w)[0]); l, b, r, t = s.bounds; far = []
            for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                k = 1
                while not s.contains(Point((l + r) / 2 + u * (r - l) / 2 * k, (b + t) / 2 + v * (t - b) / 2 * k)): k -= .0005
                far.append(k)
            if abs(sum(far) / 4 - (.741 if c == '0' else CURVE)) > .003: out.append(f'{c} at {w} leaves the curve, {sum(far) / 4:.3f}')
        for c, want in WIDTHS[name]:
            l, b, r, t = shape(letter(c, w)[0]).bounds
            if abs((r - l) / (t - b) - want) > .004: out.append(f'{c} at {w} is {(r - l) / (t - b):.3f} wide by its height, not {want}')
        for c, k, many in SLANTS:
            n = sum(len(e) == 2 and abs(abs(degrees(atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))) % 180 - a) < .3 for g in letter(c, w)[0] for e in g for a in (k * SLOPE, 180 - k * SLOPE))
            if n != many: out.append(f'{c} at {w} has {n} ends cut at {k * SLOPE:.1f} degrees, not {many}')
        q, o = letter('Q', w)[0], shape(letter('Q', w)[0][:1]).bounds; (a, b), (l, r) = ([sum(p[0] for p in e) / 2 for e in sorted((e for e in q[2] if abs(e[0][1] - e[1][1]) < 1), key=lambda e: e[0][1])], (o[0], o[2])); far, low = {400: (.368, .035)}.get(name, (.432, .055)); lean = degrees(atan2(a - b, far * (o[3] - o[1]))); mid = a - (a - b) / far * (.5 + low)
        if abs(lean - LEAN) > .1 or abs(mid - (l + r) / 2) > 1: out.append(f'the stalk of Q at {w} leans {lean:.1f} and passes the middle by {mid - (l + r) / 2:.1f}')
        if name > 400:
            inside = lambda c, y, v: (lambda k: k[1][0] - k[0][1])(rows_(letter(c, v)[0], y))
            for c, y in (('n', 190), ('o', 265)):
                if not .77 < inside(c, y, w) / inside(c, y, inked(400)) < .83: out.append(f'the inside of {c} at {w} keeps {inside(c, y, w) / inside(c, y, inked(400)):.2f} of the one at 400')
        top = lambda c: shape(letter(c, w)[0]).bounds[3]; x = top('x')
        if abs((top('t') - x) / (top('h') - x) - RISE) > .01: out.append(f't at {w} rises {(top("t") - x) / (top("h") - x):.3f}')
    return out
def heavy(w):
    wide = lambda g: (lambda xs: (min(xs), max(xs)))([x for e in g for x, _ in e]); outer, inner = map(wide, letter('☐', w)[0]); a, b = across(letter('l', w)[0], 300, 400); pen = inner[0] - outer[0]
    return [f'the box is not as heavy as the text at {w}, {pen:.0f} for {b - a:.0f}'] if w <= 700 and not .85 < pen / (b - a) < 1.15 else []
if __name__ == '__main__':
    with Pool() as pool: faults = named() + switched() + parts() + sum(pool.map(sane, sorted(p for k in ('google', 'otf', 'ttf', 'variable', 'webfonts') for p in (here.parent / 'fonts' / k).iterdir())), []) + sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(heavy, MASTERS, 1) + pool.map(shared, CUT, 8) + pool.map(touching, MASTERS, 1) + pool.map(even_line, (300, 400, 600, 700), 1) + [kinship(), standing(), system()] + pool.map(dotsize, [inked(w) for w in MASTERS], 1) + pool.map(parallel, WRITTEN, 4) + pool.map(steps, [c for c in WRITTEN if c not in MEANT], 4) + pool.map(flush, (800, *LINES), 1) + pool.map(halfway, [*SIGNS, *EXTRA], 8) + pool.map(blocks, LINES, 1) + pool.map(courses, LINES, 1) + pool.map(settled, NAMES, 1) + pool.map(whole, WRITTEN, 4) + pool.map(slim, WRITTEN, 4) + pool.map(untapered, [(c, w) for c in ROUND for w in (400, inked(700))], 4) + pool.map(touching_small, (400, inked(700)), 1) + pool.map(lines, ULTRA, 8) + pool.map(bright, SHARP, 4) + pool.map(seams, [(k, w, size) for k in (False, True) for w in range(100, 1001, 50) for size in (8, 14, 20, 32)], 1) + pool.map(finished, [close(styled(n, k)) for n in WEIGHTS.values() for k in (False, True)], 1), [])
    with Pool(initializer=italic.use, initargs=(True,)) as pool: faults += sum(pool.map(points, [*SIGNS, *EXTRA], 8) + pool.map(touching, MASTERS, 1) + pool.map(dark, [w for w in MASTERS if w != 800], 1) + pool.map(settled, NAMES, 1) + pool.map(whole, WRITTEN, 4) + pool.map(slim, WRITTEN, 4) + pool.map(touching_small, (400, inked(700)), 1) + pool.map(figures, '0123456789ABCDEFGHIJKLMNOPQRSTUVXZБГДЖИЛПУФЦЧШЭЮЯΓΔΘΛΞΠΣΦΨΩ', 2), [])
    print(*faults, sep='\n') if faults else print(f'{len(characters())} characters, {len(CUT)} shared with Gothic Web Mono, {len(ACCENTED)} with an accent, {len(SAME)} by reference, nothing touches')
    sys.exit(bool(faults))
