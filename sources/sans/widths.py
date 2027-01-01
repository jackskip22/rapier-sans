import json, lzma, re, sys
from io import BytesIO
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HELD = Path(__file__).resolve().parents[1] / 'widths.json.xz'
PLACES = [(w, size, 0) for w in (100, 200, 300, 400, 500, 600, 700, 800, 900, 950, 1000) for size in (8, 14, 72)] + [(400, 14, g) for g in (-100, 100)]

def look(path):
    font = TTFont(path); axes = {a.axisTag: (a.minValue, a.maxValue) for a in font['fvar'].axes} if 'fvar' in font else {}; return font, axes

def advances(path, places):
    font, axes = look(path); cmap = font.getBestCmap()
    if not axes: return {None: {c: font['hmtx'][n][0] for c, n in cmap.items()}}
    font.flavor = None; hold = BytesIO(); font.save(hold); shaper = hb.Font(hb.Face(hb.Blob(hold.getvalue()))); ids = {c: shaper.get_nominal_glyph(c) for c in cmap}; out = {}
    for place in places:
        at = dict(zip(('wght', 'opsz', 'GRAD'), place))
        if any(not low <= at[tag] <= high for tag, (low, high) in axes.items()) or ('opsz' not in axes and at['opsz'] != 14) or ('GRAD' not in axes and at['GRAD']): continue
        shaper.set_variations(at); out[place] = {c: shaper.get_glyph_h_advance(i) for c, i in ids.items()}
    return out

def celled(name, place, want, held, sets):
    if place is None: moves = 'Circled' not in name.name and name.name.split('.')[0].partition('-')[2].split('-')[0] not in ('ExtraBold', 'ExtraBoldItalic', 'Black', 'BlackItalic', 'ExtraBlack', 'ExtraBlackItalic', 'UltraBlack', 'UltraBlackItalic')
    else: moves = place[0] < 800
    if not moves: return want
    thin = place[0] < 300 if place else name.name.split('.')[0].partition('-')[2].split('-')[0].startswith(('Thin', 'ExtraLight'))
    usual = sets[held['files']['ttf/RapierSans-Regular.ttf' if place is None else key(name, (400, place[1], 0))]]; return {c: usual[c] if 0x30 <= c <= 0x39 and not thin else None for c in want}

def taken(fonts):
    sets, files = [], {}
    for path in sorted(p for k in ('otf', 'ttf', 'variable', 'webfonts') for p in (fonts / k).iterdir()):
        for place, got in advances(path, PLACES).items():
            got not in sets and sets.append(got); files[key(path, place)] = sets.index(got)
    return {'sets': sets, 'files': files}

def key(path, place): return f'{path.parent.name}/{path.name}' + ('' if place is None else ' %g %g %g' % place)

def moved(fonts):
    from .anew import WIDER
    from .floats import ALL
    held = json.loads(lzma.decompress(HELD.read_bytes())); sets = [{int(c): a for c, a in v.items()} for v in held['sets']]; faults, seen, files = [], 0, set()
    for path in sorted(p for k in ('google', 'otf', 'ttf', 'variable', 'webfonts', 'korean', 'japanese') for p in (fonts / k).glob('*') if p.suffix in ('.ttf', '.otf', '.woff2')):
        other = path.parent.name in ('korean', 'japanese')
        for place, got in advances(path, PLACES).items():
            if other and place is not None: continue
            name = fonts / 'ttf' / f"RapierSans-{path.stem.split('-')[1]}.ttf" if other else fonts / 'variable' / path.name if path.parent.name == 'google' else path
            name = name.with_name(re.sub(r'-\d+-\d+(?=\.woff2$)', '', name.name))
            if not any(k.partition(' ')[0] == f'{name.parent.name}/{name.name}' for k in held['files']) and 'vietnamese' in name.name: continue
            files.add(key(name, place)); want = celled(name, place, sets[held['files'][key(name, place)]], held, sets)
            for code, wide in want.items():
                if code in got: seen += 1; wide is not None and chr(code) not in ALL and got[code] != wide and chr(code) not in WIDER and faults.append(f'{key(path, place)}: U+{code:04X} is {got[code]} wide, was {wide}')
            if set(want) - set(got) - {0x219D}: faults.append(f'{key(path, place)}: {len(set(want) - set(got) - {0x219D})} released signs are gone')
    faults += [f'{k} was released and is not built' for k in sorted(set(held['files']) - files)]
    print(f'{seen} advances beside the released ones in {len(files)} files and places, {len(faults)} moved', file=sys.stderr)
    return faults

if __name__ == '__main__':
    HELD.write_bytes(lzma.compress(json.dumps(taken(Path(sys.argv[1])), separators=(',', ':')).encode(), preset=9)); print(HELD, HELD.stat().st_size)
