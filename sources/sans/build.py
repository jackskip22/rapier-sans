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
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib import build as merge, instancer
from fontTools.ttLib import TTFont
from mono.features import SCRIPTS, capital, composed, local, middle, placed, stacked
from string import ascii_letters as LETTERS
from mono.files import ACCENTS, cut, otf, ranges
from .features import figures
from mono.build import joined as close, slanted, styled
from mono.lean import STEP
from . import italic
from .kern import apart, joined, pairs, rules
from .world import SAME, script
from mono.world import STRESSED
from .letters import EXTRA, PIECES, letter, placed as spots, shaped
from .rules import BETWEEN, EDGES, EM, EMPTY, FAMILY, GRADES, LINE, LOOSE, MASTERS, NEAR, SIZES, SMALL, SPARE, STRIKE, TALL, UNDER, VERSION, WEIGHTS, WIDER, characters, earlier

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

def glyphs(looks):
    done = [([], [], []) for _ in looks]
    for rings in zip(*looks, strict=True):
        for coords, flags, stops in done: stops.append(0)
        for pieces in zip(*rings, strict=True):
            bent = curves_to_quadratic(pieces, [CLOSE] * len(pieces)) if len(pieces[0]) == 4 else pieces
            for (coords, flags, _), piece in zip(done, bent): coords += piece[1:]; flags += [0] * (len(piece) - 2) + [1]
        for coords, _, stops in done: stops[-1] = len(coords) - 1
    out = []
    for coords, flags, stops in done:
        g = Glyph(); g.numberOfContours = len(stops)
        if stops:
            g.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y in coords]); g.flags = bytearray(flags); g.flags[0] |= flagOverlapSimple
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
    fb.setupNameTable(dict(copyright=f'Copyright 2026 The Rapier Sans Project Authors ({HOME})', familyName=FAMILY, styleName=look, uniqueFontIdentifier=f'{PLAIN}-{close(look)} {VERSION}', fullName=FAMILY if look == 'Regular' else f'{FAMILY} {look}', version='Version ' + VERSION, psName=f'{PLAIN}-{close(look)}', designer='Jack Skipworth', vendorURL='https://rapier.website', licenseDescription=LICENSE, licenseInfoURL='https://openfontlicense.org'))

def anchored(c): return c == '◌' or c.isalpha() and (ord(c) < 0x250 or 0x370 <= ord(c) < 0x530) and len(normalize('NFD', c)) == 1 and c not in 'ªº'
def places(): return [(w, 14, 0) for w in MASTERS] + [(400, *edge) for edge in EDGES]

def looks(c): return c, [letter(c, w) if (size, grade) == (14, 0) else shaped(c, w, *EDGES[size, grade], still=grade != 0) for w, size, grade in places()]
def spaced(place):
    w, size, grade = place; more, air = EDGES.get((size, grade), (0, 0)) if not grade else (0, 0); kern = joined(pairs(w + more), air); return kern, apart(w + more, kern, air)

def wholly(): return f"{PLAIN}{'-Italic' if italic.ON else ''}[GRAD,opsz,wght].ttf"

def single(task):
    out, weight, style, drawn = task; name = f'{PLAIN}-{close(styled(style, italic.ON))}'; ttf = out / 'fonts/ttf' / f'{name}.ttf'; fixed(TTFont(out / 'fonts/variable' / wholly(), recalcTimestamp=False), weight, style).save(ttf)
    otf(ttf, drawn, MASTERS, weight, out / 'fonts/otf' / f'{name}.otf', BIG); [cut(own(TTFont(ttf, recalcTimestamp=False), part), out / 'fonts/webfonts' / f'{name}{end}.woff2', held(part), ('*',) if part == 'all' else ('kern',)) for part, end in PARTS.items()]

def made():
    with Pool() as pool: return dict(pool.map(looks, [*map(chr, characters()), *EXTRA], 8)), pool.map(spaced, places(), 1)

def masters(drawn, tight, whole=True):
    at = places(); drawn = drawn if whole else {c: look for c, look in drawn.items() if len(c) == 1 and ord(c) in earlier()}
    names = {c: c if len(c) > 1 else named(c) if c != ' ' else 'space' for c in drawn}; cmap = {ord(c): n for c, n in names.items() if len(c) == 1}; plain = {c: n for c, n in names.items() if len(c) == 1}; kern = [k for k, _ in tight]; used = [k for k in kern[0] if all(c in names for c in k) and any(one[k] for one in kern)]; beside = [k for k in tight[0][1] if all(c in names for c in k) and any(more[k][1] >= 1 for _, more in tight)]
    frame = [[[a, b] for a, b in zip(r, r[1:] + r[:1])] for r in ([(80, 0), (80, 710), (520, 710), (520, 0)], [(140, 60), (460, 60), (460, 650), (140, 650)])]
    shapes = {'.notdef': glyphs([large(frame)] * len(at))} | {names[c]: joint(c, drawn, names) if c in PIECES else [pointed(names[SAME[c]]) for _ in at] if c in SAME else glyphs([large(look[0]) for look in looks]) for c, looks in drawn.items()}
    for i, (weight, size, grade) in enumerate(at):
        fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(shapes)); fb.setupCharacterMap(cmap); made = {n: g[i] for n, g in shapes.items()}; fb.setupGlyf(made)
        for g in made.values(): g.recalcBounds(fb.font['glyf'])
        wide = {'.notdef': 600 * EM // 1000} | {names[c]: round(looks[i][1] * BIG) for c, looks in drawn.items()}
        fb.setupHorizontalMetrics({n: (wide[n], g.xMin if g.numberOfContours else 0) for n, g in made.items()}); fb.setupHorizontalHeader(ascent=LINE[0], descent=LINE[1]); titled(fb, styled(WEIGHTS.get(weight, 'Black'), italic.ON))
        fb.setupOS2(version=4, sTypoAscender=LINE[0], sTypoDescender=LINE[1], sTypoLineGap=0, usWinAscent=SPARE[0], usWinDescent=SPARE[1], usWeightClass=weight, fsType=0, sxHeight=SMALL, sCapHeight=TALL, yStrikeoutPosition=STRIKE[0], yStrikeoutSize=STRIKE[1], fsSelection=0xC0)
        fb.setupPost(underlinePosition=UNDER[0], underlineThickness=UNDER[1]); fb.updateHead(fontRevision=float(VERSION), created=3880864800, modified=3880864800); slanted(fb.font, italic.ON); by = STEP if italic.ON else 0
        addOpenTypeFeaturesFromString(fb.font, rules(kern[i], used, plain | {c: names[c] for c in ('f.roof', 't.floor') if c in names}, EM // 1000, [(a, b, sum(tight[i][1][a, b])) for a, b in beside]) + ('\n' + placed(plain, stacked({c: spots(c, weight) for c in plain if anchored(c)}, plain) | {c: (-290, 530 if ord(c) < 0x320 else 0) for c in plain if ord(c) in LOOSE}, BIG, by) + capital(plain, lambda c: middle(drawn[c][i][0]), BIG, by) if whole else '')); whole and addOpenTypeFeaturesFromString(fb.font, SCRIPTS + composed(plain) + local(names, ('dot.cat', 'dot.cat.cap')) + figures(names), tables={'GSUB'}); yield (weight, size, grade), fb.font

def fixed(font, weight, style):
    out = instancer.instantiateVariableFont(font, {'wght': weight, 'opsz': 14, 'GRAD': 0}, inplace=False, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS)
    out['name'].names = [n for n in out['name'].names if n.nameID < 25 and n.nameID not in (16, 17)]; plain = style in ('Regular', 'Bold'); own, style = style, styled(style, italic.ON)
    for n, text in ((1, FAMILY if plain else f'{FAMILY} {own}'), (2, style if plain else styled('Regular', italic.ON)), (3, f'{PLAIN}-{close(style)} {VERSION}'), (4, f'{FAMILY} {style}'), (6, f'{PLAIN}-{close(style)}')): out['name'].setName(text, n, 3, 1, 0x409)
    if not plain: out['name'].setName(FAMILY, 16, 3, 1, 0x409); out['name'].setName(style, 17, 3, 1, 0x409)
    out['OS/2'].usWeightClass = weight; out['OS/2'].fsSelection = 0xA0 if own == 'Bold' else 0xC0; out['head'].macStyle = int(own == 'Bold'); slanted(out, italic.ON); removeOverlaps(out); return out

def variable(task):
    drawn, tight, whole = task; doc = DesignSpaceDocument()
    for name, tag, (low, usual, high), steps in (('Weight', 'wght', (ENDS[0], 400, ENDS[1]), {}), ('Optical Size', 'opsz', SIZES, BETWEEN), ('Grade', 'GRAD', GRADES, {})): axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = name, tag, low, usual, high; axis.map = [(v, steps.get(v, v)) for v in sorted((low, usual, high, *steps))] if steps else []; doc.addAxis(axis)
    for (weight, size, grade), font in masters(drawn, tight, whole): s = SourceDescriptor(); s.font, s.location, s.name = font, {'Weight': weight, 'Optical Size': size, 'Grade': grade}, f'{weight} {size} {grade}'; doc.addSource(s)
    for weight, style in WEIGHTS.items(): doc.addInstanceDescriptor(familyName=FAMILY, styleName=styled(style, italic.ON), location={'Weight': weight}, postScriptFontName=f'{PLAIN}-{close(styled(style, italic.ON))}')
    font = merge(doc)[0]; buildStatTable(font, [dict(tag='wght', name='Weight', values=[dict(value=w, name=n, flags=2 if w == 400 else 0, **({'linkedValue': 700} if w == 400 else {})) for w, n in WEIGHTS.items()]), dict(tag='opsz', name='Optical Size', values=[dict(nominalValue=v, rangeMinValue=a, rangeMaxValue=b, name=n, flags=f) for v, a, b, n, f in ((8, 8, 11, 'Small', 0), (14, 11, 24, 'Text', 2), (72, 24, 72, 'Display', 0))]), dict(tag='GRAD', name='Grade', values=[dict(value=0, name='Normal', flags=2)]), dict(tag='ital', name='Italic', values=[dict(value=1, name='Italic') if italic.ON else dict(value=0, name='Roman', flags=2, linkedValue=1)])], elidedFallbackName=2, macNames=False); hold = BytesIO(); font.save(hold); return hold.getvalue()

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
    for part in ('otf', 'ttf', 'variable', 'webfonts'): (out / 'fonts' / part).mkdir(parents=True, exist_ok=True)
    with Pool(2) as pool: whole, before = pool.map(variable, [(drawn, tight, True), (drawn, tight, False)], 1)
    (out / 'fonts/variable' / wholly()).write_bytes(whole); near = {c for c in earlier() if c < 0x100 or c in NEAR}; far = earlier() - near; loose = {ord(c) for c in LETTERS + STRESSED} | set(characters()) & set(LOOSE); signs = set(held('all')) - earlier() - loose; world = {p: held(p) for p in ('cyrillic', 'greek')}
    outlines = {c: [large(look[0]) for look in each[:len(MASTERS)]] for c, each in drawn.items() if c not in map(chr, EMPTY)}
    with Pool() as pool: parts = pool.map_async(web, [(whole, file(''), held('all'), False, ('*',)), *((whole, file('-' + p), signs_, False) for p, signs_ in world.items()), (before, file('-latin'), near, False), (before, file('-more'), far, False), (whole, file('-signs'), signs, False), (whole, file('-accents'), loose, False, ACCENTS), (before, file('-text'), near, True)], 1); pool.map(single, [(out, w, n, outlines) for w, n in WEIGHTS.items()], 1); parts.get()
    face = lambda part, signs: f"@font-face{{font-family:'{FAMILY}';{'font-style:italic;' if mark else ''}font-weight:{ENDS[0]} {ENDS[1]};font-display:swap;src:url(fonts/webfonts/{PLAIN}{mark}-{part}.woff2) format('woff2');unicode-range:{ranges(signs)}}}\n"
    return face('accents', loose) + ''.join(face(p, signs_) for p, signs_ in world.items()) + face('signs', signs) + face('more', far) + face('latin', near)
