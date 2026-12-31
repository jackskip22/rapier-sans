import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(Path(sys.argv[1]) / 'sources')]
from sans.build import main
main(here.parent)
if len(sys.argv) > 2:
    from sans.cjk import main as cjk
    cjk(here.parent, Path(sys.argv[2]))
