from mono.rules import EMPTY, characters as signs

FAMILY, VERSION = 'Rapier Sans', '0.100'
EM = 1000
WEIGHTS = {400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold'}
LINE = 1005, -295
SPARE = 1088, 394
TALL, SMALL = 710, 530
UNDER, STRIKE = (-100, 50), (318, 50)

def characters(): return [c for c in signs() if not 0x2500 <= c < 0x25a0]
