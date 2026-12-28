from mono.features import block, group, one
from mono.needs import LETTERS, RAISED, SUNK
from .signs import size

NUMBERS = '0123456789'
FITTED = {'1': (1, 1), '2': (1, 1), '3': (1, 0), '4': (1, 1), '5': (1, 1), '7': (1, 1)}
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
    return lookups + block('tnum', one(names, ((c, c) for c in NUMBERS))) + block('ss01', ['featureNames { name "Joined ff and tt"; };', f"sub {names['f']}' {names['f']} by {names['f.roof']};", f"sub {names['t']}' {names['t']} by {names['t.floor']};"]) + block('sups', one(names, raised.items())) + ''.join(block(t, one(names, sunk.items())) for t in ('subs', 'sinf')) + block('numr', ['lookup up;', 'lookup bar;']) + block('dnom', ['lookup down;', 'lookup bar;']) + block('frac', frac) + block('ordn', [f"sub {digits} [{names['a']} {names['o']}]' lookup small {letters};", f"sub {digits} [{names['a']} {names['o']}]' lookup ordinal;", f"sub {digits} {letters}' lookup small;", f"sub {small} {letters}' lookup small;"])
