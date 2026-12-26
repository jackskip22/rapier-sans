from mono.rules import EMPTY, LOOSE, RANGES, characters as signs
from mono.world import script

FAMILY, VERSION = 'Rapier Sans', '0.500'
EM = 2000
WEIGHTS = {100: 'Thin', 200: 'ExtraLight', 300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold', 900: 'Black', 950: 'ExtraBlack', 1000: 'UltraBlack'}
MASTERS = 100, 300, 400, 700, 800, 900, 1000
OPEN = {880: (533, 740, 1.439), 900: (600, 830, 1.47), 1000: (700, 960, 2)}
LINES = {900: 36, 1000: 32}
OLD = {880: 900, 900: 1000, 1000: 1300}
SIZES, GRADES = (8, 14, 72), (-100, 0, 100)
EDGES = {(8, 0): (26, 7), (72, 0): (0, -9), (14, 100): (48, 0), (14, -100): (-48, 0)}
SHUT = 1000, 72
PACE = {700: .72, 800: .88, 900: .6}
BETWEEN = {24: 43, 40: 61}
LINE = 2010, -590
WIDER = 1.0366
NEAR = {0x131, 0x152, 0x153, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x2248}
SPARE = 2176, 788
TALL, SMALL = 1420, 1060
UNDER, STRIKE = (-200, 100), (636, 100)

def characters(*sets): return [c for c in signs(*sets) if not 0x2500 <= c < 0x25a0 and script(c) != 'terminal']
def earlier(): return set(characters((RANGES,)))
def old(w): return OLD.get(w, w)
