from math import atan2, ceil, hypot
from io import BytesIO
from multiprocessing import Pool
from pathlib import Path
from unicodedata import normalize
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates, flagOverlapSimple
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib import build as merge, instancer
from fontTools.ttLib import TTFont, newTable
from mono.features import SCRIPTS, capital, composed, local, middle, placed, stacked
from string import ascii_letters as LETTERS
from mono.files import ACCENTS, between, cut, otf, ranges
from fontTools.otlLib.builder import buildStatTable
from make import overlaps, pages, unhinted
from .features import figures, fitted
from mono.build import joined as close, slanted, styled
from mono.lean import STEP
from . import italic
from .ufo import write
from .kern import apart, joined, pairs, rules
from .world import SAME, script
from mono.world import STRESSED
from .letters import EXTRA, PIECES, letter, placed as spots, shaped
from .rules import PACE, SHUT, BETWEEN, EDGES, EM, EMPTY, FAMILY, GRADES, LINE, LOOSE, MASTERS, NEAR, SIZES, SMALL, SPARE, STRIKE, TALL, UNDER, VERSION, WEIGHTS, WIDER, characters, earlier

PLAIN = FAMILY.replace(' ', '')
ENDS = min(WEIGHTS), max(WEIGHTS)
CLOSE = .45
PARTS = {'cyrillic': '-cyrillic', 'greek': '-greek', 'all': ''}
def held(part): return [c for c in characters() if script(c) == part]
def own(font, part):
    table = font['GPOS'].table; kern = sorted({i for f in table.FeatureList.FeatureRecord if f.FeatureTag == 'kern' for i in f.Feature.LookupListIndex})
    for name, i in zip(('all', 'cyrillic', 'greek'), kern): look = table.LookupList.Lookup[i]; look.SubTable = [getattr(t, 'ExtSubTable', t) for t in look.SubTable] if name == part else []; look.LookupType, look.SubTableCount = 2, len(look.SubTable)
    return font
def pointed(name):
    g = Glyph(); g.numberOfContours = -1; c = GlyphComponent(); c.glyphName, c.x, c.y, c.flags = name, 0, 0, 0x204; g.components = [c]; return g
BIG = EM / 1000
def large(P): return [[[(x * BIG, y * BIG) for x, y in e] for e in r] for r in P]
HOME = 'https://github.com/jackskip22/rapier-sans'
LICENSE = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'

def named(ch): return ('uni%04X' if ord(ch) < 0x10000 else 'u%X') % ord(ch)

def seated(spots, flags, ends):
    out = [(round(x), round(y)) for x, y in spots]; start = 0
    def best(i, way, reach):
        (x, y), far = spots[i], hypot(*way); u = way[0] / far, way[1] / far; near = range(-ceil(reach), ceil(reach) + 1)
        cost = lambda q: ((q[0] - x) * u[1] - (q[1] - y) * u[0]) ** 2 / .0144 + ((q[0] - x) * u[0] + (q[1] - y) * u[1]) ** 2 / 2.25
        return min(((round(x) + a, round(y) + b) for a in near for b in near if hypot(round(x) + a - x, round(y) + b - y) <= reach), key=cost, default=out[i])
    for end in ends:
        every = list(range(start, end + 1)); start = end + 1; gap = {i: hypot(spots[i][0] - spots[j][0], spots[i][1] - spots[j][1]) for i, j in zip(every, every[1:] + every[:1])}; ring = [i for i in every if gap[i] > .01]; tight = {j for i in ring if gap[i] < 2 for j in (i, ring[(ring.index(i) + 1) % len(ring)])}
        if len(ring) < 3: continue
        beside = [(ring[k - 1], i, ring[(k + 1) % len(ring)]) for k, i in enumerate(ring)]; way = lambda a, b, P: (P[b][0] - P[a][0], P[b][1] - P[a][1])
        for a, i, b in beside:
            if flags[i] & 1 or i in tight or any(flags[j] & 1 and min(map(abs, way(i, j, spots))) < .05 for j in (a, b)): continue
            v = way(a, b, spots); out[i] = best(i, v, .75 + min(2.5, .04 * hypot(*v))) if hypot(*v) > 24 else out[i]
        for a, i, b in beside:
            if not flags[i] & 1 or i in tight or flags[a] & 1 or flags[b] & 1: continue
            p, q, v = way(a, i, spots), way(i, b, spots), way(a, b, out)
            if min(map(abs, p)) < .05 or abs(p[0] * q[1] - p[1] * q[0]) > .03 * hypot(*p) * hypot(*q) or p[0] * q[0] + p[1] * q[1] < 0: continue
            t = ((spots[i][0] - out[a][0]) * v[0] + (spots[i][1] - out[a][1]) * v[1]) / (v[0] ** 2 + v[1] ** 2); home = spots[i]; spots[i] = out[a][0] + v[0] * t, out[a][1] + v[1] * t; out[i] = best(i, v, .75 + min(2.5, .04 * hypot(*v))); spots[i] = home
        plain = [(round(x), round(y)) for x, y in spots]; bend = lambda P, a, i, b: abs(atan2((v := way(a, i, P))[0] * (u := way(i, b, P))[1] - v[1] * u[0], v[0] * u[0] + v[1] * u[1]))
        for _ in range(3):
            worse = [(a, i, b) for a, i, b in beside if bend(out, a, i, b) > max(bend(plain, a, i, b), bend(spots, a, i, b)) + .03]
            for t in worse:
                for i in t: out[i] = plain[i]
        for i in every[::-1] * 2:
            if gap[i] <= .01: out[i] = out[i + 1 if i < every[-1] else every[0]]
    return out
def glyphs(looks, heavy=()):
    done = [([], [], []) for _ in looks]
    for rings in zip(*looks, strict=True):
        for coords, flags, stops in done: stops.append(0)
        for pieces in zip(*rings, strict=True):
            bent = curves_to_quadratic(pieces, [CLOSE] * len(pieces)) if len(pieces[0]) == 4 else pieces
            for (coords, flags, _), piece in zip(done, bent): coords += piece[1:]; flags += [0] * (len(piece) - 2) + [1]
        for coords, _, stops in done: stops[-1] = len(coords) - 1
    out = []
    for n, (coords, flags, stops) in enumerate(done):
        g = Glyph(); g.numberOfContours = len(stops)
        if stops:
            g.coordinates = GlyphCoordinates(seated(coords, flags, stops) if n in heavy else [(round(x), round(y)) for x, y in coords]); g.flags = bytearray(flags); g.flags[0] |= flagOverlapSimple
            g.endPtsOfContours = stops; g.program = Program(); g.program.fromBytecode(b'')
        out.append(g)
    return out

def joint(c, drawn, names):
    out = []; start = 0; whole = drawn[c]
    parts = []
    for piece in PIECES[c]: parts.append((piece, start)); start += len(drawn[piece][0][0])
    for i, (P, _) in enumerate(whole):
        g = Glyph(); g.numberOfContours = -1; g.components = []
        for piece, at in parts: part = GlyphComponent(); part.glyphName, part.flags = names[piece], 4; (x, y), (p, q) = P[at][0][0], drawn[piece][i][0][0][0][0]; part.x, part.y = round((x - p) * BIG), round((y - q) * BIG); g.components.append(part)
        out.append(g)
    return out

def titled(fb, look):
    fb.setupNameTable(dict(copyright=f'Copyright 2026 The Rapier Sans Project Authors ({HOME})', familyName=FAMILY, styleName=look, uniqueFontIdentifier=f'{PLAIN}-{close(look)} {VERSION}', fullName=f'{FAMILY} {look}', version='Version ' + VERSION, psName=f'{PLAIN}-{close(look)}', designer='Jack Skipworth', vendorURL='https://rapier.website', licenseDescription=LICENSE, licenseInfoURL='https://openfontlicense.org'))

def anchored(c): return c == '◌' or c.isalpha() and (ord(c) < 0x250 or 0x370 <= ord(c) < 0x530) and len(normalize('NFD', c)) == 1 and c not in 'ªº'
def places(): return [(w, 14, 0) for w in MASTERS] + [(400, *edge) for edge in EDGES] + [(w, SHUT[1], 0) for w in MASTERS if w >= 700]
def edge(w, size, grade): return (0, 0) if (w, size) == SHUT else EDGES.get((size, grade), (0, 0))

def eased():
    way = {}
    for a, k in PACE.items(): b = MASTERS[MASTERS.index(a) + 1]; way |= {a + (b - a) * t: a + (b - a) * (k * t + (1 - k) * t * t) for t in (0, .125, .25, .375, .5, .625, .75, .875, 1)}
    return way
def pushed(c, w):
    P, wide = letter(c, w); air = EDGES[SHUT[1], 0][1]; return ([[[(x + air, y) for x, y in e] for e in g] for g in P] if wide else P), wide
def looks(c): return c, [letter(c, w) if (size, grade) == (14, 0) else pushed(c, w) if (w, size) == SHUT else shaped(c, w, *edge(w, size, grade), still=grade != 0) for w, size, grade in places()]
def spaced(place):
    w, size, grade = place; more, air = edge(*place) if not grade else (0, 0); kern = joined(pairs(w + more), air); return kern, apart(w + more, kern, air)

def level(tight):
    at = places(); home, large_ = tight[at.index((400, 14, 0))], tight[at.index((400, SHUT[1], 0))]; two = lambda v: round(sum(v) * (EM // 1000))
    for i, (w, size, _) in enumerate(at):
        if size == SHUT[1] and w not in (400, SHUT[0]): mine = tight[at.index((w, 14, 0))]; tight[i] = {k: v + large_[0][k] - home[0][k] for k, v in mine[0].items()}, {k: ((two(v) + two(large_[1][k]) - two(home[1][k])) / (EM // 1000), 0) for k, v in mine[1].items()}
    return tight
def wholly(): return f"{PLAIN}{'-Italic' if italic.ON else ''}[GRAD,opsz,wght].ttf"

def paced(w): way = eased(); a = max((v for v in way if v <= w), default=w); b = min((v for v in way if v >= w), default=w); return w if w < min(PACE) else way[a] if a == b else way[a] + (way[b] - way[a]) * (w - a) / (b - a)
def whole(P): return [[e for e in g if any(abs(p - q) > .01 for r in e for p, q in zip(r, e[0]))] for g in P]
def exact(task): c, looks = task; at = [places().index((w, 14, 0)) for w in (900, 1000)]; g = glyphs([large(P) for P, _ in looks], at); return named(c), [list(g[i].coordinates) for i in at] if g[0].numberOfContours else None
def single(task):
    out, weight, style, drawn, true = task; name = f'{PLAIN}-{close(styled(style, italic.ON))}'; ttf = out / 'fonts/ttf' / f'{name}.ttf'; fixed(TTFont(out / 'fonts/variable' / wholly(), recalcTimestamp=False), weight, style, true).save(ttf)
    otf(ttf, {c: [whole(between(look, MASTERS, paced(weight)))] for c, look in drawn.items()}, (weight,), weight, out / 'fonts/otf' / f'{name}.otf', BIG); [cut(own(TTFont(ttf, recalcTimestamp=False), part), out / 'fonts/webfonts' / f'{name}{end}.woff2', held(part), ('*',) if part == 'all' else ('kern',)) for part, end in PARTS.items()]

def made():
    with Pool() as pool: return dict(pool.map(looks, [*map(chr, characters()), *EXTRA], 8)), level(pool.map(spaced, places(), 1))

def masters(drawn, tight, whole=True):
    at = places(); drawn = drawn if whole else {c: look for c, look in drawn.items() if len(c) == 1 and ord(c) in earlier()}
    names = {c: c if len(c) > 1 else named(c) if c != ' ' else 'space' for c in drawn}; cmap = {ord(c): n for c, n in names.items() if len(c) == 1}; plain = {c: n for c, n in names.items() if len(c) == 1}; kern = [k for k, _ in tight]; used = [k for k in kern[0] if all(c in names for c in k) and any(one[k] for one in kern)]; beside = [k for k in tight[0][1] if all(c in names for c in k) and any(more[k][1] >= 1 for _, more in tight)]
    frame = [[[a, b] for a, b in zip(r, r[1:] + r[:1])] for r in ([(80, 0), (80, 710), (520, 710), (520, 0)], [(140, 60), (460, 60), (460, 650), (140, 650)])]
    shapes = {'.notdef': glyphs([large(frame)] * len(at))} | {names[c]: joint(c, drawn, names) if c in PIECES else [pointed(names[SAME[c]]) for _ in at] if c in SAME else glyphs([large(look[0]) for look in looks], [i for i, p in enumerate(at) if p[0] >= 900]) for c, looks in drawn.items()}
    for i, (weight, size, grade) in enumerate(at):
        fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(shapes)); fb.setupCharacterMap(cmap); made = {n: g[i] for n, g in shapes.items()}; fb.setupGlyf(made)
        for g in made.values(): g.recalcBounds(fb.font['glyf'])
        wide = {'.notdef': 600 * EM // 1000} | {names[c]: round(looks[i][1] * BIG) for c, looks in drawn.items()}
        fb.setupHorizontalMetrics({n: (wide[n], g.xMin if g.numberOfContours else 0) for n, g in made.items()}); fb.setupHorizontalHeader(ascent=LINE[0], descent=LINE[1]); titled(fb, styled(WEIGHTS.get(weight, 'Black'), italic.ON))
        fb.setupOS2(version=4, sTypoAscender=LINE[0], sTypoDescender=LINE[1], sTypoLineGap=0, usWinAscent=SPARE[0], usWinDescent=SPARE[1], usWeightClass=weight, fsType=0, sxHeight=SMALL, sCapHeight=TALL, yStrikeoutPosition=STRIKE[0], yStrikeoutSize=STRIKE[1], fsSelection=0xC0)
        pages(fb.font); unhinted(fb.font); fb.setupPost(underlinePosition=UNDER[0], underlineThickness=UNDER[1]); fb.updateHead(fontRevision=float(VERSION), created=3880864800, modified=3880864800); slanted(fb.font, italic.ON); by = STEP if italic.ON else 0
        gpos = rules(kern[i], used, plain | {c: names[c] for c in ('f.roof', 't.floor') if c in names}, EM // 1000, [(a, b, sum(tight[i][1][a, b])) for a, b in beside]) + ('\n' + placed(plain, stacked({c: spots(c, weight) for c in plain if anchored(c)}, plain) | {c: (-290, 530 if ord(c) < 0x320 else 0) for c in plain if ord(c) in LOOSE}, BIG, by) + capital(plain, lambda c: middle(drawn[c][i][0]), BIG, by) + fitted(names, drawn['0'][i if not grade else at.index((400, 14, 0))], weight) if whole else ''); gsub = SCRIPTS + composed(plain) + local(names, ('dot.cat', 'dot.cat.cap')) + figures(names) if whole else ''
        addOpenTypeFeaturesFromString(fb.font, gpos); whole and addOpenTypeFeaturesFromString(fb.font, gsub, tables={'GSUB', 'name'}); yield (weight, size, grade), fb.font, gsub + gpos

def single_points(table):
    for name in table.keys():
        g = table[name]
        if g.numberOfContours < 1: continue
        spots, flags, ends, start = [], [], [], 0
        for end in g.endPtsOfContours:
            kept = []
            for q, on in zip(g.coordinates[start:end + 1], g.flags[start:end + 1]):
                q = round(q[0]), round(q[1])
                if kept and kept[-1][0] == q: kept[-1] = q, kept[-1][1] | on & 1
                else: kept.append((q, on))
            while len(kept) > 1 and kept[0][0] == kept[-1][0]: kept[0] = kept[0][0], kept[0][1] | kept[-1][1] & 1; kept.pop()
            spots += [q for q, _ in kept]; flags += [on for _, on in kept]; ends.append(len(spots) - 1); start = end + 1
        g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(spots), bytearray(flags), ends

def tidy(table):
    single_points(table)
    for name in table.keys():
        g = table[name]
        if g.numberOfContours < 1: continue
        spots, flags, ends, start = [], [], [], 0
        for end in g.endPtsOfContours:
            ring = [(q, on & 1) for q, on in zip(g.coordinates[start:end + 1], g.flags[start:end + 1])]; start = end + 1
            if abs(sum(a[0] * b[1] - b[0] * a[1] for (a, _), (b, _) in zip(ring, ring[1:] + ring[:1]))) < 60: continue
            k = 0
            while k < len(ring) and len(ring) > 3:
                (a, i), (b, j), (c, l) = ring[k - 1], ring[k], ring[(k + 1) % len(ring)]; u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
                if i and j and l and abs(u[0] * v[1] - u[1] * v[0]) < .5 * hypot(c[0] - a[0], c[1] - a[1]) and u[0] * v[0] + u[1] * v[1] > 0: ring.pop(k); k = max(0, k - 1)
                else: k += 1
            spots += [q for q, _ in ring]; flags += [on for _, on in ring]; ends.append(len(spots) - 1)
        g.coordinates, g.flags, g.endPtsOfContours, g.numberOfContours = GlyphCoordinates(spots), bytearray(flags), ends, len(ends); g.recalcBounds(table)

def fixed(font, weight, style, true):
    out = instancer.instantiateVariableFont(font, {'wght': weight, 'opsz': 14, 'GRAD': 0}, inplace=False, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS)
    for name, (a, b) in (true if weight >= 900 else {}).items():
        g = out['glyf'][name]; t = (paced(weight) - 900) / 100; mid = [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(a, b, strict=True)]
        g.coordinates = GlyphCoordinates(seated(mid, g.flags, g.endPtsOfContours) if 0 < t < 1 else a if t == 0 else b); g.recalcBounds(out['glyf']); out['hmtx'][name] = out['hmtx'][name][0], g.xMin
    del out['STAT']; out['name'].names = [n for n in out['name'].names if n.nameID < 25 and n.nameID not in (16, 17)]; plain = style in ('Regular', 'Bold'); own, style = style, styled(style, italic.ON)
    for n, text in ((1, FAMILY if plain else f'{FAMILY} {own}'), (2, style if plain else styled('Regular', italic.ON)), (3, f'{PLAIN}-{close(style)} {VERSION}'), (4, f'{FAMILY} {style}'), (6, f'{PLAIN}-{close(style)}')): out['name'].setName(text, n, 3, 1, 0x409)
    if not plain: out['name'].setName(FAMILY, 16, 3, 1, 0x409); out['name'].setName(style, 17, 3, 1, 0x409)
    out['OS/2'].usWeightClass = weight; out['OS/2'].fsSelection = 0xA0 if own == 'Bold' else 0xC0; out['head'].macStyle = int(own == 'Bold'); slanted(out, italic.ON); single_points(out['glyf']); removeOverlaps(out); tidy(out['glyf']); overlaps(out); return out

def packed(doc):
    pack = TupleVariation.optimize; TupleVariation.optimize = lambda v, *a, tolerance=.5, **k: pack(v, *a, tolerance=.25 if v.axes.get('wght', (0, 0, 0))[1] > .7 and 'opsz' not in v.axes else tolerance, **k)
    try: return merge(doc)[0]
    finally: TupleVariation.optimize = pack
def variable(task):
    drawn, tight, whole, to = task; doc = DesignSpaceDocument()
    for name, tag, (low, usual, high), steps in (('Weight', 'wght', (ENDS[0], 400, ENDS[1]), eased()), ('Optical Size', 'opsz', SIZES, BETWEEN), ('Grade', 'GRAD', GRADES, {})): axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = name, tag, low, usual, high; axis.map = [(v, steps.get(v, v)) for v in sorted((low, usual, high, *steps))] if steps else []; doc.addAxis(axis)
    for (weight, size, grade), font, features in masters(drawn, tight, whole):
        s = SourceDescriptor(); s.font, s.location, s.name = font, {'Weight': weight, 'Optical Size': size, 'Grade': grade}, f'{weight} {size} {grade}'; s.familyName, s.styleName = FAMILY, s.name; doc.addSource(s)
        if to: s.filename = f"{PLAIN}{'-Italic' * italic.ON}-{weight}-{size}-{grade}.ufoz"; write(to / s.filename, font, ('Italic' if italic.ON else 'Regular') if (weight, size, grade) == (400, 14, 0) else s.name, features)
    for weight, style in WEIGHTS.items():
        if to and weight == 950: doc.write(to / f"{PLAIN}{'-Italic' * italic.ON}.designspace")
        doc.addInstanceDescriptor(familyName=FAMILY, styleName=styled(style, italic.ON), location={'Weight': weight}, postScriptFontName=f'{PLAIN}-{close(styled(style, italic.ON))}')
    font = packed(doc); styles(font, WEIGHTS); overlaps(font)
    tongues = font['meta'] = newTable('meta'); tongues.data = {'dlng': 'Cyrl, Grek, Latn', 'slng': 'Cyrl, Grek, Latn'}
    if italic.ON: font['name'].setName(f'{PLAIN}Italic', 25, 3, 1, 0x409)
    hold = BytesIO(); font.save(hold); return hold.getvalue()

def styles(font, weights):
    sizes = [dict(value=v, name=f'{v}pt', flags=0) for v in SIZES]
    buildStatTable(font, [dict(tag='GRAD', name='Grade', values=[dict(value=0, name='Normal', flags=2)]), dict(tag='opsz', name='Optical Size', values=sizes), dict(tag='wght', name='Weight', values=[dict(value=w, name=n, flags=2 * (w == 400), **({'linkedValue': 700} if w == 400 else {})) for w, n in weights.items()]), dict(tag='ital', name='Italic', values=[dict(value=1, name='Italic') if italic.ON else dict(value=0, name='Roman', flags=2, linkedValue=1)])], elidedFallbackName=2, macNames=False)

def listed(data, to):
    font = TTFont(BytesIO(data), recalcTimestamp=False); known = {w: n for w, n in WEIGHTS.items() if w <= 900}
    font['fvar'].instances = font['fvar'].instances[:len(known)]; styles(font, known); kept = {i for s in font['fvar'].instances for i in (s.subfamilyNameID, s.postscriptNameID)} | {a.axisNameID for a in font['fvar'].axes}; table = font['STAT'].table; kept |= {v.ValueNameID for v in table.AxisValueArray.AxisValue} | {a.AxisNameID for a in table.DesignAxisRecord.Axis} | {f.Feature.FeatureParams.UINameID for f in font['GSUB'].table.FeatureList.FeatureRecord if getattr(f.Feature.FeatureParams, 'UINameID', 0)}
    font['name'].names = [n for n in font['name'].names if n.nameID < 256 or n.nameID in kept]; font.save(to)

def web(task):
    data, to, signs, app, *features = task; font = TTFont(BytesIO(data), recalcTimestamp=False)
    own(font, script(min(signs)))
    if app: small = instancer.instantiateVariableFont(font, {'wght': (300, 400, 600), 'opsz': 14, 'GRAD': (-100, 0, 0)}); hold = BytesIO(); small.save(hold); hold.seek(0); font = TTFont(hold, recalcTimestamp=False)
    cut(font, to, signs, *features)

def main(out):
    css = family(Path(out)); italic.use(True); css += family(Path(out), 'Italic')
    (Path(out) / 'rapier-sans.css').write_text(css + f"@font-face{{font-family:'{FAMILY} Fallback';src:local('Arial'),local('Liberation Sans');size-adjust:{WIDER:.2%};ascent-override:{LINE[0] / EM * 100 / WIDER:.2f}%;descent-override:{-LINE[1] / EM * 100 / WIDER:.2f}%;line-gap-override:0%}}\n")

def family(out, mark=''):
    drawn, tight = made(); file = lambda part: out / 'fonts/webfonts' / f'{PLAIN}{mark}{part}.woff2'
    for part in ('fonts/google', 'fonts/otf', 'fonts/ttf', 'fonts/variable', 'fonts/webfonts', 'sources/ufo'): (out / part).mkdir(parents=True, exist_ok=True)
    with Pool(2) as pool: whole, before = pool.map(variable, [(drawn, tight, True, out / 'sources/ufo'), (drawn, tight, False, None)], 1)
    (out / 'fonts/variable' / wholly()).write_bytes(whole); listed(whole, out / 'fonts/google' / wholly()); near = {c for c in earlier() if c < 0x100 or c in NEAR}; far = earlier() - near; loose = {ord(c) for c in LETTERS + STRESSED} | set(characters()) & set(LOOSE); signs = set(held('all')) - earlier() - loose; world = {p: held(p) for p in ('cyrillic', 'greek')}
    outlines = {c: [large(look[0]) for look in each[:len(MASTERS)]] for c, each in drawn.items() if c not in map(chr, EMPTY)}
    with Pool() as pool: true = {n: p for n, p in pool.map(exact, [(c, look) for c, look in drawn.items() if len(c) == 1 and c not in PIECES and c not in SAME], 8) if p}; parts = pool.map_async(web, [(whole, file(''), held('all'), False, ('*',)), *((whole, file('-' + p), signs_, False) for p, signs_ in world.items()), (before, file('-latin'), near, False), (before, file('-more'), far, False), (whole, file('-signs'), signs, False), (whole, file('-accents'), loose, False, ACCENTS), (before, file('-text'), near, True)], 1); pool.map(single, [(out, w, n, outlines, true) for w, n in WEIGHTS.items()], 1); parts.get()
    face = lambda part, signs: f"@font-face{{font-family:'{FAMILY}';{'font-style:italic;' if mark else ''}font-weight:{ENDS[0]} {ENDS[1]};font-display:swap;src:url(fonts/webfonts/{PLAIN}{mark}-{part}.woff2) format('woff2');unicode-range:{ranges(signs)}}}\n"
    return face('accents', loose) + ''.join(face(p, signs_) for p, signs_ in world.items()) + face('signs', signs) + face('more', far) + face('latin', near)
