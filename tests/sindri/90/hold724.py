"""Frozen 723 scoring on disjoint intermediate-depth draws."""
from pathlib import Path
import sys
import hold723 as frozen

CASES = [('clean' if k%2 else 'noise', 7240100+k) for k in range(1, 5)]
LABELS = ('full','low','short','50','45','40','30')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    frozen.check.CASES, frozen.check.LABELS = CASES, LABELS
    frozen.shadow719.CASES, frozen.shadow719.LABELS = CASES, LABELS
    if sys.argv[1] == '--check':
        frozen.audit(frozen.points(Path(sys.argv[2])), Path(sys.argv[3]))
    else:
        frozen.shadow719.observe(*(Path(s).resolve() for s in sys.argv[1:]))
