from pathlib import Path
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, flagOverlapSimple
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib import build as merge, instancer
from .kern import pairs
from .letters import letter
from .rules import EM, FAMILY, LINE, SMALL, SPARE, STRIKE, TALL, UNDER, VERSION, WEIGHTS, characters

PLAIN = FAMILY.replace(' ', '')
ENDS = min(WEIGHTS), max(WEIGHTS)
CLOSE = .45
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

def masters():
    drawn = {chr(c): [letter(chr(c), w) for w in ENDS] for c in characters()}; names = {ord(c): named(c) if c != ' ' else 'space' for c in drawn}; kern = [pairs(w) for w in ENDS]; used = [k for k in kern[0] if kern[0][k] or kern[1][k]]
    frame = [[[a, b] for a, b in zip(r, r[1:] + r[:1])] for r in ([(80, 0), (80, 710), (520, 710), (520, 0)], [(140, 60), (460, 60), (460, 650), (140, 650)])]
    shapes = {'.notdef': glyphs([frame, frame])} | {names[ord(c)]: glyphs([look[0] for look in looks]) for c, looks in drawn.items()}
    for i, weight in enumerate(ENDS):
        fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(shapes)); fb.setupCharacterMap(names); made = {n: g[i] for n, g in shapes.items()}; fb.setupGlyf(made)
        for g in made.values(): g.recalcBounds(fb.font['glyf'])
        wide = {'.notdef': 600} | {names[ord(c)]: round(looks[i][1]) for c, looks in drawn.items()}
        fb.setupHorizontalMetrics({n: (wide[n], g.xMin if g.numberOfContours else 0) for n, g in made.items()}); fb.setupHorizontalHeader(ascent=LINE[0], descent=LINE[1]); titled(fb, WEIGHTS[weight])
        fb.setupOS2(version=4, sTypoAscender=LINE[0], sTypoDescender=LINE[1], sTypoLineGap=0, usWinAscent=SPARE[0], usWinDescent=SPARE[1], usWeightClass=weight, fsType=0, sxHeight=SMALL, sCapHeight=TALL, yStrikeoutPosition=STRIKE[0], yStrikeoutSize=STRIKE[1], fsSelection=0xC0)
        fb.setupPost(underlinePosition=UNDER[0], underlineThickness=UNDER[1]); fb.updateHead(fontRevision=float(VERSION), created=3880864800, modified=3880864800)
        addOpenTypeFeaturesFromString(fb.font, 'feature kern {\n' + '\n'.join(f'pos {names[ord(a)]} {names[ord(b)]} {kern[i][a, b]};' for a, b in used) + '\n} kern;'); yield weight, fb.font

def fixed(font, weight, style):
    out = instancer.instantiateVariableFont(font, {'wght': weight}, inplace=False, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS)
    out['name'].names = [n for n in out['name'].names if n.nameID < 25 and n.nameID not in (16, 17)]; plain = style in ('Regular', 'Bold')
    for n, text in ((1, FAMILY if plain else f'{FAMILY} {style}'), (2, style if plain else 'Regular'), (3, f'{PLAIN}-{style} {VERSION}'), (4, f'{FAMILY} {style}'), (6, f'{PLAIN}-{style}')): out['name'].setName(text, n, 3, 1, 0x409)
    if not plain: out['name'].setName(FAMILY, 16, 3, 1, 0x409); out['name'].setName(style, 17, 3, 1, 0x409)
    out['OS/2'].usWeightClass = weight; out['OS/2'].fsSelection = 0xA0 if style == 'Bold' else 0xC0; out['head'].macStyle = int(style == 'Bold'); removeOverlaps(out); return out

def main(out):
    out = Path(out); doc = DesignSpaceDocument(); axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = 'Weight', 'wght', ENDS[0], ENDS[0], ENDS[1]; doc.addAxis(axis)
    for part in ('ttf', 'variable', 'webfonts'): (out / 'fonts' / part).mkdir(parents=True, exist_ok=True)
    for weight, font in masters(): s = SourceDescriptor(); s.font, s.location, s.name = font, {'Weight': weight}, str(weight); doc.addSource(s)
    for weight, style in WEIGHTS.items(): doc.addInstanceDescriptor(familyName=FAMILY, styleName=style, location={'Weight': weight}, postScriptFontName=f'{PLAIN}-{style}')
    font = merge(doc)[0]; font.save(out / 'fonts/variable' / f'{PLAIN}[wght].ttf')
    for weight, style in WEIGHTS.items(): fixed(font, weight, style).save(out / 'fonts/ttf' / f'{PLAIN}-{style}.ttf')
    font.flavor = 'woff2'; font.save(out / 'fonts/webfonts' / f'{PLAIN}.woff2')
    (out / 'rapier-sans.css').write_text(f"@font-face{{font-family:'{FAMILY}';font-weight:{ENDS[0]} {ENDS[1]};font-display:swap;src:url(fonts/webfonts/{PLAIN}.woff2) format('woff2')}}\n")
