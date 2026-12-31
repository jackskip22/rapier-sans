from multiprocessing import Pool
from pathlib import Path
import uharfbuzz as hb
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from mono.build import joined as close
from make import overlaps
from .rules import EM, FAMILY, LINE, SPARE, VERSION, WEIGHTS

DRAWN = {'KR': ('RapierKoreanText[wght].ttf', {w: f'ko{n}.ttf' for w, n in ((100, 100), (200, 200), (300, 300), (400, 400), (500, 500), (600, 600), (700, 700), (800, '-eb'), (900, '-bk'), (1000, '-ub'))}),
         'JP': ('RapierJapaneseText[wght].ttf', {w: f'ja{n}.ttf' for w, n in ((100, '100-full'), (200, '200-full'), (300, '300-full'), (400, '400-full'), (500, '500-full'), (600, '600-full'), (700, '700-full'), (800, '-eb'), (900, '-bk'), (1000, '-ub'))})}
FOLDER = {'KR': 'korean', 'JP': 'japanese'}
TONGUE = {'KR': ('Kore', 19), 'JP': ('Jpan', 17)}
PLAIN = FAMILY.replace(' ', '')

def source(source_dir, mark, weight):
    flowing, stills = DRAWN[mark]
    if weight in stills:
        font = TTFont(source_dir / stills[weight]); return font, font.getGlyphSet(), font.getBestCmap()
    font = TTFont(source_dir / flowing); shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(source_dir / flowing)))); shaper.set_variations({'wght': weight}); order = font.getGlyphOrder()
    def seen(ch):
        buffer = hb.Buffer(); buffer.add_str(ch); buffer.guess_segment_properties(); hb.shape(shaper, buffer); return order[buffer.glyph_infos[0].codepoint]
    return font, font.getGlyphSet(location={'wght': weight}), {c: seen(chr(c)) for c in font.getBestCmap()}

def marked(font, mark):
    name = font['name']; family = f'{FAMILY} {mark}'
    for r in name.names:
        if r.nameID in (1, 3, 4, 6, 16):
            text = r.toUnicode(); spaced = r.nameID in (1, 4, 16); name.setName(text.replace(FAMILY if spaced else PLAIN, family if spaced else PLAIN + mark, 1), r.nameID, r.platformID, r.platEncID, r.langID)
    language, page = TONGUE[mark]; os2 = font['OS/2']; os2.recalcUnicodeRanges(font); os2.ulCodePageRange1 |= 1 << page
    if 'meta' in font:
        for key, text in font['meta'].data.items(): font['meta'].data[key] = f'{text}, {language}' if language not in text else text

def still(task):
    out, source_dir, mark, weight, style = task; font = TTFont(out / 'fonts/ttf' / f'{PLAIN}-{close(style)}.ttf', recalcTimestamp=False); drawn, shapes, cmap = source(source_dir, mark, weight); scale = EM / drawn['head'].unitsPerEm
    glyf, hmtx = font['glyf'], font['hmtx']; own = set(font.getBestCmap()); order = list(font.getGlyphOrder()); added = {}
    for code, name in sorted(cmap.items()):
        if code in own: continue
        new = ('uni%04X' if code < 0x10000 else 'u%X') % code; record = DecomposingRecordingPen(shapes); shapes[name].draw(record); pen = TTGlyphPen(None); record.replay(TransformPen(pen, (scale, 0, 0, scale, 0, 0)))
        order.append(new); added[code] = new; glyf.glyphs[new] = pen.glyph(); hmtx[new] = round(shapes[name].width * scale), 0
    font.setGlyphOrder(order); glyf.glyphOrder = order
    for table in font['cmap'].tables:
        if table.isUnicode(): table.cmap.update({c: n for c, n in added.items() if c < 0x10000 or table.format == 12})
    if any(c > 0xffff for c in added) and not any(t.format == 12 for t in font['cmap'].tables):
        from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
        wide = CmapSubtable.newSubtable(12); wide.platformID, wide.platEncID, wide.language = 3, 10, 0; wide.cmap = dict(font.getBestCmap()) | added; font['cmap'].tables.append(wide)
    removeOverlaps(font, glyphNames=list(added.values()))
    for new in added.values(): glyf[new].recalcBounds(glyf); hmtx[new] = hmtx[new][0], getattr(glyf[new], 'xMin', 0)
    overlaps(font); marked(font, mark); to = out / 'fonts' / FOLDER[mark] / f'{PLAIN}{mark}-{close(style)}.ttf'; font.save(to)

def flowing(task):
    out, source_dir, mark = task; font = TTFont(source_dir / DRAWN[mark][0], recalcTimestamp=False); name = font['name']; plain = PLAIN + mark
    latin = TTFont(out / 'fonts/ttf' / f'{PLAIN}-Regular.ttf'); name.names = []
    for i in (0, 5, 9, 11, 13, 14): name.setName(latin['name'].getDebugName(i), i, 3, 1, 0x409)
    for i, text in ((1, FAMILY), (2, 'Regular'), (3, f'{PLAIN}-Regular {VERSION}'), (4, f'{FAMILY} Regular'), (6, f'{PLAIN}-Regular'), (25, plain)): name.setName(text, i, 3, 1, 0x409)
    scale = font['head'].unitsPerEm / EM; h, os2 = font['hhea'], font['OS/2']
    h.ascent, h.descent, h.lineGap = round(LINE[0] * scale), round(LINE[1] * scale), 0; os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = h.ascent, h.descent, 0; os2.usWinAscent, os2.usWinDescent = round(SPARE[0] * scale), round(SPARE[1] * scale)
    os2.fsSelection, os2.usWeightClass = 0x1C0, 400; os2.version = max(os2.version, 4); font['head'].fontRevision = float(VERSION)
    font['fvar'].axes[0].axisNameID = name.addName('Weight', platforms=((3, 1, 0x409),), minNameID=255); font['fvar'].instances = []
    for weight, style in WEIGHTS.items():
        one = NamedInstance(); one.coordinates = {'wght': weight}; one.subfamilyNameID = 2 if weight == 400 else name.addName(style, platforms=((3, 1, 0x409),)); one.postscriptNameID = name.addName(f'{plain}-{close(style)}', platforms=((3, 1, 0x409),)); font['fvar'].instances.append(one)
    buildStatTable(font, [dict(tag='wght', name='Weight', values=[dict(value=w, name=n, flags=2 * (w == 400), **({'linkedValue': 700} if w == 400 else {})) for w, n in WEIGHTS.items()])], elidedFallbackName=2, macNames=False)
    marked(font, mark); font.save(out / 'fonts' / FOLDER[mark] / f'{plain}[wght].ttf')

def main(out, source_dir):
    for mark in DRAWN: (out / 'fonts' / FOLDER[mark]).mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        pool.map(still, [(out, source_dir, mark, weight, style) for mark in DRAWN for weight, style in WEIGHTS.items()], 1); pool.map(flowing, [(out, source_dir, mark) for mark in DRAWN], 1)
