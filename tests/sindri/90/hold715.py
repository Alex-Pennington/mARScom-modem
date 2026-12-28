"""Capture four disjoint C12800US seeds with matched level and length controls."""
from pathlib import Path
import sys
import residual712

CASES = [('clean' if k % 2 else 'noise', 7150100+k) for k in range(1, 5)]
LABELS = ('full', 'low', 'short', '90', '82', '74', '66')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    residual712.CASES, residual712.LABELS = CASES, LABELS
    residual712.run(*(Path(s).resolve() for s in sys.argv[1:]))
