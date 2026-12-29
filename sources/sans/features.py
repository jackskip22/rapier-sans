from mono.features import block, group, kinds, one
from mono.needs import LETTERS, RAISED, SUNK
from .ringed import NAMES as SPOKEN, WHITE
from .signs import size

NUMBERS = '0123456789'
TURKISH = 'TRK', 'AZE', 'CRT', 'KAZ', 'TAT'
FITTED = {'1': (1, 1), '2': (1, 1), '3': (1, 0), '4': (1, 1), '5': (1, 1), '7': (1, 1)}
def dutch(fea, names):
    j, bare, acute, i = names['j'], names['ȷ'], names[chr(0x301)], names['í']
    top, *below = kinds(names); top, low = group(names, top), group(names, [m for b in below for m in b])
    if f'sub {bare} by {bare} {acute};' not in fea: fea = fea.replace(f'sub {j} by {bare} {acute}; }}', f'sub {j} by {bare} {acute}; sub {bare} by {bare} {acute}; }}')
    if f"ignore sub {i} [{j} {bare}]'" not in fea: fea = fea.replace(f"sub {i} {j}'", f"sub {i} [{j} {bare}]'").replace(f"sub {i} [{j} {bare}]'", f"ignore sub {i} [{j} {bare}]' {top};\nignore sub {i} [{j} {bare}]' {low} {top};\nsub {i} [{j} {bare}]'")
    return fea
def fitted(names, zero, w):
    P, wide = zero; lo, hi = size(P); each = 0 if w == 1000 else round((wide - hi + lo) * .6)
    return block('pnum', [f'pos {names[c]} <{-each * a} 0 {-each * (a + b)} 0>;' for c, (a, b) in FITTED.items()])
def figures(names):
    raised = {a: c for c, a in RAISED.items()} | {'-': '⁻'}; sunk = {RAISED[a]: c for c, a in SUNK.items()} | {'-': '₋'}; bar, digits = names['slash.frac'], group(names, NUMBERS); low = [n for n in names.values() if n.endswith('.dnom')]
    up, down = f'[{" ".join(names[raised[d]] for d in NUMBERS)}]', '[' + ' '.join(low) + ']'; slash = f"[{names['/']} {names['⁄']}]"; letters = group(names, LETTERS.values()); small = group(names, LETTERS)
    many = lambda n: ' '.join([digits] * n); runs = [(a, b) for a in range(4) for b in range(1, 5)]
    lookups = f'lookup up {{ sub {digits} by {up}; }} up;\nlookup down {{ sub {digits} by {down}; }} down;\nlookup bar {{ sub {slash} by {bar}; }} bar;\nlookup small {{ sub {letters} by {small}; }} small;\nlookup ordinal {{ {" ".join(one(names, ("aª", "oº")))} }} ordinal;\n'
    dates = [f"ignore sub {digits}' {many(a)} {slash} {many(b)} {slash};" for a, b in runs] + [f"ignore sub {slash} {digits}';"] + [f"ignore sub {slash} {many(n)} {digits}';" for n in range(1, 4)]
    frac = ['lookup over {', *dates, *(f"sub {digits}' lookup up {many(n)} {slash} {digits};" for n in range(4)), '} over;', 'lookup line {', f"sub {up} {slash}' lookup bar {digits};", '} line;', 'lookup under {', f"sub [{bar} {' '.join(low)}] {digits}' lookup down;", '} under;']
    ten = NUMBERS; signed = [names[c] for c in WHITE] + [f'ring.{i}' for i in range(51, 100)]; side = lambda k: '[' + ' '.join(f'{n}.{k}' for n in SPOKEN) + ']'
    rings = f"lookup one {{ {' '.join(f'sub {names[d]} by {signed[int(d)]};' for d in ten)} }} one;\nlookup two {{ {' '.join(f'sub {names[str(i // 10)]} {names[str(i % 10)]} by {signed[i]};' for i in range(10, 100))} }} two;\n" + ''.join(f"lookup {k} {{ sub {digits} by {side(k)}; }} {k};\n" for k in ('left', 'centre', 'right'))
    ringed = ['featureNames { name "Circled numbers"; };', 'lookup three {', f"ignore sub {digits} {digits}';", f"ignore sub {digits}' {many(3)};", f"sub {digits}' lookup left {digits}' lookup centre {digits}' lookup right;", '} three;', 'lookup pair {', f"ignore sub {digits} {digits}';", f"ignore sub {digits}' {many(2)};", f"sub {digits}' lookup two {digits}';", '} pair;', 'lookup lone {', f"ignore sub {digits} {digits}';", f"ignore sub {digits}' {digits};", f"sub {digits}' lookup one;", '} lone;']
    turkish = block('locl', [line for tongue in TURKISH for line in ('script latn;', f'language {tongue};', f"sub {names['i']} by i.dot;")])
    return lookups + rings + turkish + block('zero', [f"sub {names['0']} by zero.zero;"]) + block('ss02', ringed) + block('tnum', one(names, ((c, c) for c in NUMBERS))) + block('ss01', ['featureNames { name "Joined ff and tt"; };', f"sub {names['f']}' {names['f']} by {names['f.roof']};", f"sub {names['t']}' {names['t']} by {names['t.floor']};"]) + block('sups', one(names, raised.items())) + ''.join(block(t, one(names, sunk.items())) for t in ('subs', 'sinf')) + block('numr', ['lookup up;', 'lookup bar;']) + block('dnom', ['lookup down;', 'lookup bar;']) + block('frac', frac) + block('ordn', [f"sub {digits} [{names['a']} {names['o']}]' lookup small {letters};", f"sub {digits} [{names['a']} {names['o']}]' lookup ordinal;", f"sub {digits} {letters}' lookup small;", f"sub {small} {letters}' lookup small;"])
