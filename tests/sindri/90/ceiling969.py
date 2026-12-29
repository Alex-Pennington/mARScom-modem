"""Held-out 968 coverage ceiling with no re-render or receiver invocation."""
from pathlib import Path
from random import Random
import sys

from quarter957 import errors, observe, packed, read
from rank966 import check, ranks


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check()
    for seed, stock in [(9680101, (29, 30, 8)), (9680102, (0, 0, 0))]:
        for i, expected in enumerate(stock):
            truth, v = read(Path(sys.argv[1]), f'{seed}-{i}')
            assert packed(truth) == Random(seed).randbytes(240)
            raw = packed(observe(v, 1920)[0])
            assert len(errors(packed(truth), raw)) == expected
            better, tied, gap = ranks(truth, v[:3840])
            print(seed, i, better, tied, gap, better+tied <= 16, flush=True)
