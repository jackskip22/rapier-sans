from io import BytesIO
from multiprocessing import Pool
from pathlib import Path
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, flagOverlapSimple
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib import build as merge, instancer
from fontTools.ttLib import TTFont
from mono.files import cut, otf, ranges
from .kern import apart, joined, pairs, rules
from .letters import letter, shaped
from .rules import BETWEEN, EDGES, EM, EMPTY, FAMILY, GRADES, LINE, MASTERS, NEAR, SIZES, SMALL, SPARE, STRIKE, TALL, UNDER, VERSION, WEIGHTS, WIDER, characters

PLAIN = FAMILY.replace(' ', '')
ENDS = min(WEIGHTS), max(WEIGHTS)
CLOSE = .45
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

def titled(fb, look):
    fb.setupNameTable(dict(copyright=f'Copyright 2026 The Rapier Sans Project Authors ({HOME})', familyName=FAMILY, styleName=look, uniqueFontIdentifier=f'{PLAIN}-{look} {VERSION}', fullName=FAMILY if look == 'Regular' else f'{FAMILY} {look}', version='Version ' + VERSION, psName=f'{PLAIN}-{look}', designer='Jack Skipworth', vendorURL='https://rapier.website', licenseDescription=LICENSE, licenseInfoURL='https://openfontlicense.org'))

def places(): return [(w, 14, 0) for w in MASTERS] + [(400, *edge) for edge in EDGES]

def looks(c): return c, [letter(c, w) if (size, grade) == (14, 0) else shaped(c, w, *EDGES[size, grade], still=grade != 0) for w, size, grade in places()]
def spaced(place):
    w, size, grade = place; more, air = EDGES.get((size, grade), (0, 0)) if not grade else (0, 0); kern = joined(pairs(w + more), air); return kern, apart(w + more, kern, air)

def single(task):
    out, weight, style, drawn = task; ttf = out / 'fonts/ttf' / f'{PLAIN}-{style}.ttf'; fixed(TTFont(out / 'fonts/variable' / f'{PLAIN}[GRAD,opsz,wght].ttf', recalcTimestamp=False), weight, style).save(ttf)
    otf(ttf, drawn, MASTERS, weight, out / 'fonts/otf' / f'{PLAIN}-{style}.otf', BIG); cut(TTFont(ttf, recalcTimestamp=False), out / 'fonts/webfonts' / f'{PLAIN}-{style}.woff2')

def masters():
    at = places(); 
    with Pool() as pool: drawn = dict(pool.map(looks, map(chr, characters()), 8)); tight = pool.map(spaced, at, 1)
    names = {ord(c): named(c) if c != ' ' else 'space' for c in drawn}; kern = [k for k, _ in tight]; used = [k for k in kern[0] if all(ord(c) in names for c in k) and any(one[k] for one in kern)]; beside = [k for k in tight[0][1] if any(more[k][1] >= 1 for _, more in tight)]
    frame = [[[a, b] for a, b in zip(r, r[1:] + r[:1])] for r in ([(80, 0), (80, 710), (520, 710), (520, 0)], [(140, 60), (460, 60), (460, 650), (140, 650)])]
    shapes = {'.notdef': glyphs([large(frame)] * len(at))} | {names[ord(c)]: glyphs([large(look[0]) for look in looks]) for c, looks in drawn.items()}
    for i, (weight, size, grade) in enumerate(at):
        fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(shapes)); fb.setupCharacterMap(names); made = {n: g[i] for n, g in shapes.items()}; fb.setupGlyf(made)
        for g in made.values(): g.recalcBounds(fb.font['glyf'])
        wide = {'.notdef': 600 * EM // 1000} | {names[ord(c)]: round(looks[i][1] * BIG) for c, looks in drawn.items()}
        fb.setupHorizontalMetrics({n: (wide[n], g.xMin if g.numberOfContours else 0) for n, g in made.items()}); fb.setupHorizontalHeader(ascent=LINE[0], descent=LINE[1]); titled(fb, WEIGHTS.get(weight, 'Black'))
        fb.setupOS2(version=4, sTypoAscender=LINE[0], sTypoDescender=LINE[1], sTypoLineGap=0, usWinAscent=SPARE[0], usWinDescent=SPARE[1], usWeightClass=weight, fsType=0, sxHeight=SMALL, sCapHeight=TALL, yStrikeoutPosition=STRIKE[0], yStrikeoutSize=STRIKE[1], fsSelection=0xC0)
        fb.setupPost(underlinePosition=UNDER[0], underlineThickness=UNDER[1]); fb.updateHead(fontRevision=float(VERSION), created=3880864800, modified=3880864800)
        addOpenTypeFeaturesFromString(fb.font, rules(kern[i], used, {chr(c): n for c, n in names.items()}, EM // 1000, [(a, b, sum(tight[i][1][a, b])) for a, b in beside])); yield (weight, size, grade), fb.font

def fixed(font, weight, style):
    out = instancer.instantiateVariableFont(font, {'wght': weight, 'opsz': 14, 'GRAD': 0}, inplace=False, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS)
    out['name'].names = [n for n in out['name'].names if n.nameID < 25 and n.nameID not in (16, 17)]; plain = style in ('Regular', 'Bold')
    for n, text in ((1, FAMILY if plain else f'{FAMILY} {style}'), (2, style if plain else 'Regular'), (3, f'{PLAIN}-{style} {VERSION}'), (4, f'{FAMILY} {style}'), (6, f'{PLAIN}-{style}')): out['name'].setName(text, n, 3, 1, 0x409)
    if not plain: out['name'].setName(FAMILY, 16, 3, 1, 0x409); out['name'].setName(style, 17, 3, 1, 0x409)
    out['OS/2'].usWeightClass = weight; out['OS/2'].fsSelection = 0xA0 if style == 'Bold' else 0xC0; out['head'].macStyle = int(style == 'Bold'); removeOverlaps(out); return out

def main(out):
    out = Path(out); doc = DesignSpaceDocument(); axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = 'Weight', 'wght', ENDS[0], 400, ENDS[1]; doc.addAxis(axis)
    for name, tag, (low, usual, high), steps in (('Optical Size', 'opsz', SIZES, BETWEEN), ('Grade', 'GRAD', GRADES, {})): axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = name, tag, low, usual, high; axis.map = [(v, steps.get(v, v)) for v in sorted((low, usual, high, *steps))] if steps else []; doc.addAxis(axis)
    for part in ('otf', 'ttf', 'variable', 'webfonts'): (out / 'fonts' / part).mkdir(parents=True, exist_ok=True)
    for (weight, size, grade), font in masters(): s = SourceDescriptor(); s.font, s.location, s.name = font, {'Weight': weight, 'Optical Size': size, 'Grade': grade}, f'{weight} {size} {grade}'; doc.addSource(s)
    for weight, style in WEIGHTS.items(): doc.addInstanceDescriptor(familyName=FAMILY, styleName=style, location={'Weight': weight}, postScriptFontName=f'{PLAIN}-{style}')
    font = merge(doc)[0]; buildStatTable(font, [dict(tag='wght', name='Weight', values=[dict(value=w, name=n, flags=2 if w == 400 else 0, **({'linkedValue': 700} if w == 400 else {})) for w, n in WEIGHTS.items()]), dict(tag='opsz', name='Optical Size', values=[dict(nominalValue=v, rangeMinValue=a, rangeMaxValue=b, name=n, flags=f) for v, a, b, n, f in ((8, 8, 11, 'Small', 0), (14, 11, 24, 'Text', 2), (72, 24, 72, 'Display', 0))]), dict(tag='GRAD', name='Grade', values=[dict(value=0, name='Normal', flags=2)])], elidedFallbackName=2, macNames=False); font.save(out / 'fonts/variable' / f'{PLAIN}[GRAD,opsz,wght].ttf')
    drawn = {chr(c): [large(letter(chr(c), w)[0]) for w in MASTERS] for c in characters() if c not in EMPTY}; web = out / 'fonts/webfonts'
    with Pool() as pool: pool.map(single, [(out, w, n, drawn) for w, n in WEIGHTS.items()], 1)
    whole = out / 'fonts/variable' / f'{PLAIN}[GRAD,opsz,wght].ttf'; near = {c for c in characters() if c < 0x100 or c in NEAR}; far = set(characters()) - near
    cut(TTFont(whole, recalcTimestamp=False), web / f'{PLAIN}.woff2'); cut(TTFont(whole, recalcTimestamp=False), web / f'{PLAIN}-latin.woff2', near); cut(TTFont(whole, recalcTimestamp=False), web / f'{PLAIN}-more.woff2', far)
    small = instancer.instantiateVariableFont(TTFont(whole, recalcTimestamp=False), {'wght': (300, 400, 600), 'opsz': 14, 'GRAD': (-100, 0, 0)}); scale_upem(small, 1000); hold = BytesIO(); small.save(hold); hold.seek(0); cut(TTFont(hold, recalcTimestamp=False), web / f'{PLAIN}-text.woff2', near)
    face = lambda part, signs: f"@font-face{{font-family:'{FAMILY}';font-weight:{ENDS[0]} {ENDS[1]};font-display:swap;src:url(fonts/webfonts/{PLAIN}-{part}.woff2) format('woff2');unicode-range:{ranges(signs)}}}\n"
    (out / 'rapier-sans.css').write_text(face('more', far) + face('latin', near) + f"@font-face{{font-family:'{FAMILY} Fallback';src:local('Arial'),local('Liberation Sans');size-adjust:{WIDER:.2%};ascent-override:{LINE[0] / EM * 100 / WIDER:.2f}%;descent-override:{-LINE[1] / EM * 100 / WIDER:.2f}%;line-gap-override:0%}}\n")
