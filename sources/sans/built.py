import lzma, sys
from json import dumps, loads
from math import atan2, degrees, hypot
from pathlib import Path
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from . import marks

def contours(shapes, name):
    pen = DecomposingRecordingPen(shapes); shapes[name].draw(pen); out, ring, at = [], [], None
    for op, a in pen.value:
        if op == 'moveTo': ring, at = [], a[0]
        elif op == 'lineTo': ring.append((at, at, a[0], a[0])); at = a[0]
        elif op == 'qCurveTo':
            if a[-1] is None: a = a[:-1]; start = ((a[0][0] + a[-1][0]) / 2, (a[0][1] + a[-1][1]) / 2); a, ring, at = (*a, start), [], start
            for i, c in enumerate(a[:-1]):
                end = a[-1] if i == len(a) - 2 else ((c[0] + a[i + 1][0]) / 2, (c[1] + a[i + 1][1]) / 2); ring.append((at, c, c, end)); at = end
        elif op == 'curveTo': ring.append((at, *a)); at = a[-1]
        elif op in ('closePath', 'endPath'):
            if ring and hypot(ring[0][0][0] - at[0], ring[0][0][1] - at[1]) > .01: ring.append((at, at, ring[0][0], ring[0][0]))
            out.append([s for s in ring if any(hypot(q[0] - s[0][0], q[1] - s[0][1]) > .01 for q in s[1:])])
    return out
def line(s): return s[1] == s[0] and s[2] == s[3]
def turns(ring):
    far = lambda a, b: hypot(b[0] - a[0], b[1] - a[1]) > .01; out = []
    for p, s in zip(ring[-1:] + ring[:-1], ring):
        q = next(q for q in (p[2], p[1], p[0]) if far(q, p[3])); r = next(r for r in (s[1], s[2], s[3]) if far(s[0], r))
        out.append(abs((degrees(atan2(r[1] - s[0][1], r[0] - s[0][0]) - atan2(p[3][1] - q[1], p[3][0] - q[0])) + 180) % 360 - 180))
    return out
def area(ring): return sum(s[0][0] * s[3][1] - s[3][0] * s[0][1] for s in ring) / 2
def eyes(ring_list): return [r for r in ring_list if area(r) > 400]
def corners(ring): return sum(t > 22 for t in turns([s for s in ring if hypot(s[3][0] - s[0][0], s[3][1] - s[0][1]) > 2.5]))
def steps(ring_list):
    out = []
    for r in ring_list:
        lines = [(s[0], s[3], line(s)) for s in r]; n = len(lines)
        for i in range(n if n > 3 else 0):
            (a, b, x), (c, d, y), (e, f, z) = lines[i - 1], lines[i], lines[(i + 1) % n]; short = hypot(d[0] - c[0], d[1] - c[1])
            if not (x and y and z and short < 6): continue
            u, v = (b[0] - a[0], b[1] - a[1]), (f[0] - e[0], f[1] - e[1]); lu, lv = hypot(*u), hypot(*v)
            if lu > 40 and lv > 40 and abs(u[0] * v[1] - u[1] * v[0]) / lu / lv < .05 and u[0] * v[0] + u[1] * v[1] > 0 and abs(u[0] * (d[1] - c[1]) - u[1] * (d[0] - c[0])) / lu > .5: out.append(c)
    return out

def faults(folder, style, italic):
    name = f'RapierSans-{style}{"Italic" * italic if style != "Regular" or not italic else "Italic"}' if not (style == 'Regular' and italic) else 'RapierSans-Italic'
    plain = 'RapierSans-Italic' if italic else 'RapierSans-Regular'; font, usual = TTFont(folder / 'ttf' / f'{name}.ttf'), TTFont(folder / 'ttf' / f'{plain}.ttf'); a, b = font.getGlyphSet(), usual.getGlyphSet(); out = []
    for code, glyph in font.getBestCmap().items():
        mine = contours(a, glyph)
        for p in steps(mine): out.append(f'{name}: {chr(code)} has a step at {p[0]:.0f},{p[1]:.0f}')
        if style != 'Regular' and code in usual.getBestCmap() and chr(code) not in 'øǿ∉₱₡':
            got, want = sorted(map(corners, eyes(mine))), sorted(map(corners, eyes(contours(b, usual.getBestCmap()[code]))))
            if len(got) == len(want) and sum(got) > sum(want): out.append(f'{name}: {chr(code)} has corners in an eye, {got} for {want}')
    return out

WEIGHTS = 'Thin', 'ExtraLight', 'Light', 'Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold', 'Black', 'ExtraBlack', 'UltraBlack'
def still(style, italic): return f'RapierSans-{"Italic" if style == "Regular" and italic else style + "Italic" * italic}'
def bends(shapes, name, most=25):
    rings = contours(shapes, name); points = [p for r in rings for s in r for p in s]; out = []
    if not points: return out
    x0, y0 = map(min, zip(*points)); wide, tall = (max(v) - min(v) or 1 for v in zip(*points))
    for r in rings:
        for s, p, t in zip(r, r[-1:] + r[:-1], turns(r)):
            if 1 < t < most and not (line(s) and line(p)) and min(hypot(s[3][0] - s[0][0], s[3][1] - s[0][1]), hypot(p[3][0] - p[0][0], p[3][1] - p[0][1])) > 10:
                out.append((round((s[0][0] - x0) / wide, 3), round((s[0][1] - y0) / tall, 3), round(t, 1), round(s[0][0]), round(s[0][1])))
    return out
def released(folder):
    out = {}
    for style in WEIGHTS:
        for italic in (False, True):
            font = TTFont(folder / 'ttf' / f'{still(style, italic)}.ttf'); shapes = font.getGlyphSet()
            out[still(style, italic)] = {chr(c): [b[:3] for b in found] for c, n in font.getBestCmap().items() if (found := bends(shapes, n, 80))}
    return out
HELD = Path(__file__).with_name('bends.json.xz')
def bent(folder, style, italic):
    name = still(style, italic); font = TTFont(folder / 'ttf' / f'{name}.ttf'); shapes = font.getGlyphSet(); whole_ = TTFont(folder / 'variable' / f'RapierSans{"-Italic" * italic}[GRAD,opsz,wght].ttf').getGlyphSet(location={'wght': font['OS/2'].usWeightClass, 'opsz': 14, 'GRAD': 0}); held = loads(lzma.decompress(HELD.read_bytes()))[name]; out = []
    for code, glyph in font.getBestCmap().items():
        found = bends(shapes, glyph)
        if not found: continue
        nodes = [s[0] for r in contours(whole_, glyph) for s, t in zip(r, turns(r)) if t < 25]
        for x, y, t, X, Y in found:
            if min((hypot(p - X, q - Y) for p, q in nodes), default=0) > 5: continue
            was = max([u for p, q, u in held.get(chr(code), []) if abs(p - x) < .1 and abs(q - y) < .1] or [0])
            if t > was + 1.2: out.append(f'{name}: {chr(code)} bends by {t} degrees at {X},{Y}, {was} before')
    return out
WIDER = set('ÏïďĨĩĬĭĵťΪζϊϏϗЇїḸḹḻṟÎîĪīǏǐĥľΐṯ')
def hanging(folder, style):
    font = TTFont(folder / 'ttf' / f'{still(style, False)}.ttf'); out = []
    for code, name in font.getBestCmap().items():
        g, wide = font['glyf'][name], font['hmtx'][name][0]
        if wide and g.numberOfContours and chr(code) not in WIDER and code not in marks.RANGE and (far := min(g.xMin, wide - g.xMax)) < -40: out.append(f'{still(style, False)}: {chr(code)} hangs {-far / 2:.0f} out of its cell')
    return out
if __name__ == '__main__': HELD.write_bytes(lzma.compress(dumps(released(Path(sys.argv[1])), ensure_ascii=False, separators=(',', ':')).encode()))
