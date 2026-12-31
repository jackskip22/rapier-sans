import json, lzma
from functools import cache
from pathlib import Path
HELD = Path(__file__).with_name('bold.json.xz')
PRINT = '27545e6f9bc937d6'
@cache
def bold(): return json.loads(lzma.decompress(HELD.read_bytes()))
def look(text, leaning): return ('italic ' if leaning else '') + ('text' if text else 'large')
def kept(c, text, leaning): return bold()[look(text, leaning)].get(c)
def whole(c, text, leaning): return bold()['whole ' + look(text, leaning)].get(c)
@cache
def pairs(text, leaning): values = iter(bold()['pairs ' + look(text, leaning)]); return {(a, b): next(values) for a, row in bold()['pairs of'].items() for b in row}
