from mono.rules import EMPTY, characters as signs

FAMILY, VERSION = 'Rapier Sans', '0.204'
EM = 1000
WEIGHTS = {100: 'Thin', 200: 'ExtraLight', 300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold', 900: 'Black', 1000: 'ExtraBlack'}
MASTERS = 100, 300, 400, 600, 878, 1000
SIZES, GRADES = (8, 14, 72), (-100, 0, 100)
EDGES = {(8, 0): (5, 8), (72, 0): (0, -10), (14, 100): (10, 0), (14, -100): (-10, 0)}
BETWEEN = {24: 43, 40: 61}
STEPS = {500: 519, 700: 666, 800: 777, 900: 878}
LINE = 1005, -295
WIDER = 1.0366
NEAR = {0x131, 0x152, 0x153, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x2248}
SPARE = 1088, 394
TALL, SMALL = 710, 530
UNDER, STRIKE = (-100, 50), (318, 50)

def characters(): return [c for c in signs() if not 0x2500 <= c < 0x25a0]
